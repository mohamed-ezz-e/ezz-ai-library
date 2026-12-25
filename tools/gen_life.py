# -*- coding: utf-8 -*-
"""Generate the section 15 directory (life/) from data/life_services.json."""
import json, html, io, os, re

SITE = 'https://ezz-library.pages.dev'
D = json.load(open('data/life_services.json', encoding='utf-8'))
OUT = 'life'
CSP_META = """<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'unsafe-inline' https:; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob: https:; connect-src 'self' https: wss:; font-src 'self' data:; object-src 'none'; base-uri 'self'; form-action 'self'">
"""

def esc(s):
    return html.escape(s or '', quote=True)

AR = '٠١٢٣٤٥٦٧٨٩'
def arabic(n):
    return ''.join(AR[int(c)] if c.isdigit() else c for c in str(n))

MONTHS = {1:'يناير',2:'فبراير',3:'مارس',4:'أبريل',5:'مايو',6:'يونيو',7:'يوليو',8:'أغسطس',9:'سبتمبر',10:'أكتوبر',11:'نوفمبر',12:'ديسمبر'}
def ar_date(iso):
    y, m, d = iso.split('-')
    return '%s %s %s' % (arabic(int(d)), MONTHS[int(m)], arabic(y))

NAV = [('../index.html','الرئيسية',''),('../latest.html','أحدث الإضافات',''),('../index.html#sections','الأقسام',''),
       ('../islamic/index.html','المكتبة الإسلامية',''),('../assistants/index.html','المساعدون',''),
       ('../catalog/index.html','الفهرس الشامل',''),('../studies/index.html','المكتبة التعليمية',''),
       ('../opps/index.html','بوابة الفرص',''),('../laws/index.html','القوانين',''),
       ('../catalog/about.html','عن المكتبة','')]

def header():
    links = ''.join('<a href="%s">%s</a>' % (h, t) for h, t, _ in NAV)
    return ('<header class="hdr"><div class="wrap hdr-in">'
            '<a class="brand" href="../index.html" aria-label="مكتبة عز">'
            '<img src="../logo.svg" alt="" width="40" height="40">'
            '<span class="brand-t"><strong>مكتبة عز <span>الشاملة</span></strong>'
            '<small>دليل الخدمات اليومية</small></span></a>'
            '<nav class="nav" aria-label="التنقل">%s</nav></div></header>' % links)

FOOTER = ('<footer class="ftr"><div class="wrap ftr-in">'
          '<div>دليل الخدمات اليومية · مكتبة عز للذكاء الاصطناعي</div>'
          '<div class="fl"><a href="index.html">الدليل</a><a href="search.html">البحث</a>'
          '<span class="f-follow"><a class="tg-follow" href="https://t.me/Ezz_library" target="_blank" rel="noopener noreferrer">تابع القناة</a><a class="fb-follow" href="https://www.facebook.com/groups/2669027500204753/" target="_blank" rel="noopener noreferrer">جروب المكتبة على فيسبوك</a></span>'
          '<a href="guide.html">المساعد الإرشادي</a><a href="../report.html">بلاغ عن رابط</a>'
          '<a href="../index.html">المكتبة</a></div></div></footer>')

def page(title, desc, body, script='', path=''):
    canon = ''
    if path:
        url = '%s/%s' % (SITE, path)
        # the canonical is the URL the host answers with 200: no .html, and a
        # directory page ends in a slash (Cloudflare 308s /x.html -> /x)
        url = re.sub(r'/index\.html$', '/', url)
        url = re.sub(r'\.html$', '', url)
        canon = ('<link rel="canonical" href="%s">\n<meta property="og:url" content="%s">\n' % (url, url))
    return ('<!doctype html>\n<html lang="ar" dir="rtl"><head><meta charset="utf-8">\n'
            '%s'
            '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
            '<title>%s</title>\n<meta name="description" content="%s">\n'
            '<meta property="og:title" content="%s">\n<meta property="og:description" content="%s">\n%s'
            '<link rel="icon" href="../favicon-32.png" sizes="32x32">\n'
            '<link rel="apple-touch-icon" href="../apple-touch-icon.png">\n'
            '<link rel="stylesheet" href="../fonts.css">\n'
            '<link rel="stylesheet" href="../style.css">\n'
            '<link rel="stylesheet" href="life.css">\n</head><body>\n'
            '<a class="skip" href="#main" data-i18n="skip">تخطي إلى المحتوى</a>\n<main id="main">\n%s\n%s\n</main>\n%s\n'
            '<script src="../a11y.js" defer></script>\n</body></html>\n'
            % (CSP_META, esc(title), esc(desc), esc(title), esc(desc), canon, header(), body, FOOTER + script))

