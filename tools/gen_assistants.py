#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate the 14 section assistants (one engine, 14 personas) for Ezz library.

Each page embeds that section's own verified index, greets in the owner's format,
and posts {question, context, section} to the grounded Cloudflare Worker.
"""
import io, json, os, html, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assistants')
SITE = 'https://ezz-library.pages.dev'

AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')

def ar(n):
    return str(n).translate(AR)

def esc(s):
    return html.escape(str(s), quote=True)

# id, bot name, section title, scope line, catalog keys, section page, referral hint
PERSONAS = [
    ('islamic', 'مساعد عز الإسلامي', 'القسم الإسلامي والمعرفة الإيمانية',
     'القرآن وعلومه، التفسير، السنة والحديث، العقيدة، الفقه، السيرة، التاريخ الإسلامي، الأذكار',
     [], 'islamic/index.html', 'مساعد عز الإسلامي'),
    ('laws', 'مساعد عز القانوني', 'المكتبة القانونية',
     'القوانين واللوائح المصرية، مواد القانون ونصوصها ومراجعها',
     ['LAW'], 'laws/index.html', 'مساعد عز القانوني'),
    ('opps', 'مساعد عز للفرص', 'بوابة الفرص',
     'المنح الدراسية، التدريب، الوظائف، فرص التعلم والتمويل',
     ['SCH', 'JOB', 'CRS'], 'opps/index.html', 'مساعد عز للفرص'),
    ('ai', 'مساعد عز للذكاء الاصطناعي', 'مكتبة الذكاء الاصطناعي',
     'أدوات الذكاء الاصطناعي وتطبيقاته في الكتابة والصور والفيديو والصوت والتحليل',
     ['AI'], 'ai.html', 'مساعد عز للذكاء الاصطناعي'),
    ('design', 'مساعد عز للتصميم', 'مكتبة التصميم والجرافيك',
     'التصميم والجرافيك وصناعة المحتوى البصري', ['DIS', 'ART', 'MEDIA'], 'design.html', 'مساعد عز للتصميم'),
    ('dev', 'مساعد عز للبرمجة', 'مكتبة البرمجة والتكنولوجيا',
     'البرمجة وتطوير المواقع والتطبيقات وقواعد البيانات', ['DEV', 'SEC'], 'dev.html', 'مساعد عز للبرمجة'),
    ('marketing', 'مساعد عز للتسويق', 'مكتبة التسويق والأعمال',
     'التسويق الإلكتروني والتجارة الإلكترونية والمبيعات', ['MKT'], 'marketing.html', 'مساعد عز للتسويق'),
    ('management', 'مساعد عز للإدارة', 'مكتبة الإدارة والقيادة',
     'الإدارة والقيادة والموارد البشرية وإدارة المشروعات', ['MGT'], 'management.html', 'مساعد عز للإدارة'),
    ('research', 'مساعد عز للبحث العلمي', 'مكتبة البحث العلمي',
     'البحث العلمي والدراسات والمكتبات الرقمية والمراجع', ['BOOK', 'GRAD'], 'research.html', 'مساعد عز للبحث العلمي'),
    ('education', 'مساعد عز للتعليم', 'المكتبة التعليمية',
     'التعليم قبل الجامعي والجامعي والبرامج الأكاديمية', ['EDU', 'UNI'], 'education.html', 'مساعد عز للتعليم'),
    ('engineering', 'مساعد عز للهندسة والعلوم', 'مكتبة الهندسة والعلوم',
     'الهندسة والعلوم والبيئة والطاقة', ['ENV'], 'engineering.html', 'مساعد عز للهندسة والعلوم'),
    ('languages', 'مساعد عز للغات', 'مكتبة اللغات والثقافة',
     'تعلم اللغات والترجمة', ['LANG'], 'languages.html', 'مساعد عز للغات'),
    ('selfdev', 'مساعد عز للتطوير الذاتي', 'مكتبة تطوير الذات والمهارات',
     'المهارات الشخصية وإدارة الوقت والإنتاجية', ['PROD'], 'selfdev.html', 'مساعد عز للتطوير الذاتي'),
    ('templates', 'مساعد عز للقوالب', 'مكتبة القوالب والموارد الجاهزة',
     'القوالب والنماذج والموارد الجاهزة للاستخدام', ['GOV', 'FIN', 'HLTH'], 'templates.html', 'مساعد عز للقوالب'),
]

GREETING = ('أهلاً بك في {bot}، مساعدك الذكي المتخصص ضمن مكتبة عز للذكاء الاصطناعي. '
            'أنا هنا لمساعدتك في جميع الاستفسارات والمهام المتعلقة بمجال {sec}. '
            'يمكنك أن تطلب مني الشرح أو التحليل أو البحث أو إعداد التقارير والخطط أو حل المشكلات '
            'أو تنفيذ أي مهمة تدخل ضمن تخصصي. وإذا كان طلبك متعلقًا بقسم آخر، سأرشدك إلى مساعد عز المتخصص فيه. '
            'كيف يمكنني مساعدتك اليوم؟')


def load_islamic():
    d = json.load(io.open(os.path.join(ROOT, 'data/islamic_sources.json'), encoding='utf-8'))
    items = []
    for s in d['subsections']:
        for x in s['sources']:
            items.append({'name': x['name'], 'desc': x['coverage'], 'url': x['url'],
                          'tag': s['ar'], 'meta': ('تحقق يدويًا' if x.get('manual') else 'تحقق') + ': ' + x['verified']})
    return items


def load_catalog(keys):
    d = json.load(io.open(os.path.join(ROOT, 'catalog/data/catalog.json'), encoding='utf-8'))
    items = []
    for r in d['records']:
        if r.get('sec') not in keys:
            continue
        items.append({'name': r.get('name', ''), 'desc': r.get('desc', ''), 'url': r.get('url', ''),
                      'tag': r.get('sub', ''), 'meta': 'آخر فحص للرابط: ' + str(r.get('checked', ''))})
    return items


def index_for(p):
    pid, _, _, _, keys, _, _ = p
    if pid == 'islamic':
        return load_islamic()
    if pid == 'laws':
        return law_index() + load_catalog(['LAW'])
    if pid == 'opps':
        return opps_index() + load_catalog(['SCH', 'JOB', 'CRS'])
    return load_catalog(keys)


def law_index():
    base = os.path.join(ROOT, 'laws')
    out = []
    for name in sorted(os.listdir(base)):
        p = os.path.join(base, name, 'index.html')
        if not os.path.isfile(p):
            continue
        h = io.open(p, encoding='utf-8').read()
        t = h.split('<title>')[1].split('</title>')[0] if '<title>' in h else name
        out.append({'name': t.strip(), 'desc': 'صفحة قانون في المكتبة القانونية', 'url': '../laws/%s/index.html' % name,
                    'tag': 'قانون', 'meta': 'صفحة داخل المكتبة'})
    return out


def opps_index():
    base = os.path.join(ROOT, 'opps')
    out = []
    for name in ['finder.html', 'scholarships.html', 'courses.html', 'careers.html', 'alerts.html']:
        p = os.path.join(base, name)
        if not os.path.isfile(p):
            continue
        h = io.open(p, encoding='utf-8').read()
        t = h.split('<title>')[1].split('</title>')[0] if '<title>' in h else name
        out.append({'name': t.strip(), 'desc': 'صفحة داخل بوابة الفرص', 'url': '../opps/' + name,
                    'tag': 'فرص', 'meta': 'صفحة داخل المكتبة'})
    return out


PAGE_JS = r"""
<script>
(function(){
  var IDX = window.AS_INDEX || [], SECTION = window.AS_SECTION || '', BOT = window.AS_BOT || '';
  var q = document.getElementById('aq'), out = document.getElementById('aout'), btn = document.getElementById('ago');
  var ENDPOINT = '/api/ask';
  function norm(s){
    return (s||'').toString().replace(/[\u064B-\u0652\u0670\u0640]/g,'')
      .replace(/[\u0623\u0625\u0622\u0671]/g,'\u0627').replace(/\u0649/g,'\u064A')
      .replace(/\u0629/g,'\u0647').replace(/\s+/g,' ').trim().toLowerCase();
  }
  function esc(s){ return String(s).replace(/[&<>"]/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); }
  function block(t, inner){ return '<section class="ans-block"><h3>'+t+'</h3>'+inner+'</section>'; }
  function note(t){ return '<p class="reader-note">'+t+'</p>'; }
  var STOP = {'عن':1,'في':1,'من':1,'على':1,'الى':1,'إلى':1,'ما':1,'هل':1,'هو':1,'هي':1,'التي':1,'الذي':1,'مع':1,'او':1,'أو':1,'ثم':1,'قد':1,'لا':1,'كل':1,'كيف':1,'ايه':1,'إيه':1};
  function search(tokens){
    var hits = [];
    IDX.forEach(function(it){
      var hay = norm([it.name, it.desc, it.tag].join(' ')), score = 0;
      tokens.forEach(function(t){
        if (hay.indexOf(t) >= 0) { score += 2; if (norm(it.name).indexOf(t) >= 0) score += 3; }
      });
      if (score > 0 && score >= tokens.length * 2) hits.push({s: score, x: it});
    });
    hits.sort(function(a,b){ return b.s - a.s; });
    return hits.slice(0, 6).map(function(h){ return h.x; });
  }
  function card(x){
    return '<article class="src"><div class="src-h"><h3>'+esc(x.name)+'</h3></div>'+
      '<p>'+esc(x.desc)+'</p>'+
      '<div class="src-meta"><span class="tag">'+esc(x.tag)+'</span></div>'+
      '<div class="src-foot"><a href="'+esc(x.url)+'" target="_blank" rel="noopener">'+esc(String(x.url).replace(/^https?:\/\//,'').replace(/^\.\.\//,''))+'</a>'+
      '<span class="chk">'+esc(x.meta)+'</span></div></article>';
  }
  function loose(tokens){
    var scored = IDX.map(function(x){
      var hay = norm(x.name + ' ' + x.desc + ' ' + x.tag), s = 0;
      tokens.forEach(function(t){
        if (t.length < 3) return;
        var stem = t.slice(0, Math.max(3, Math.ceil(t.length * 0.6)));
        if (hay.indexOf(stem) >= 0) s++;
      });
      return {x: x, s: s};
    }).filter(function(o){ return o.s > 0; });
    scored.sort(function(a, b){ return b.s - a.s; });
    return scored.slice(0, 3).map(function(o){ return o.x; });
  }
  function run(){
    var raw = q.value.trim();
    if (raw.length < 3) { out.innerHTML = note('اكتب سؤالك أو موضوعك أولًا (٣ أحرف على الأقل).'); return; }
    var tokens = norm(raw).split(' ').filter(function(t){ return t.length > 1 && !STOP[t]; });
    if (!tokens.length) tokens = norm(raw).split(' ').filter(function(t){ return t.length > 1; });
    var srcs = search(tokens);
    var looseMode = false;
    if (!srcs.length) { srcs = loose(tokens); looseMode = !!srcs.length; }
    var parts = [], CTX = [];
    if (srcs.length) {
      srcs.forEach(function(x){ CTX.push('مصدر: ' + x.name + ' — ' + x.desc + ' (الرابط: ' + x.url + '، ' + x.meta + ')'); });
      parts.push(block(looseMode ? 'أقرب مصادر في القسم' : 'مصادر من القسم', srcs.map(card).join('')));
    } else {
      parts.push(block('مفيش تطابق مباشر — دي مصادر القسم',
        note('مفيش مصدر في القسم بيطابق سؤالك زي ما هو مكتوب. دي أول مصادر القسم، أو جرّب كلمة مفتاحية أقصر.') + IDX.slice(0,5).map(card).join('')));
    }
    out.innerHTML = parts.join('');
    if (!CTX.length) return;
    var box = document.createElement('div');
    box.className = 'ai-box';
    out.insertBefore(box, out.firstChild);
    var FALLBACK = 'مش لاقي إجابة واضحة في مصادر القسم، جرّب تسأل بطريقة تانية.';
    function foreign(t){
      t = String(t||'');
      for (var i=0;i<t.length;i++){
        var c = t.charCodeAt(i);
        if (c < 128) continue;
        if (c >= 0x0600 && c <= 0x06FF) continue;
        if (c >= 0x0750 && c <= 0x077F) continue;
        if (c >= 0xFB50 && c <= 0xFDFF) continue;
        if (c >= 0xFE70 && c <= 0xFEFF) continue;
        return true;
      }
      return false;
    }
    function render(txt){
      box.innerHTML = block('إجابة ' + BOT,
        '<p class="ai-answer">' + esc(txt) + '</p>' +
        note('إجابة مبنية على مصادر القسم المعروضة أدناه فقط. راجعها في المصدر نفسه؛ المعتمد نص المصدر لا الصياغة.'));
    }
    function ask(cb){
      fetch(ENDPOINT, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question: raw, context: CTX.join(' | '), section: SECTION })
      }).then(function(r){ if (!r.ok) throw 0; return r.json(); })
        .then(function(d){ cb(d && d.answer ? String(d.answer) : null); })
        .catch(function(){ cb(null); });
    }
    ask(function(a1){
      if (a1 && !foreign(a1)) { render(a1); return; }
      ask(function(a2){
        if (a2 && !foreign(a2)) { render(a2); return; }
        // (١ يناير ٢٠٢٧) مسار محلي بدل رسالة «مش لاقي»: حصة Workers خلصت
        // (Error 1027 من كلاودفلير) فالبوت مالوش رد. الزائر مايلاقيش صفحة ميتة:
        // بيشوف أقرب مصادر القسم من الفهرس المحلي، ومكتوب له صريح إن ده بحث
        // في المكتبة مش إجابة ذكاء اصطناعي. أول ما الحصة ترجع، الرد بيرجع لوحده.
        box.innerHTML = block('بحث في المكتبة — مش إجابة ذكاء اصطناعي',
          note('المساعد الذكي مش متاح دلوقتي. دي أقرب مصادر القسم لسؤالك من فهرس المكتبة نفسه.') +
          (srcs.length ? srcs.map(card).join('') : IDX.slice(0,5).map(card).join('')));
      });
    });
  }
  btn.addEventListener('click', run);
  document.getElementById('aform').addEventListener('submit', function(e){ e.preventDefault(); run(); });
})();
</script>
"""


def page(p, items):
    pid, bot, sec, scope, keys, href, _ = p
    data = json.dumps(items, ensure_ascii=False).replace('</', '<\\/')
    greeting = GREETING.format(bot=esc(bot), sec=esc(sec))
    body = (
        '<header class="hdr"><div class="wrap hdr-in"><a class="brand" href="../index.html">'
        '<img src="../logo.svg" alt="" width="40" height="40"><span class="brand-t"><strong>مكتبة عز <span>الشاملة</span></strong>'
        '<small>%s</small></span></a></div></header>'
        '<section class="isl-hero" style="padding:38px 0 30px"><div class="wrap">'
        '<a class="isl-back" href="index.html" style="color:#C8A45C">→ كل مساعدي مكتبة عز</a>'
        '<h1 style="font-size:30px">%s<span>%s</span></h1>'
        '<p>%s</p></div></section>'
        '<section class="isl-sec"><div class="wrap">'
        '<div class="isl-note" style="margin-bottom:18px"><b>رسالة الترحيب:</b><p>%s</p>'
        '<p class="reader-note">إجاباتي من مصادر هذا القسم الموثقة فقط، وباسم كل مصدر. لو مش موجود في مصادر القسم أقولك بصراحة، '
        'وأرشدك للمساعد المتخصص. مش بديل عن المفتي أو المحامي، ومش باخترع مرجعًا ولا رقم مادة ولا رابطًا.</p></div>'
        '%s'
        '<div class=\"isl-note\" style=\"margin-bottom:14px\"><b>قبل ما تكتب:</b> سؤالك بيتبعت لخدمة ذكاء اصطناعي مجانية (Cloudflare) عشان تصيغ الإجابة، فما تكتبش بيانات شخصية ولا بيانات شغل (أسماء، أرقام، عناوين، مستندات، تفاصيل خاصة). البحث في مصادر القسم بيشتغل على جهازك من غير ما يتبعت أي حاجة لأي جهة.</div>'
        '<form id="aform" class="reader-row" style="margin-bottom:12px">'
        '<div style="flex:1"><label for="aq">سؤالك في %s</label>'
        '<input id="aq" type="search" placeholder="اكتب سؤالك أو موضوعك"></div>'
        '<div><button id="ago" type="submit">اسأل</button></div></form>'
        '<div id="aout"></div>'
        '<div class="isl-note" style="margin-top:22px"><b>حدود هذا المساعد:</b><ul>'
        '<li>يعمل داخل قسمه فقط، ويحيل لغيره بصراحة بدون ما يدّعي إنه حوّلك.</li>'
        '<li>كل إجابة مربوطة بمصدر من مصادر القسم، ولو مفيش مصدر يقول «مش موجود في مصادر القسم».</li>'
        '<li>لا يخترع مرجعًا ولا اسم كتاب ولا رقم مادة ولا رابطًا.</li>'
        '<li>%s</li></ul></div>'
        '</div></section>'
        '</main>'
        '<footer class="ftr"><div class="wrap ftr-in"><div>مكتبة عز للذكاء الاصطناعي · %s</div>'
        '<div class="fl"><a href="index.html">كل المساعدين</a><a href="../%s">صفحة القسم</a>'
        '<a href="../index.html">المكتبة</a></div></div></footer>'
    ) % (esc(sec), esc(bot), esc(sec), esc(scope), greeting,
         ('<div class="isl-note" style="margin-bottom:16px"><b>قارئ القرآن والتفسير والحديث:</b> '
          'للبحث في نص المصحف وآية برقمها وحديث بالكتاب والرقم، افتح '
          '<a href="../islamic/assistant.html">المساعد الإسلامي الكامل</a> — نفس القسم، مع محركات الآيات والأحاديث.</div>'
          if pid == 'islamic' else ''),
         esc(sec),
         'القانوني يعرض نص المادة ومرجعها ولا يقدم رأيًا قانونيًا.' if pid == 'laws' else
         ('درجة الحديث تُنسب إلى العالم ومرجعه، ولا فتوى.' if pid == 'islamic' else
          'لا يقدم رأيًا قانونيًا ولا فتوى.'),
         esc(sec), esc(href))
    head = ('<!doctype html>\n<html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="google" content="notranslate">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            # (٢ يناير ٢٠٢٧، محمد) المساعدين مش ظاهرين في المكتبة ولا في البحث:
            # الصفحات شغالة بالرابط المباشر بس، ومش في الـsitemap.
            '<meta name="robots" content="noindex,nofollow">'
            '<title>%s — مساعدو مكتبة عز</title>'
            '<meta name="description" content="%s: مساعد ذكي متخصص يعمل على مصادر القسم الموثقة داخل مكتبة عز.">'
            '<link rel="canonical" href="%s/assistants/%s">'
            '<meta property="og:title" content="%s — مساعدو مكتبة عز">'
            '<meta property="og:url" content="%s/assistants/%s.html">'
            '<link rel="icon" href="../favicon-32.png" sizes="32x32">'
            '<link rel="stylesheet" href="../fonts.css"><link rel="stylesheet" href="../style.css">'
            '<link rel="stylesheet" href="../islamic/islamic.css"><link rel="stylesheet" href="/hdr3.css"></head><body>'
            '<a class="skip" href="#main" data-i18n="skip">تخطي إلى المحتوى</a><main id="main">'
            % (esc(bot), esc(sec), SITE, pid, esc(bot), SITE, pid))
    script = ('<script>window.AS_INDEX = %s; window.AS_SECTION = %s; window.AS_BOT = %s;</script>%s'
              % (data, json.dumps(pid), json.dumps(bot, ensure_ascii=False), PAGE_JS))
    return head + body + script + '<script src="../a11y.js" defer></script></body></html>\n'


def hub():
    cards = []
    for p in PERSONAS:
        pid, bot, sec, scope, keys, href, _ = p
        cards.append('<a class="isl-card" href="%s.html"><span class="n">%s</span><h3>%s</h3><p>%s</p>'
                     '<span class="c">%s مصدرًا</span></a>'
                     % (pid, esc(sec), esc(bot), esc(scope), ar(len(index_for(p)))))
    body = ('<section class="isl-hero"><div class="wrap"><span class="isl-kicker">مساعدو مكتبة عز · Ezz Assistants</span>'
            '<h1>أربعة عشر مساعدًا متخصصًا<span>محرك واحد، وشخصية لكل قسم</span></h1>'
            '<p>كل مساعد يعمل على مصادر قسمه الموثقة فقط، ويذكر مصدر كل إجابة، ويقول بصراحة عندما لا يجد، '
            'ويحيلك إلى المساعد المتخصص في القسم الآخر.</p></div></section>'
            '<section class="isl-sec"><div class="wrap"><h2>المساعدون</h2>'
            '<div class="isl-grid">%s</div>'
            '<div class="isl-note" style="margin-top:22px"><b>قواعد عامة:</b><ul>'
            '<li>لا اختراع لمرجع أو كتاب أو رقم مادة أو رابط.</li>'
            '<li>لا فتوى ولا رأي قانوني؛ الإحالة إلى أهل الاختصاص.</li>'
            '<li>كل مساعد يجاوب في قسمه، ويحيل لغيره بصراحة.</li>'
            '<li>المصادر المجانية فقط، وكل مصدر بتاريخ تحقق.</li></ul></div>'
            '</div></section>' % ''.join(cards))
    head = ('<!doctype html>\n<html lang="ar" dir="rtl"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            # (٢ يناير ٢٠٢٧، محمد) المساعدين مش ظاهرين في المكتبة ولا في البحث:
            # الصفحات شغالة بالرابط المباشر بس، ومش في الـsitemap.
            '<meta name="robots" content="noindex,nofollow">'
            '<title>مساعدو مكتبة عز — أربعة عشر مساعدًا متخصصًا</title>'
            '<meta name="description" content="أربعة عشر مساعدًا ذكيًا متخصصًا داخل مكتبة عز، كل واحد يعمل على مصادر قسمه الموثقة.">'
            '<link rel="canonical" href="%s/assistants/">'
            '<link rel="icon" href="../favicon-32.png" sizes="32x32">'
            '<link rel="stylesheet" href="../fonts.css"><link rel="stylesheet" href="../style.css">'
            '<link rel="stylesheet" href="../islamic/islamic.css"><link rel="stylesheet" href="/hdr3.css"></head><body>'
            '<a class="skip" href="#main" data-i18n="skip">تخطي إلى المحتوى</a><main id="main">' % SITE)
    foot = ('</main><footer class="ftr"><div class="wrap ftr-in"><div>مكتبة عز للذكاء الاصطناعي · مساعدون متخصصون</div>'
            '<div class="fl"><a href="../index.html">المكتبة</a><a href="../islamic/index.html">المكتبة الإسلامية</a>'
            '<a href="../laws/index.html">المكتبة القانونية</a></div></div></footer>')
    return head + body + foot + '<script src="../a11y.js" defer></script></body></html>\n'


def main():
    os.makedirs(OUT, exist_ok=True)
    files = {'index.html': hub()}
    counts = {}
    for p in PERSONAS:
        items = index_for(p)
        counts[p[0]] = len(items)
        files['%s.html' % p[0]] = page(p, items)
    for name, content in files.items():
        io.open(os.path.join(OUT, name), 'w', encoding='utf-8').write(content)
    print(json.dumps(counts, ensure_ascii=False))
    # مفيش auto-chain هنا: المولّد بقى خطوة في tools/chain.py، والخطوات اللي
    # بتزخرف الصفحات (CSP · manifest · soc.css · og · brand3) بعديه في السلسلة.
    # مولّد بينادي السلسلة اللي بتناديه = حلقة هشة (اتشالت ٢٨ ديسمبر).


if __name__ == '__main__':
    main()
