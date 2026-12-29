// استقبال بلاغات الزوار: تخزين في KV + إشعار تيليجرام.
//
// ليه: الفورم القديم كان بيفتح mailto في بريد الزائر — اللي مش عنده بريد
// مضبوط على جهازه مكانش بيبعت أصلاً (عدّاد c-report-mail = صفر). البلاغ
// دلوقتي بيتحفظ على السيرفر وبيوصل إشعار، والفورم مبيقولش «تم» غير لما
// الرد يكون ٢٠٠ فعلاً.
//
// متغيرات البيئة (سيرفر-سايد بس، مش في أي ملف في الريبو):
//   REPORTS_KV          ربط KV لتخزين البلاغات
//   TELEGRAM_BOT_TOKEN  توكن بوت Ezz AI Experts
//   TELEGRAM_CHAT_ID    الشات اللي بيوصله الإشعار
//
// من غير REPORTS_KV ولا تيليجرام مضبوطين، الـendpoint بيرد 503 صريح
// (مش 200 كداب) عشان الفورم يقول الحقيقة.

const MAX_BODY = 4096;
const MAX_NOTE = 500;
const MAX_URL = 300;

function json(obj, status, extra) {
  return new Response(JSON.stringify(obj), {
    status,
    headers: Object.assign({
      'Content-Type': 'application/json; charset=utf-8',
      'Cache-Control': 'no-store'
    }, extra || {})
  });
}

function clean(s, max) {
  return String(s == null ? '' : s).replace(/[\u0000-\u001f\u007f]/g, ' ').trim().slice(0, max);
}

// ترتيب بسيط: مفتاح واحد لكل بلاغ بالوقت، ومفتاح عدّاد لكل IP في الساعة.
function hourKey(ip) {
  return 'rl:' + ip + ':' + new Date().toISOString().slice(0, 13);
}

export async function onRequestPost({ request, env }) {
  const declared = parseInt(request.headers.get('content-length') || '0', 10);
  if (declared > MAX_BODY) return json({ error: 'body_too_large', limit: MAX_BODY }, 413);

  let raw;
  try { raw = await request.text(); } catch (e) { return json({ error: 'bad_body' }, 400); }
  if (raw.length > MAX_BODY) return json({ error: 'body_too_large', limit: MAX_BODY }, 413);

  let body;
  try { body = JSON.parse(raw); } catch (e) { return json({ error: 'bad_json' }, 400); }

  // مصيدة السبام: خانة مخفية لازم تفضل فاضية.
  if (clean(body.company, 50)) return json({ ok: true, stored: false }, 200);

  const type = body.type === 'suggestion' ? 'suggestion' : 'broken';
  const url = clean(body.url, MAX_URL);
  const note = clean(body.note, MAX_NOTE);
  const contact = clean(body.contact, 120); // اختياري تمامًا
  if (!url && !note) return json({ error: 'empty' }, 400);

  const ip = request.headers.get('CF-Connecting-IP') || 'unknown';
  const kv = env.REPORTS_KV;
  const tgToken = env.TELEGRAM_BOT_TOKEN;
  const tgChat = env.TELEGRAM_CHAT_ID;

  if (!kv && !(tgToken && tgChat)) {
    return json({ error: 'not_configured' }, 503);
  }

  const ts = new Date().toISOString();

  // حد أقصى ١٠ بلاغات في الساعة من نفس الـIP.
  if (kv) {
    const k = hourKey(ip);
    const cur = parseInt((await kv.get(k)) || '0', 10);
    if (cur >= 10) return json({ error: 'rate_limited' }, 429);
    await kv.put(k, String(cur + 1), { expirationTtl: 7200 });
  }

  const id = ts.replace(/[-:.]/g, '') + '-' + Math.random().toString(36).slice(2, 8);
  const rec = { id, ts, type, url, note, contact, page: clean(body.page, 200) };

  let stored = false;
  if (kv) {
    try {
      await kv.put('report:' + id, JSON.stringify(rec));
      stored = true;
    } catch (e) { /* التخزين فشل: منكمل للإشعار ونقول الحقيقة */ }
  }

  let notified = false;
  if (tgToken && tgChat) {
    const lines = [
      type === 'suggestion' ? 'اقتراح مورد — مكتبة عز' : 'بلاغ رابط متوقف — مكتبة عز',
      url ? 'الرابط: ' + url : '',
      note ? 'الملاحظات: ' + note : '',
      rec.page ? 'من صفحة: ' + rec.page : '',
      contact ? 'تواصل (اختياري): ' + contact : '',
      'الوقت: ' + ts,
      'رقم البلاغ: ' + id
    ].filter(Boolean);
    try {
      const r = await fetch('https://api.telegram.org/bot' + tgToken + '/sendMessage', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ chat_id: tgChat, text: lines.join('\n'), disable_web_page_preview: true })
      });
      notified = r.ok;
    } catch (e) { /* الإشعار فشل: البلاغ متخزن على الأقل */ }
  }

  if (!stored && !notified) return json({ error: 'delivery_failed' }, 502);
  return json({ ok: true, stored, notified, id }, 200);
}

export async function onRequestGet() {
  return json({ error: 'method_not_allowed' }, 405, { Allow: 'POST' });
}