CSS = """
.life-hero{background:linear-gradient(135deg,#0A1A33,#12294d);color:#fff;padding:46px 0 40px}
.life-hero .kick{color:#C8A45C;font-weight:700;font-size:13px;letter-spacing:.4px}
.life-hero h1{font-size:34px;margin:10px 0 6px;line-height:1.3}
.life-hero h1 span{display:block;font-size:16px;color:#C8A45C;font-weight:600;margin-top:8px}
.life-hero p{color:#c9d4e4;max-width:760px;line-height:1.9;margin-top:10px}
.life-stats{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-top:22px}
.life-stat{background:rgba(255,255,255,.07);border:1px solid rgba(200,164,92,.35);border-radius:14px;padding:14px;text-align:center}
.life-stat b{display:block;font-size:26px;color:#C8A45C}
.life-stat span{font-size:12px;color:#c9d4e4}
.life-sec{padding:34px 0}
.life-sec h2{font-size:24px;margin-bottom:6px}
.life-sec .lead{color:#5b6b82;line-height:1.9;max-width:820px;margin-bottom:18px}
.lgrid{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}
.lcard{display:block;background:#fff;border:1px solid #E3E8F0;border-radius:16px;padding:18px;text-decoration:none;color:inherit;transition:.15s}
.lcard:hover{border-color:#C8A45C;transform:translateY(-2px)}
.lcard .ic{font-size:22px}
.lcard h3{font-size:16px;margin:8px 0 6px;color:#0A1A33}
.lcard p{font-size:13px;color:#5b6b82;line-height:1.8;margin:0}
.lcard .c{display:inline-block;margin-top:10px;font-size:12px;color:#8a6a22;background:#FBF5E6;border-radius:999px;padding:3px 10px}
.svc{background:#fff;border:1px solid #E3E8F0;border-radius:16px;padding:18px;margin-bottom:14px}
.svc-h{display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;align-items:baseline}
.svc-h h3{font-size:18px;color:#0A1A33;margin:0}
.svc .ent{color:#5b6b82;font-size:13px;margin-top:4px}
.svc .dsc{color:#33415c;line-height:1.9;margin:10px 0 0}
.svc table{width:100%;border-collapse:collapse;margin-top:12px;font-size:13px}
.svc th,.svc td{border-top:1px dashed #E3E8F0;padding:7px 4px;text-align:right;vertical-align:top;line-height:1.7}
.svc th{width:150px;color:#8a6a22;font-weight:600}
.svc td{color:#33415c}
.svc .go{display:inline-block;margin-top:12px;background:#0A1A33;color:#fff;border-radius:10px;padding:9px 16px;text-decoration:none;font-size:13px}
.svc .go:hover{background:#C8A45C;color:#0A1A33}
.svc .go2{background:#fff;color:#0A1A33;border:1px solid #C8A45C;margin-right:8px}
.svc .go2:hover{background:#C8A45C;color:#0A1A33}
.aut{border:1px solid #E3E8F0;border-radius:16px;padding:18px;margin-bottom:14px;background:#fff}
.aut h3{margin:0 0 4px;font-size:18px;color:#0A1A33}
.aut table{width:100%;border-collapse:collapse;margin-top:10px;font-size:13px}
.aut th,.aut td{border-top:1px dashed #E3E8F0;padding:7px 4px;text-align:right;vertical-align:top;line-height:1.7}
.aut th{width:150px;color:#8a6a22;font-weight:600}
.aut a{color:#0A1A33}
.badge{font-size:12px;border-radius:999px;padding:3px 10px;background:#EAF6EC;color:#1d6b32;border:1px solid #cfe9d5}
.badge.warn{background:#FBF5E6;color:#8a6a22;border-color:#EBDDB6}
.note{background:#FBF7EC;border:1px solid #EBDDB6;border-radius:14px;padding:14px 16px;color:#5b4a1f;line-height:1.9;margin-top:18px;font-size:14px}
.filters{display:flex;gap:10px;flex-wrap:wrap;margin:14px 0 18px}
.filters input,.filters select{font-family:inherit;font-size:14px;padding:10px 12px;border:1px solid #D8DFEA;border-radius:10px;background:#fff;color:#0A1A33}
.filters input{flex:1;min-width:220px}
.res{font-size:13px;color:#5b6b82;margin-bottom:12px}
@media(max-width:1000px){.lgrid{grid-template-columns:repeat(2,1fr)}.life-stats{grid-template-columns:repeat(2,1fr)}}
@media(max-width:620px){.lgrid{grid-template-columns:1fr}.life-hero h1{font-size:26px}.svc th{width:110px}}
"""
io.open(os.path.join(OUT, 'life.css'), 'w', encoding='utf-8').write(CSS)

