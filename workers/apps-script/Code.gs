/**
 * مساعد مكتبة عز — Google Apps Script Web App.
 *
 * ليه (١ يناير ٢٠٢٧، main): حصة Cloudflare Workers خلصت (Error 1027) والبوت وقع.
 * المسار ده مجاني بالكامل وبلا كارت: Apps Script على بريد المكتبة + Gemini API
 * بمفتاح مجاني من Google AI Studio، وGroq كبديل أول ما الأول يرجع خطأ أو 429.
 *
 * المفتاح **مش** في الملف ده ولا في أي ملف في الريبو. بيتحط في
 * Project Settings ← Script Properties:
 *   GEMINI_API_KEY   مفتاح من aistudio.google.com
 *   GROQ_API_KEY     مفتاح من console.groq.com (اختياري، للبديل)
 *   PROVIDER         GEMINI أو GROQ (الافتراضي GEMINI)
 *
 * النشر: Deploy ← New deployment ← Web app
 *   Execute as: Me   ·   Who has access: Anyone
 * ثم انسخ رابط /exec وحطه في ENDPOINT في الصفحات.
 */

var GEMINI_MODEL = 'gemini-2.0-flash';
var GROQ_MODEL = 'llama-3.3-70b-versatile';
var MAX_BODY = 4096;
var ALLOWED_HOSTS = ['ezz-library.pages.dev'];

function props_() {
  return PropertiesService.getScriptProperties();
}

function json_(obj, status) {
  return ContentService
    .createTextOutput(JSON.stringify(obj))
    .setMimeType(ContentService.MimeType.JSON);
}

function originAllowed_(e) {
  var h = (e && e.parameter && e.parameter.origin) || '';
  if (!h) return true;           // Apps Script مابيبعتش Origin؛ الفحص في السكريبت نفسه
  return ALLOWED_HOSTS.indexOf(h) >= 0;
}

function prompt_(body) {
  var q = String(body.question || '').slice(0, 500);
  var ctx = String(body.context || '').slice(0, 3000);
  return 'أنت مساعد مكتبة عز للذكاء الاصطناعي. جاوب بالعربية الفصحى المبسطة '
    + 'وباختصار (٤ أسطر كحد أقصى) اعتمادًا على المصادر دي فقط، ومن غير ما تخترع '
    + 'أي رقم أو رابط مش موجود فيها. لو المصادر مش كفاية قول كده بصراحة.\n\n'
    + 'المصادر:\n' + ctx + '\n\nالسؤال: ' + q;
}

function callGemini_(key, text) {
  var url = 'https://generativelanguage.googleapis.com/v1beta/models/'
    + GEMINI_MODEL + ':generateContent?key=' + encodeURIComponent(key);
  var res = UrlFetchApp.fetch(url, {
    method: 'post',
    contentType: 'application/json',
    muteHttpExceptions: true,
    payload: JSON.stringify({
      contents: [{ parts: [{ text: text }] }],
      generationConfig: { temperature: 0.2, maxOutputTokens: 400 }
    })
  });
  var code = res.getResponseCode();
  if (code !== 200) return { error: 'gemini_' + code };
  var d = JSON.parse(res.getContentText());
  var out = d && d.candidates && d.candidates[0] && d.candidates[0].content
    && d.candidates[0].content.parts && d.candidates[0].content.parts[0]
    && d.candidates[0].content.parts[0].text;
  return out ? { answer: String(out).trim() } : { error: 'gemini_empty' };
}

function callGroq_(key, text) {
  var res = UrlFetchApp.fetch('https://api.groq.com/openai/v1/chat/completions', {
    method: 'post',
    contentType: 'application/json',
    headers: { Authorization: 'Bearer ' + key },
    muteHttpExceptions: true,
    payload: JSON.stringify({
      model: GROQ_MODEL,
      temperature: 0.2,
      max_tokens: 400,
      messages: [{ role: 'user', content: text }]
    })
  });
  var code = res.getResponseCode();
  if (code !== 200) return { error: 'groq_' + code };
  var d = JSON.parse(res.getContentText());
  var out = d && d.choices && d.choices[0] && d.choices[0].message
    && d.choices[0].message.content;
  return out ? { answer: String(out).trim() } : { error: 'groq_empty' };
}

function doPost(e) {
  var body;
  try {
    body = JSON.parse((e && e.postData && e.postData.contents) || '{}');
  } catch (err) {
    return json_({ error: 'bad_body' }, 400);
  }
  if (JSON.stringify(body).length > MAX_BODY) return json_({ error: 'body_too_large' }, 413);
  if (!originAllowed_(e)) return json_({ error: 'origin_not_allowed' }, 403);
  if (!body.question) return json_({ error: 'no_question' }, 400);

  var p = props_();
  var provider = String(p.getProperty('PROVIDER') || 'GEMINI').toUpperCase();
  var text = prompt_(body);
  var tried = [];

  // الترتيب: المزوّد المختار الأول، والتاني بديل لو رجع خطأ أو حصة.
  var order = provider === 'GROQ' ? ['GROQ', 'GEMINI'] : ['GEMINI', 'GROQ'];
  for (var i = 0; i < order.length; i++) {
    var name = order[i];
    var key = p.getProperty(name + '_API_KEY');
    if (!key) { tried.push(name + ':no_key'); continue; }
    var r = name === 'GEMINI' ? callGemini_(key, text) : callGroq_(key, text);
    if (r.answer) return json_({ answer: r.answer, provider: name });
    tried.push(name + ':' + r.error);
  }
  return json_({ answer: null, reason: 'all_failed', tried: tried }, 200);
}

function doGet() {
  var p = props_();
  return json_({
    ok: true,
    provider: String(p.getProperty('PROVIDER') || 'GEMINI').toUpperCase(),
    gemini_key: !!p.getProperty('GEMINI_API_KEY'),
    groq_key: !!p.getProperty('GROQ_API_KEY')
  }, 200);
}
