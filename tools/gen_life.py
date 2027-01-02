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
       ('../islamic/index.html','المكتبة الإسلامية',''),
       ('../catalog/index.html','الفهرس الشامل',''),('../studies/index.html','المكتبة التعليمية',''),
       ('../opps/index.html','بوابة الفرص',''),('../laws/index.html','القوانين',''),
       ('../catalog/about.html','عن المكتبة','')]

def header():
    links = ''.join('<a href="%s">%s</a>' % (h, t) for h, t, _ in NAV)
    return ('<header class="hdr"><div class="wrap hdr-in">'
            '<a class="brand" href="../index.html">'
            '<img src="../logo.svg" alt="" width="40" height="40">'
            '<span class="brand-t"><strong>مكتبة عز <span>الشاملة</span></strong>'
            '<small>دليل الخدمات اليومية</small></span></a>'
            '<nav class="nav" aria-label="التنقل">%s</nav></div></header>' % links)

FOOTER = ('<footer class="ftr"><div class="wrap ftr-in">'
          '<div>دليل الخدمات اليومية · مكتبة عز للذكاء الاصطناعي</div>'
          '<div class="fl"><a href="index.html">الدليل</a><a href="search.html">البحث</a>'
          '<span class="f-follow"><a class="tg-follow" href="https://t.me/Ezz_library" target="_blank" rel="noopener noreferrer">تابع القناة</a><a class="fb-follow" href="https://www.facebook.com/groups/2669027500204753/" target="_blank" rel="noopener noreferrer">جروب المكتبة على فيسبوك</a><a class="wa-follow" href="https://whatsapp.com/channel/0029Vb93muy0rGiRNYxEbl0K" target="_blank" rel="noopener noreferrer" aria-label="قناة مكتبة عز على واتساب"><svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true" focusable="false"><path fill="currentColor" d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.872.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413"/></svg>قناة واتساب</a></span>'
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
    return ('<!doctype html>\n<html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="google" content="notranslate">\n'
            '%s'
            '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
            '<title>%s</title>\n<meta name="description" content="%s">\n'
            '<meta property="og:title" content="%s">\n<meta property="og:description" content="%s">\n%s'
            '<link rel="icon" href="../favicon-32.png" sizes="32x32">\n'
            '<link rel="apple-touch-icon" href="../apple-touch-icon.png">\n'
            '<link rel="stylesheet" href="../fonts.css">\n'
            '<link rel="stylesheet" href="../style.css">\n'
            '<link rel="stylesheet" href="life.css">\n</head><body class=\"lib-life\">\n'
            '<a class="skip" href="#main" data-i18n="skip">تخطي إلى المحتوى</a>\n<main id="main">\n%s\n%s\n</main>\n%s\n'
            # stats.js لازم: sync_numbers.py بيعتبر أي صفحة من غيرها «drift» والبوابة بتحمر
            # (اتكشف ٢٩ ديسمبر ٢٠٢٦ — life/index.html كان بيوقف النشر).
            '<script src="../a11y.js" defer></script>\n'
            '<script src="../count.js" defer></script>\n'
            '<script src="../stats.js" defer></script>\n</body></html>\n'
            % (CSP_META, esc(title), esc(desc), esc(title), esc(desc), canon, header(), body, FOOTER + script))

CSS = """@import url("../tokens.css");

.life-hero{background:linear-gradient(135deg,var(--c-navy-800),var(--c-navy-600));color:var(--text-on-dark);padding:var(--sp-7) 0 var(--sp-7)}
.life-hero .kick{color:var(--c-gold-400);font-weight:700;font-size:var(--fs-14);letter-spacing:.4px}
.life-hero h1{font-size:var(--fs-32);margin:var(--sp-3) 0 var(--sp-2);line-height:1.3}
.life-hero h1 span{display:block;font-size:var(--fs-16);color:var(--c-gold-400);font-weight:600;margin-top:var(--sp-2)}
.life-hero p{color:var(--c-ink-200);max-width:760px;line-height:1.9;margin-top:var(--sp-3)}
.life-stats{display:grid;grid-template-columns:repeat(4,1fr);gap:var(--sp-3);margin-top:var(--sp-5)}
.life-stat{background:rgba(255,255,255,.07);border:var(--bw-1) solid rgba(200,164,92,.35);border-radius:var(--r-xl);padding:var(--sp-4);text-align:center}
.life-stat b{display:block;font-size:var(--fs-24);color:var(--c-gold-400)}
.life-stat span{font-size:var(--fs-12);color:var(--c-ink-200)}
.life-sec{padding:var(--sp-6) 0}
.life-sec h2{font-size:var(--fs-24);margin-bottom:var(--sp-2)}
.life-sec .lead{color:var(--c-ink-500);line-height:1.9;max-width:820px;margin-bottom:var(--sp-4)}
.lgrid{display:grid;grid-template-columns:repeat(4,1fr);gap:var(--sp-4)}
.lcard{display:block;background:var(--bg-surface);border:var(--bw-1) solid var(--c-ink-150);border-radius:var(--r-2xl);padding:var(--sp-4);text-decoration:none;color:inherit;transition:.15s}
.lcard:hover{border-color:var(--c-gold-400);transform:translateY(-2px)}
.lcard .ic{font-size:var(--fs-24)}
.lcard h3{font-size:var(--fs-16);margin:var(--sp-2) 0 var(--sp-2);color:var(--text-strong)}
.lcard p{color:var(--c-ink-500);line-height:1.8;margin:0}
.lcard .c{display:inline-block;margin-top:var(--sp-3);font-size:var(--fs-12);color:var(--warning);background:var(--c-amber-100);border-radius:var(--r-pill);padding:var(--sp-1) var(--sp-3)}
.svc{background:var(--bg-surface);border:var(--bw-1) solid var(--c-ink-150);border-radius:var(--r-2xl);padding:var(--sp-4);margin-bottom:var(--sp-4)}
.svc-h{display:flex;justify-content:space-between;gap:var(--sp-3);flex-wrap:wrap;align-items:baseline}
.svc-h h3{font-size:var(--fs-18);color:var(--text-strong);margin:0}
.svc .ent{color:var(--c-ink-500);font-size:var(--fs-14);margin-top:var(--sp-1)}
.svc .dsc{color:var(--c-ink-700);line-height:1.9;margin:var(--sp-3) 0 0}
.svc table{width:100%;border-collapse:collapse;margin-top:var(--sp-3);font-size:var(--fs-14)}
.svc th,.svc td{border-top:var(--bw-1) dashed var(--c-ink-150);padding:var(--sp-2) var(--sp-1);text-align:right;vertical-align:top;line-height:1.7}
.svc th{width:150px;color:var(--text-gold);font-weight:600}
.svc td{color:var(--c-ink-700)}
.svc .go{display:inline-block;margin-top:var(--sp-3);background:var(--c-navy-800);color:var(--text-on-dark);border-radius:var(--r-md);padding:var(--sp-2) var(--sp-4);text-decoration:none;font-size:var(--fs-14)}
.svc .go:hover{background:var(--c-gold-400);color:var(--text-strong)}
.svc .go2{background:var(--bg-surface);color:var(--text-strong);border:var(--bw-1) solid var(--c-gold-400);margin-right:8px}
.svc .go2:hover{background:var(--c-gold-400);color:var(--text-strong)}
.aut{border:var(--bw-1) solid var(--c-ink-150);border-radius:var(--r-2xl);padding:var(--sp-4);margin-bottom:var(--sp-4);background:var(--bg-surface)}
.aut h3{margin:0 0 var(--sp-1);font-size:var(--fs-18);color:var(--text-strong)}
.aut table{width:100%;border-collapse:collapse;margin-top:var(--sp-3);font-size:var(--fs-14)}
.aut th,.aut td{border-top:var(--bw-1) dashed var(--c-ink-150);padding:var(--sp-2) var(--sp-1);text-align:right;vertical-align:top;line-height:1.7}
.aut th{width:150px;color:var(--text-gold);font-weight:600}
.aut a{color:var(--text-strong)}
.badge{font-size:var(--fs-12);border-radius:var(--r-pill);padding:var(--sp-1) var(--sp-3);background:var(--c-green-100);color:var(--c-green-700);border:var(--bw-1) solid var(--c-green-200)}
.badge.warn{background:var(--c-amber-100);color:var(--warning);border-color:var(--c-amber-200)}
.note{background:var(--c-gold-050);border:var(--bw-1) solid var(--c-amber-200);border-radius:var(--r-xl);padding:var(--sp-4) var(--sp-4);color:var(--c-gold-700);line-height:1.9;margin-top:var(--sp-4);font-size:var(--fs-14)}
.filters{display:flex;gap:var(--sp-3);flex-wrap:wrap;margin:var(--sp-4) 0 var(--sp-4)}
.filters input,.filters select{font-family:inherit;font-size:var(--fs-14);padding:var(--sp-3) var(--sp-3);border:var(--bw-1) solid var(--c-ink-200);border-radius:var(--r-md);background:var(--bg-surface);color:var(--text-strong)}
.filters input{flex:1;min-width:220px}
.res{font-size:var(--fs-14);color:var(--c-ink-500);margin-bottom:var(--sp-3)}
@media(max-width:1000px){.lgrid{grid-template-columns:repeat(2,1fr)}.life-stats{grid-template-columns:repeat(2,1fr)}}
@media(max-width:620px){.lgrid{grid-template-columns:1fr}.life-hero h1{font-size:var(--fs-24)}.svc th{width:110px}}
"""
io.open(os.path.join(OUT, 'life.css'), 'w', encoding='utf-8').write(CSS)

AUTS = {a['id']: a for a in json.load(io.open('data/life_authorities.json', encoding='utf-8'))['authorities']}

# (٢ يناير ٢٠٢٧، محمد) بلوك «المجموعات المعرفية» — لازم يبقى في المولّد
# وإلا أي تشغيل لـchain.py بيمسحه من صفحة الجهات.
KGRID_BLOCK = '<div class="sec-head sec-head--home"><div><h2>المجموعات المعرفية</h2>\n<p class="muted">كل مجموعة بصفحتها، ومن صفحة المجموعة توصل لكل سجلاتها.</p></div>\n<a class="more" href="/catalog/index.html">كل المجموعات ←</a></div>\n<ul class="kgrid"><li><a href="/catalog/s/ai"><span class="knum">١</span><span>الذكاء الاصطناعي وأدواته وتطبيقاته</span></a></li><li><a href="/catalog/s/dev"><span class="knum">٢</span><span>البرمجة وتطوير المواقع والتطبيقات والبيانات</span></a></li><li><a href="/catalog/s/security"><span class="knum">٣</span><span>الأمن السيبراني والشبكات والحوسبة السحابية</span></a></li><li><a href="/catalog/s/edu"><span class="knum">٤</span><span>التعليم قبل الجامعي</span></a></li><li><a href="/catalog/s/university"><span class="knum">٥</span><span>التعليم الجامعي والجامعات والبرامج الأكاديمية</span></a></li><li><a href="/catalog/s/grad"><span class="knum">٦</span><span>الدراسات العليا والماجستير والدكتوراه وMBA وDBA</span></a></li><li><a href="/catalog/s/courses"><span class="knum">٧</span><span>الدورات التدريبية والشهادات المهنية</span></a></li><li><a href="/catalog/s/scholarships"><span class="knum">٨</span><span>المنح الدراسية والبحثية والتمويل</span></a></li><li><a href="/catalog/s/jobs"><span class="knum">٩</span><span>الوظائف والتوظيف والعمل عن بعد والعمل الحر</span></a></li><li><a href="/catalog/s/sme"><span class="knum">١٠</span><span>المشروعات الصغيرة والمتوسطة وريادة الأعمال</span></a></li><li><a href="/catalog/s/law"><span class="knum">١١</span><span>القانون والتشريعات واللوائح والفتاوى والأحكام</span></a></li><li><a href="/catalog/s/gov"><span class="knum">١٢</span><span>الخدمات الحكومية المصرية وطريقة الحصول عليها</span></a></li><li><a href="/catalog/s/management"><span class="knum">١٣</span><span>الإدارة والقيادة والموارد البشرية وإدارة المشروعات</span></a></li><li><a href="/catalog/s/finance"><span class="knum">١٤</span><span>الاقتصاد والاستثمار والادخار والتمويل الشخصي</span></a></li><li><a href="/catalog/s/marketing"><span class="knum">١٥</span><span>التسويق الإلكتروني والتجارة الإلكترونية والمبيعات</span></a></li><li><a href="/catalog/s/languages"><span class="knum">١٦</span><span>اللغات والترجمة</span></a></li><li><a href="/catalog/s/books"><span class="knum">١٧</span><span>الكتب والمكتبات الرقمية والأبحاث العلمية</span></a></li><li><a href="/catalog/s/health"><span class="knum">١٨</span><span>الصحة والطب والتغذية واللياقة والتوعية</span></a></li><li><a href="/catalog/s/media"><span class="knum">١٩</span><span>التصميم والجرافيك وصناعة المحتوى والإنتاج الإعلامي</span></a></li><li><a href="/catalog/s/productivity"><span class="knum">٢٠</span><span>إدارة الوقت والإنتاجية والتطبيقات المكتبية</span></a></li><li><a href="/catalog/s/statistics"><span class="knum">٢١</span><span>الإحصاء وتحليل البيانات والبحث العلمي</span></a></li><li><a href="/catalog/s/environment"><span class="knum">٢٢</span><span>البيئة والطاقة والزراعة والاستدامة</span></a></li><li><a href="/catalog/s/travel"><span class="knum">٢٣</span><span>السفر والهجرة والدراسة بالخارج والاعتراف بالمؤهلات</span></a></li><li><a href="/catalog/s/culture"><span class="knum">٢٤</span><span>الثقافة والفنون والإبداع والمهارات الحياتية</span></a></li><li><a href="/catalog/s/disability"><span class="knum">٢٥</span><span>ذوو الإعاقة وإتاحة الوصول الرقمي</span></a></li><li><a href="/catalog/s/earn"><span class="knum">٢٦</span><span>طرق الربح من الإنترنت</span></a></li><li><a href="/catalog/s/opendata"><span class="knum">٢٧</span><span>البيانات المفتوحة</span></a></li><li><a href="/catalog/s/museums"><span class="knum">٢٨</span><span>المتاحف الرقمية</span></a></li><li><a href="/catalog/s/financial-literacy"><span class="knum">٢٩</span><span>الثقافة المالية</span></a></li><li><a href="/catalog/s/civil-society"><span class="knum">٣٠</span><span>المجتمع المدني</span></a></li><li><a href="/catalog/s/children"><span class="knum">٣١</span><span>الطفل والأسرة</span></a></li><li><a href="/catalog/s/elderly"><span class="knum">٣٢</span><span>كبار السن</span></a></li><li><a href="/catalog/s/history"><span class="knum">٣٣</span><span>التاريخ</span></a></li><li><a href="/catalog/s/games"><span class="knum">٣٤</span><span>الألعاب</span></a></li><li><a href="/catalog/s/open-source"><span class="knum">٣٥</span><span>مفتوحة المصدر</span></a></li><li><a href="/catalog/s/maps"><span class="knum">٣٦</span><span>الخرائط</span></a></li><li><a href="/catalog/s/agriculture"><span class="knum">٣٧</span><span>الزراعة</span></a></li></ul>'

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

PLACEHOLDER = 'غير متاح على مصدر متحقق'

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
            ('الرسوم المعلنة', s['fees']), ('المدة الزمنية', s['duration'])]
    # A contact row that only says "not available yet" reads as a hole, and the
    # honest thing is to show no unverified number at all: one line points to the
    # entity's own page instead of three cells saying we could not find it.
    if PLACEHOLDER in (s.get('phone') or '') or PLACEHOLDER in (s.get('social') or ''):
        link = s.get('entity_url') or s.get('url')
        rows.append(('التواصل', '<a href="%s" target="_blank" rel="noopener nofollow">من موقع الجهة الرسمية</a>'
                     % esc(link)))
    else:
        rows += [('وسيلة تواصل رسمية', s['phone']), ('صفحة رسمية', s['social'])]
    rows += [('نوع الخدمة', s['cost']), ('آخر فحص للرابط', ar_date(s['verified'])),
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
    trs = ''.join('<tr><th>%s</th><td>%s</td></tr>'
                  % (esc(k), v if str(v).startswith('<a ') else esc(v)) for k, v in rows)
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
            '<div class="life-stat"><b>%s</b><span>آخر فحص للرابط</span></div>'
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
            '<p>%s خدمة متحقق منها · آخر فحص للرابط %s · الدولة: مصر</p></div></section>'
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
            '<p>%s خدمة متحقق منها · آخر فحص للرابط %s</p>'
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
            '<p>%s خدمة متحقق منها · آخر فحص للرابط %s</p>'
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
                     '<div class="ent">آخر فحص للرابط: %s</div><table>%s</table>'
                     '%s'
                     '<div class="note">الشكاوى الحكومية الموحدة: %s</div></article>'
                     % (esc(a['key']), esc(a['name']), ar_date(a['verified']), trs,
                        ('<p class="dsc" style="margin-top:12px"><b>بوابات الخدمات:</b></p><ul>%s</ul>' % plist) if plist else '',
                        esc(a['unified'])))
    body = ('<section class="life-hero"><div class="wrap"><div class="crumb"><a href="index.html">دليل الخدمات</a> / الجهات</div>'
            '<h1>الجهات الرسمية والتواصل</h1>'
            '<p>لكل جهة في الدليل: موقعها، وخطها الساخن، وبوابات خدماتها، ورابط الشكاوى والمقترحات. '
            'اللي الجهة مش ناشرة له رقم أو بريد مكتوب عليه «الجهة لا تنشر» — مفيش أرقام مخترعة.</p>'
            '<p>آخر فحص للرابط %s · %s جهة رسمية</p></div></section>'
            '<section class="block"><div class="wrap">%s</div></section>'
            '<section class="block"><div class="wrap"><div class="note">'
            'الشكاوى الحكومية الموحدة: <b>١٦٥٢٨</b> — وبوابة shakwa.gov.eg لم تفتح وقت الفحص بتاريخ ٢٢ ديسمبر ٢٠٢٦، فمكتوبة هنا كرقم فقط لحد ما ترجع تفتح.'
            '</div></div></section>'
            '<section class="block"><div class="wrap">%s</div></section>'
            % (AUT_CHECKED, arabic(len(AUTS)), ''.join(parts), KGRID_BLOCK))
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