AUTS = {a['id']: a for a in json.load(io.open('data/life_authorities.json', encoding='utf-8'))['authorities']}
AUT_CHECKED = ar_date(max([a['verified'] for a in AUTS.values() if a.get('verified')] or ['1970-01-01']))
SUBS = D['subsections']
SVCS = D['services']
# the newest verification date in the data: the index must never show an older
# date than the service pages it links to
CHECKED = ar_date(max([D['checked']] + [s['verified'] for s in D['services'] if s.get('verified')]))
REMOVED = D.get('removed', [])

# تاريخ التحقق بيتحسب من بيانات الصفحة نفسها مش من تاريخ عام، عشان كل صفحة تعرض
# آخر يوم اتحققت فيه خدماتها هي، وميبقاش فيها تاريخ أحدث من الواقع
def sub_date(k):
    ds = [s['verified'] for s in SVCS if s['sub'] == k and s.get('verified')]
    return ar_date(max(ds)) if ds else 'لا يوجد بعد'

# حالة الرابط بتتعرض بالعربي. 'works' معناها الصفحة شغالة والجهة بتنشر بيانات مختصرة،
# مش إن الخدمة مش متحققة — التفصيل في ملاحظات الخدمة
STATUS_AR = {'ok': 'متحقق', 'works': 'متحقق · بيانات مختصرة'}

def status_ar(s):
    return STATUS_AR.get(s['status'], s['status'])

def status_live(s):
    return 'يعمل ومتحقق منه' if s['status'] in ('ok', 'works') else s['status']

def sub_name(k):
    return next(s['ar'] for s in SUBS if s['key'] == k)

def count_in(k):
    return len([s for s in SVCS if s['sub'] == k])

def svc_block(s):
    rows = [('الجهة المقدمة', s['entity']), ('الدولة', 'مصر'), ('التصنيف الرئيسي', s['cat']),
            ('التصنيف الفرعي', s['subcat'] or 'غير متاح'), ('المستفيدون', '، '.join(s['audience'])),
            ('شروط الاستفادة', s['conditions']), ('المستندات المطلوبة', s['docs']),
            ('الرسوم المعلنة', s['fees']), ('المدة الزمنية', s['duration']),
            ('وسيلة تواصل رسمية', s['phone']), ('صفحة رسمية', s['social']),
            ('نوع الخدمة', s['cost']), ('آخر تحقق', ar_date(s['verified'])),
            ('حالة الرابط', status_live(s))]
    a = AUTS.get(s.get('authority') or '')
    if a:
        rows += [('الخط الساخن', a['hotline'] or 'الجهة لا تنشر'),
                 ('خطوط خدمة أخرى', a['service_lines'] or 'الجهة لا تنشر'),
                 ('البريد والشكاوى', a['complaints'] or 'الجهة لا تنشر'),
                 ('عنوان الجهة', a['address'] or 'الجهة لا تنشر')]
    if s.get('apply_url'):
        rows += [('التقديم الإلكتروني', s['apply_url'])]
    elif s.get('apply_note'):
        rows += [('التقديم الإلكتروني', 'لا يوجد رابط مباشر — ' + s['apply_note'])]
    trs = ''.join('<tr><th>%s</th><td>%s</td></tr>' % (esc(k), esc(v)) for k, v in rows)
    steps = ('<tr><th>خطوات الخدمة</th><td>%s</td></tr>' % esc(' ← '.join(s['steps']))) if s['steps'] else \
            '<tr><th>خطوات الخدمة</th><td>%s</td></tr>' % esc('غير متاح على مصدر متحقق بعد — تُقرأ من صفحة الجهة.')
    note = ('<div class="note">%s</div>' % esc(s['notes'])) if s.get('notes') else ''
    return ('<article class="svc" id="%s"><div class="svc-h"><h3>%s</h3>'
            '<span class="badge%s">%s</span></div>'
            '<div class="ent">%s · %s</div>'
            '<p class="dsc">%s</p><table>%s%s</table>%s'
            '<a class="go" href="%s" target="_blank" rel="noopener nofollow">فتح الموقع الرسمي</a>%s</article>'
            % (esc(s['id']), esc(s['name']), '' if s['status'] in STATUS_AR else ' warn',
               esc(status_ar(s)),
               esc(s['entity']), esc(sub_name(s['sub'])), esc(s['desc']), trs, steps, note, esc(s['url']),
               ('<a class="go go2" href="authorities.html#%s">بيانات الجهة والتواصل</a>' % esc(a['key'])) if a else ''))

def build_index():
    cards = ''.join(
        '<a class="lcard" href="%s.html"><span class="ic">%s</span><h3>%s</h3><p>%s</p>'
        '<span class="c">%s خدمة</span></a>' % (s['key'], s['icon'], esc(s['ar']), esc(s['desc']), arabic(count_in(s['key'])))
        for s in SUBS)
    unv = ''.join('<li><b>%s</b> — %s (%s)</li>' % (esc(u['name']), esc(u['reason']), esc(u['url'])) for u in D['unverified'])
    removed_block = ''
    if REMOVED:
        removed_block = ('<h2 style="margin-top:26px">خدمات أُزيلت من الدليل</h2>'
                         '<ul class="lead" style="line-height:2">%s</ul>'
                         % ''.join('<li><b>%s</b> — أُزيلت في %s: %s</li>'
                                   % (esc(r['name']), esc(ar_date(r['removed'])), esc(r['reason']))
                                   for r in REMOVED))
    aut_link = ('<div class="note" style="margin:14px 0 0">تحت كل خدمة لاقي خط الجهة الساخن وبواباتها ورابط الشكاوى. '
                'وكل الجهات مجمّعة في صفحة واحدة: <a href="authorities.html">الجهات الرسمية والتواصل</a>.</div>')
    body = ('<section class="life-hero"><div class="wrap">'
            '<span class="kick">القسم ١٥ · Ezz Digital Life &amp; Citizen Services</span>'
            '<h1>%s<span>%s</span></h1>'
            '<p>دليل روابط ومعلومات للخدمات الرسمية: كل خدمة بجهتها المالكة ورابطها الرسمي وتاريخ تحقق فعلي. '
            'لا ننسخ محتوى الجهات، ولا نطلب منك أي بيانات شخصية لتصفح الدليل.</p>'
            '<div class="life-stats">'
            '<div class="life-stat"><b>%s</b><span>مكتبة فرعية</span></div>'
            '<div class="life-stat"><b>%s</b><span>خدمة متحقق منها</span></div>'
            '<div class="life-stat"><b>%s</b><span>دولة (مصر أولًا)</span></div>'
            '<div class="life-stat"><b>%s</b><span>آخر تحقق</span></div>'
            '</div></div></section>'
            '<section class="life-sec"><div class="wrap"><h2>المكتبات الفرعية الاثنتا عشرة</h2>'
            '<p class="lead">كل مكتبة صفحة مستقلة. البداية بالمحتوى المصري الرسمي المتحقق، ثم الدول العربية بالتدريج.</p>'
            '<div class="lgrid">%s</div>%s'
            '<div class="note"><b>ما لم يكتمل بعد:</b> المكتبات التي عدد خدماتها صفر لم يُدرج فيها شيء بعد لأن مصدرها الرسمي لم يُتحقق منه في المتصفح، '
            'ولم تُملأ من الذاكرة. كذلك حقول «المستندات، الخطوات، الرسوم، المدة» تُقرأ من صفحة الجهة نفسها ولم تُستكمل بعد لكل خدمة؛ '
            'والمكتوب عليها «غير متاح» لم يُقرأ من مصدر رسمي حتى الآن.</div>'
            '<h2 style="margin-top:26px">مصادر حاولنا التحقق منها ولم تُدرج</h2>'
            '<ul class="lead" style="line-height:2">%s</ul>'
            '%s'
            '<p class="lead">قاعدة العمل: لا يُدرج رابط لمجرد أنه يفتح؛ لازم الجهة المالكة تتأكد من صفحتها نفسها. '
            'ولا تُنشر أرقام هواتف أو رسوم أو خطوات من غير مصدر رسمي وتاريخ تحقق.</p>'
            '</div></section>' % (esc(D['title_ar']), esc(D['tagline']), arabic(len(SUBS)), arabic(len(SVCS)),
                                  arabic(len(D['countries'])), esc(CHECKED), cards, aut_link, unv, removed_block))
    return page('%s — مكتبة عز' % D['title_ar'],
                'دليل الخدمات اليومية: روابط رسمية متحقق منها للخدمات الحكومية والصحية والمرافق والمعاشات وغيرها.',
                body, path='life/index.html')

def build_sub(s):
    items = [x for x in SVCS if x['sub'] == s['key']]
    if items:
        content = ''.join(svc_block(x) for x in items)
    else:
        content = ('<div class="note"><b>لا يوجد مصدر متحقق بعد لهذه المكتبة.</b> لم يُدرج أي رابط لأن الجهات المرشحة '
                   'لم يُتحقق من صفحاتها الرسمية في المتصفح وقت الإعداد، ولن تُكتب بطاقات من الذاكرة أو بالتخمين. '
                   'المرشحون المفحوصون مذكورون في صفحة القسم مع سبب عدم الإدراج.</div>')
    body = ('<section class="life-hero" style="padding:34px 0 28px"><div class="wrap">'
            '<a href="index.html" style="color:#C8A45C;text-decoration:none">→ رجوع إلى الدليل</a>'
            '<h1 style="font-size:28px;margin-top:10px">%s<span>%s</span></h1>'
            '<p>%s خدمة متحقق منها · آخر تحقق %s · الدولة: مصر</p></div></section>'
            '<section class="life-sec"><div class="wrap">%s</div></section>'
            % (esc(s['ar']), esc(s['en']), arabic(len(items)), esc(sub_date(s['key'])), content))
    return page('%s — دليل الخدمات | مكتبة عز' % s['ar'], s['desc'], body, path='life/%s.html' % s['key'])

def build_search():
    data = [dict(id=s['id'], n=s['name'], e=s['entity'], sub=s['sub'], subar=sub_name(s['sub']),
                 cat=s['cat'], d=s['desc'], u=s['url'], aud=s['audience'], cost=s['cost'], st=s['status'], k=s.get('keywords',''))
            for s in SVCS]
    body = ('<section class="life-hero" style="padding:34px 0 28px"><div class="wrap">'
            '<a href="index.html" style="color:#C8A45C;text-decoration:none">→ رجوع إلى الدليل</a>'
            '<h1 style="font-size:28px;margin-top:10px">البحث في خدمات الدليل<span>Search &amp; filters</span></h1>'
            '<p>ابحث باسم الخدمة أو الجهة أو الكلمة المفتاحية، وصفِّ حسب المكتبة أو نوع الخدمة. كل النتائج روابط رسمية فقط.</p>'
            '<p>%s خدمة متحقق منها · آخر تحقق %s</p>'
            '</div></section><section class="life-sec"><div class="wrap">'
            '<div class="filters">'
            '<input id="q" type="search" placeholder="اكتب اسم الخدمة أو الجهة…" aria-label="بحث">'
            '<select id="fs"><option value="">كل المكتبات</option>%s</select>'
            '<select id="fa"><option value="">كل المستفيدين</option>%s</select>'
            '</div><div class="res" id="res"></div><div id="out"></div></div></section>'
            % (arabic(len(SVCS)), esc(CHECKED),
               ''.join('<option value="%s">%s</option>' % (s['key'], esc(s['ar'])) for s in SUBS),
               ''.join('<option value="%s">%s</option>' % (a, a) for a in sorted({a for s in SVCS for a in s['audience']}))))
    script = ('<script>\nvar S=%s;\n'
              'var q=document.getElementById("q"),fs=document.getElementById("fs"),fa=document.getElementById("fa"),'
              'out=document.getElementById("out"),res=document.getElementById("res");\n'
              'function render(){var t=(q.value||"").trim(),s=fs.value,a=fa.value;'
              'var r=S.filter(function(x){if(s&&x.sub!==s)return false;if(a&&x.aud.indexOf(a)<0)return false;'
              'if(!t)return true;var h=(x.n+" "+x.e+" "+x.d+" "+x.subar+" "+x.cat+" "+x.k+" "+x.aud.join(" ")).toLowerCase();'
              'var tk=t.toLowerCase().split(/\\s+/).filter(Boolean);return tk.every(function(w){return h.indexOf(w)>=0;});});'
              'res.textContent="عدد النتائج: "+r.length;'
              'out.innerHTML=r.length?r.map(function(x){return \'<article class="svc"><div class="svc-h"><h3>\'+x.n+'
              '\'</h3><span class="badge">\'+x.subar+\'</span></div><div class="ent">\'+x.e+\'</div><p class="dsc">\'+x.d+'
              '\'</p><a class="go" href="\'+x.u+\'" target="_blank" rel="noopener nofollow">فتح الموقع الرسمي</a></article>\';}).join(""):'
              '\'<div class="note">لا نتائج مطابقة. جرّب كلمة أعم، أو راجع المكتبات الفرعية من صفحة الدليل.</div>\';}\n'
              'q.addEventListener("input",render);fs.addEventListener("change",render);fa.addEventListener("change",render);render();\n'
              '</script>' % json.dumps(data, ensure_ascii=False))
    return page('البحث في دليل الخدمات — مكتبة عز',
                'بحث وتصفية في خدمات دليل الخدمات اليومية.', body, script=script, path='life/search.html')

def build_guide():
    data = [dict(n=s['name'], e=s['entity'], sub=sub_name(s['sub']), d=s['desc'], u=s['url'], id=s['id'], k=s.get('keywords','')) for s in SVCS]
    body = ('<section class="life-hero" style="padding:34px 0 28px"><div class="wrap">'
            '<a href="index.html" style="color:#C8A45C;text-decoration:none">→ رجوع إلى الدليل</a>'
            '<h1 style="font-size:28px;margin-top:10px">المساعد الإرشادي<span>Service guide</span></h1>'
            '<p>اكتب ما تحتاجه بكلماتك (مثال: «أريد شهادة ميلاد» أو «شكوى فاتورة كهرباء») فيعرض لك الخدمة والجهة الرسمية ورابطها. '
            'المساعد لا يطلب أي بيانات شخصية، ولا يقدّم فتوى قانونية أو طبية، والجهة الرسمية هي المرجع النهائي.</p>'
            '<p>%s خدمة متحقق منها · آخر تحقق %s</p>'
            '</div></section><section class="life-sec"><div class="wrap">'
            '<div class="filters"><input id="q" type="search" placeholder="اكتب ما تحتاجه…" aria-label="سؤالك">'
            '<button class="go" id="go" style="border:0;cursor:pointer">اعرض الخدمة</button></div>'
            '<div id="out"><div class="note">أمثلة: «معاش» · «فاتورة كهرباء» · «شكوى» · «مترو» · «بنك» · «تأمين صحي» · «بريد».</div></div>'
            '</div></section>' % (arabic(len(SVCS)), esc(CHECKED)))
    script = ('<script>\nvar G=%s;\n'
              'var q=document.getElementById("q"),out=document.getElementById("out");\n'
              'function run(){var t=(q.value||"").trim();if(!t){out.innerHTML=\'<div class="note">اكتب كلمة أولًا.</div>\';return;}'
              'var tk=t.toLowerCase().split(/\\s+/).filter(Boolean);var r=G.filter(function(x){var h=(x.n+" "+x.e+" "+x.sub+" "+x.d+" "+x.k).toLowerCase();return tk.every(function(w){return h.indexOf(w)>=0;});});'
              'if(!r.length){out.innerHTML=\'<div class="note">مفيش خدمة متحقق منها في الدليل تطابق «\'+t+\'» لحد دلوقتي. '
              'ده مش معناه إن الخدمة مش موجودة — معناه إننا لسه ما تحققناش من مصدرها الرسمي. راجع المكتبات الفرعية أو ابحث باسم الجهة.</div>\';return;}'
              'out.innerHTML=r.map(function(x){return \'<article class="svc"><div class="svc-h"><h3>\'+x.n+\'</h3>'
              '<span class="badge">\'+x.sub+\'</span></div><div class="ent">\'+x.e+\'</div><p class="dsc">\'+x.d+\'</p>'
              '<div class="note">الخطوات والمستندات والرسوم تُقرأ من صفحة الجهة الرسمية؛ استخدم الرابط أدناه وتأكد من التفاصيل الحالية قبل أي إجراء.</div>'
              '<a class="go" href="\'+x.u+\'" target="_blank" rel="noopener nofollow">فتح موقع الجهة الرسمية</a></article>\';}).join("");}\n'
              'document.getElementById("go").addEventListener("click",run);q.addEventListener("keydown",function(e){if(e.key==="Enter")run();});\n'
              '</script>' % json.dumps(data, ensure_ascii=False))
    return page('المساعد الإرشادي — دليل الخدمات | مكتبة عز',
                'مساعد إرشادي يوصلك للخدمة الرسمية المناسبة داخل دليل الخدمات.', body, script=script, path='life/guide.html')

def build_authorities():
    parts = []
    for a in AUTS.values():
        rows = [('الموقع الرسمي', a['site']), ('الخط الساخن', a['hotline'] or 'الجهة لا تنشر'),
                ('خطوط خدمة أخرى', a['service_lines'] or 'الجهة لا تنشر'),
                ('البريد الإلكتروني', a['email'] or 'الجهة لا تنشر'),
                ('الشكاوى والمقترحات', a['complaints'] or 'الجهة لا تنشر'),
                ('العنوان', a['address'] or 'الجهة لا تنشر')]
        trs = ''.join('<tr><th>%s</th><td>%s</td></tr>' % (esc(k), esc(v)) for k, v in rows)
        portals = a['portals'] or ''
        plist = ''.join('<li>%s</li>' % esc(x.strip()) for x in portals.split('؛') if x.strip())
        parts.append('<article class="aut" id="%s"><h3>%s</h3>'
                     '<div class="ent">آخر تحقق: %s</div><table>%s</table>'
                     '%s'
                     '<div class="note">الشكاوى الحكومية الموحدة: %s</div></article>'
                     % (esc(a['key']), esc(a['name']), ar_date(a['verified']), trs,
                        ('<p class="dsc" style="margin-top:12px"><b>بوابات الخدمات:</b></p><ul>%s</ul>' % plist) if plist else '',
                        esc(a['unified'])))
    body = ('<section class="life-hero"><div class="wrap"><div class="crumb"><a href="index.html">دليل الخدمات</a> / الجهات</div>'
            '<h1>الجهات الرسمية والتواصل</h1>'
            '<p>لكل جهة في الدليل: موقعها، وخطها الساخن، وبوابات خدماتها، ورابط الشكاوى والمقترحات. '
            'اللي الجهة مش ناشرة له رقم أو بريد مكتوب عليه «الجهة لا تنشر» — مفيش أرقام مخترعة.</p>'
            '<p>آخر تحقق %s · %s جهة رسمية</p></div></section>'
            '<section class="block"><div class="wrap">%s</div></section>'
            '<section class="block"><div class="wrap"><div class="note">'
            'الشكاوى الحكومية الموحدة: <b>١٦٥٢٨</b> — وبوابة shakwa.gov.eg لم تفتح وقت الفحص بتاريخ ٢٢ ديسمبر ٢٠٢٦، فمكتوبة هنا كرقم فقط لحد ما ترجع تفتح.'
            '</div></div></section>' % (AUT_CHECKED, arabic(len(AUTS)), ''.join(parts)))
    return page('الجهات الرسمية والتواصل — دليل الخدمات | مكتبة عز',
                'بيانات التواصل الرسمية لجهات دليل الخدمات: المواقع والخطوط الساخنة وبوابات الخدمات والشكاوى.',
                body, path='life/authorities.html')

os.makedirs(OUT, exist_ok=True)
from chain_post import post as _post, preserve_og as _keep_og


def _w(name, html_text):
    path = os.path.join(OUT, name)
    old = io.open(path, encoding='utf-8').read() if os.path.exists(path) else None
    out = _post(html_text, '%s/%s' % (OUT, name))
    io.open(path, 'w', encoding='utf-8').write(_keep_og(out, old))


_w('index.html', build_index())
for s in SUBS:
    _w('%s.html' % s['key'], build_sub(s))
_w('search.html', build_search())
_w('guide.html', build_guide())
_w('authorities.html', build_authorities())
print('wrote %d files in %s/ (%d services, %d subsections)' % (len(SUBS) + 4, OUT, len(SVCS), len(SUBS)))
