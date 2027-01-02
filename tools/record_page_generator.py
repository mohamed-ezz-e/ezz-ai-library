# -*- coding: utf-8 -*-
import json, os, re, html
from urllib.parse import quote

# المسارات: افتراضيًا من المستودع نفسه، وتقدر تتغيّر من argv أو متغيّرات البيئة.
#   python3 tools/record_page_generator.py [--canon data/canonical.json] [--pri <قائمة الأولويات>] [--out r] [--limit N]
import sys
CANON=os.environ.get('RP_CANON','data/canonical.json')
PRI=os.environ.get('RP_PRI','data/record_pages_priority.json')
OUT=os.environ.get('RP_OUT','r')
_argv=sys.argv[1:]

_RIGHTS_CACHE = {}
ROOTDIR = ['.']


def rights_verified_counts():
    """(عدد السجلات اللي نص حقوقها متأكد, إجمالي سجلات حقوقها محفوظة).

    الرقم بيتقاس من `data/canonical.json` مرة واحدة — مفيش رقم مكتوب بالإيد،
    ومفيش سجل بيدّعي رقمه لنفسه.
    """
    if _RIGHTS_CACHE:
        return _RIGHTS_CACHE['v'], _RIGHTS_CACHE['a']
    import json as _json
    try:
        d = _json.load(open(os.path.join(ROOTDIR[0], 'data/canonical.json'), encoding='utf-8'))
    except Exception:
        _RIGHTS_CACHE.update(v=0, a=0)
        return 0, 0
    verified = set()
    total = 0
    for e in d.get('entries', []):
        c = (e.get('views') or {}).get('catalog') or {}
        if c.get('license_state') != 'rights_reserved':
            continue
        total += 1
        for x in (c.get('license_verified_on') or []):
            verified.add(x)
    _RIGHTS_CACHE.update(v=len(verified), a=total)
    return len(verified), total

def _arg(flag, default):
    return _argv[_argv.index(flag)+1] if flag in _argv and _argv.index(flag)+1<len(_argv) else default
CANON=_arg('--canon',CANON); PRI=_arg('--pri',PRI); OUT=_arg('--out',OUT)
LIMIT=int(_arg('--limit','0') or 0)
# جدول واحد: كود التكلفة -> اللابل العربي. أي كود مش هنا = فشل، مش لابل افتراضي.
COST_STATE_AR = {'A': 'مجاني بالكامل', 'B': 'مجاني بدون تسجيل', 'C': 'مجاني مع تسجيل',
                'D': 'مجاني بحدود', 'E': 'مفتوح المصدر', 'F': 'مفتوح الوصول',
                'G': 'تجربة مجانية مؤقتة', 'H': 'مدفوع',
                'U': 'السعر غير مؤكد — راجع الموقع'}
COST_AR = {
    'free': 'مجاني',
    'free_partial': 'مجاني جزئيًا',
    'paid': 'مدفوع',
    'conditional': 'مجاني بشروط',
    'unknown': '',          # «مش عارف» مش لابل — الشريحة تختفي
}
d=json.load(open(CANON))
E={e['eid']:e['views']['catalog'] for e in d['entries'] if e.get('views',{}).get('catalog')}
pri=json.load(open(PRI))['records']
if LIMIT: pri=pri[:LIMIT]
AR='٠١٢٣٤٥٦٧٨٩'
def ar(s): return ''.join(AR[int(c)] if c.isdigit() else c for c in str(s))
MONTHS={'01':'يناير','02':'فبراير','03':'مارس','04':'أبريل','05':'مايو','06':'يونيو','07':'يوليو','08':'أغسطس','09':'سبتمبر','10':'أكتوبر','11':'نوفمبر','12':'ديسمبر'}
def ardate(iso):
    if not iso or len(iso)<10: return ''
    y,m,dd=iso[:4],iso[5:7],iso[8:10]
    return f"{ar(int(dd))} {MONTHS.get(m,m)} {ar(y)}"
TYPE_MAP={'أداة':'SoftwareApplication','منصة':'SoftwareApplication','دورة':'Course','نص قانوني':'Legislation',
          'كتاب مدرسي رسمي':'Book','عمل أدبي':'Book','مرجع':'CreativeWork','مكتبة':'CreativeWork'}
STATUS={'works':('الرابط يعمل',''),'review':('يحتاج مراجعة','warn'),'down':('الرابط متوقف','bad'),
        'recheck':('إعادة فحص','warn'),'manual':('متحقق يدويًا','')}
# (١ يناير ٢٠٢٧) الأقسام الجديدة (٢٨-٣٤) كانت من غير صفحة /r/ لأن الخريطة دي
# مكتوبة بالإيد: ٦٨ سجل دخلوا الفهرس وبوابتهم فشلت. الخريطة بقت من بيانات
# الأقسام نفسها مش من قايمة ثابتة.
SEC_SLUG={'AI':'ai','EDU':'edu','LAW':'law','MEDIA':'media','DEV':'dev','BOOK':'books','LANG':'languages','ISLAMIC':'islamic','LIT':'lit','LIFE':'life',
          'MUS':'museums',
          'FLT':'financial-literacy',
          'CIV':'civil-society',
          'CHD':'children',
          'ELD':'elderly',
          'HIST':'history',
          'GAME':'games'}
def esc(s): return html.escape(str(s or ''), quote=True)
BOOK_TYPES={'كتاب','كتاب إلكتروني','كتاب مدرسي رسمي'}
PLACEHOLDERS={'غير محدد','عالمي / غير محدد','unknown','—','-','غير معروف'}
def word_cut(text, limit):
    """يقصّ عند آخر مسافة قبل الحد، وبعدها يشيل أي ترقيم/مسافة زايدة.

    أي وصف ظاهر (meta description / og:description) لازم ينتهي بكلمة كاملة.
    """
    text = ' '.join(text.split())
    if len(text) <= limit:
        return text
    cut = text[:limit]
    sp = cut.rfind(' ')
    if sp > 0:
        cut = cut[:sp]
    return cut.rstrip(' ،,.;:·—-…')


def meaningful(x):
    t=(x or '').strip()
    if not t: return ''
    if t in PLACEHOLDERS or 'غير محدد' in t or 'غير معروف' in t: return ''
    return t

CSS = """:root{--wa:#25D366;--tg:#229ED9;--gold2x:#C9A227;--card-on-dark:#fff;--hairline:rgba(255,255,255,.14);--hairline2:rgba(255,255,255,.2);--ink-soft:#475569}
.rate{margin:14px 0;padding:10px 14px;border-inline-start:4px solid var(--gold2x);background:rgba(201,162,39,.08);border-radius:8px;font-size:15px}
.rate b{color:var(--gold2x)}
.rate-note{display:block;margin-top:4px;font-size:13px;color:rgba(159,176,199,1)}
.rate-none{border-inline-start-color:var(--ink-soft);background:rgba(71,85,105,.12)}
.favwrap{margin:14px 0 4px}
.favbtn{display:inline-flex;align-items:center;gap:8px;padding:9px 16px;min-height:44px;border:1px solid rgba(200,164,92,1);background:transparent;color:rgba(232,237,245,1);border-radius:10px;font:inherit;font-size:15px;cursor:pointer}
.favbtn[aria-pressed="true"]{background:rgba(200,164,92,1);color:rgba(10,26,51,1);font-weight:700}
.favstar{font-size:18px;line-height:1}
.favhint{display:block;margin-top:6px;font-size:12px;color:rgba(159,176,199,1)}
.share{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:18px 0 0;padding-top:14px;border-top:1px solid var(--hairline)}
.share-h{font-size:14px;font-weight:600;opacity:.85;margin-inline-end:4px}
.share-btn{display:inline-flex;align-items:center;justify-content:center;width:44px;height:44px;border-radius:12px;background:var(--card-on-dark);border:1px solid var(--hairline2);text-decoration:none;flex:0 0 auto}
.share-btn svg{width:20px;height:20px;display:block}
.share-btn.wa{color:var(--wa)}.share-btn.tg{color:var(--tg)}.share-btn.em{color:var(--ink-soft)}
.share-btn:focus-visible{outline:3px solid var(--gold2x);outline-offset:2px}
@media(max-width:520px){.share{gap:8px}.share-btn{width:44px;height:44px}.share-btn svg{width:18px;height:18px}.share-h{font-size:13px;width:100%;margin-bottom:2px}}
.skip{position:absolute;inset-inline-start:-9999px;top:0;background:#0A1A33;color:#fff;padding:.6rem 1rem;border-radius:0 0 8px 0;z-index:99;text-decoration:none}
.skip:focus{inset-inline-start:0}
*{box-sizing:border-box}body{margin:0;background:#0A1A33;color:#E8EDF5;font-family:"Noto Kufi Arabic","Noto Sans Arabic",system-ui,sans-serif;line-height:1.9}
a{color:inherit}.wrap{max-width:820px;margin:0 auto;padding:24px 20px 56px}
header.top{border-bottom:1px solid rgba(200,164,92,.25);padding:16px 0;margin-bottom:28px}
.brand{display:flex;align-items:center;gap:10px;font-weight:700;color:#C8A45C}
.brand span.sub{color:#9FB0C7;font-weight:400;font-size:14px}
nav.crumb{font-size:14px;color:#9FB0C7;margin-bottom:18px}nav.crumb a{color:#9FB0C7;text-decoration:none}nav.crumb a:hover{color:#C8A45C}
h1{font-size:30px;line-height:1.5;margin:6px 0 10px}.en{color:#9FB0C7;font-size:15px;margin-bottom:18px}
.rights-banner{background:rgba(201,162,39,.14);border:1px solid var(--gold2x);border-radius:12px;padding:12px 14px;margin:14px 0;display:flex;flex-direction:column;gap:6px;font-weight:700}.rights-banner span{font-weight:500;font-size:14px;opacity:.85}@media (prefers-color-scheme:dark){.rights-banner{background:rgba(201,162,39,.18)}}.text-status{margin:14px 0;padding:12px 14px;border-radius:12px;border:1px solid var(--hairline2);background:rgba(201,162,39,.06)}
.text-status h2{font-size:15px;margin:0 0 8px}
.text-status .ts-line{margin:0 0 6px;font-size:13px;opacity:.85}
.text-status blockquote{margin:0;font-size:14px;line-height:1.8}
.warn-block{margin:14px 0;padding:12px 14px;border-radius:12px;background:rgba(201,162,39,.10);border:1px solid var(--hairline2)}
.warn-block h2{font-size:15px;margin:0 0 8px}
.warn-block ul{margin:0;padding-inline-start:18px;font-size:14px;line-height:1.8}
.badges{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 22px}
.badge{background:#0E2444;border:1px solid rgba(200,164,92,.35);border-radius:999px;padding:6px 14px;font-size:14px}
.badge.free{border-color:#C8A45C;color:#C8A45C}.badge.warn{border-color:#E0B33A;color:#E0B33A}.badge.bad{border-color:#D9534F;color:#D9534F}
.desc{background:#0E2444;border-radius:14px;padding:20px;margin-bottom:22px;font-size:18px}
section.from-src{margin:26px 0 26px;padding:14px 16px;border-inline-start:4px solid var(--gold2x);background:rgba(201,162,39,.07);border-radius:10px}\nsection.from-src h2{font-size:15px;margin:0 0 8px;color:var(--gold2x)}\nsection.from-src blockquote{margin:0 0 8px;font-size:15px;line-height:1.75}\nsection.from-src .src-line{margin:0;font-size:13px;opacity:.8}\nsection.from-src .src-line a{color:var(--gold2x)}\ndl.facts{display:grid;grid-template-columns:auto 1fr;gap:10px 18px;margin:0 0 26px;font-size:15px}
dl.facts dt{color:#9FB0C7}dl.facts dd{margin:0}
dl.facts dt,dl.facts dd{line-height:1.6}
.cta{display:inline-block;background:#C8A45C;color:#0A1A33;font-weight:700;text-decoration:none;padding:14px 26px;border-radius:12px;margin-bottom:8px}
.hint{font-size:13px;color:#9FB0C7;margin-bottom:34px}
h2{font-size:20px;color:#C8A45C;margin:34px 0 14px}
.related{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px;padding:0;list-style:none}
.related li{background:#0E2444;border-radius:12px;padding:14px}.related a{text-decoration:none}
.related .rid{display:block;color:#9FB0C7;font-size:12px;margin-top:6px}
h2 span{display:block;font-size:13px;font-weight:400;color:#9FB0C7;margin-top:2px}
footer{border-top:1px solid rgba(200,164,92,.25);margin-top:40px;padding-top:16px;color:#9FB0C7;font-size:13px}"""

NAV = r"""<section class="block" id="community" data-ezz-follow>
    <div class="wrap">
      <div class="sec-head sec-head--home">
        <h2>مجتمع مكتبة عز <span>Ezz Library community</span></h2>
        <p class="muted">كل قنوات المكتبة الرسمية في مكان واحد — تابع اللي يناسبك، والروابط كلها بتتفتح في تاب جديد.</p>
      </div>
      <div class="comm-grid">
      <a class="comm-card" href="https://t.me/Ezz_library" target="_blank" rel="noopener noreferrer">
        <span class="comm-ico" aria-hidden="true"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false"><path fill="currentColor" d="M11.944 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0a12 12 0 0 0-.056 0zm4.962 7.224c.1-.002.321.023.465.14a.506.506 0 0 1 .171.325c.016.093.036.306.02.472-.18 1.898-.962 6.502-1.36 8.627-.168.9-.499 1.201-.82 1.23-.696.065-1.225-.46-1.9-.902-1.056-.693-1.653-1.124-2.678-1.8-1.185-.78-.417-1.21.258-1.91.177-.184 3.247-2.977 3.307-3.23.007-.032.014-.15-.056-.212s-.174-.041-.249-.024c-.106.024-1.793 1.14-5.061 3.345-.48.33-.913.49-1.302.48-.428-.008-1.252-.241-1.865-.44-.752-.245-1.349-.374-1.297-.789.027-.216.325-.437.893-.663 3.498-1.524 5.83-2.529 6.998-3.014 3.332-1.386 4.025-1.627 4.476-1.635z"/></svg></span>
        <b>تليجرام</b>
        <span class="comm-handle">@Ezz_library</span>
        <span class="comm-desc">القناة الرسمية — كل جديد ومقال بينزل هنا الأول</span>
      </a>
      <a class="comm-card" href="https://www.facebook.com/profile.php?id=61598403539150" target="_blank" rel="noopener noreferrer">
        <span class="comm-ico" aria-hidden="true"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false"><path fill="currentColor" d="M9.101 23.691v-7.98H6.627v-3.667h2.474v-1.58c0-4.085 1.848-5.978 5.858-5.978.401 0 .955.042 1.468.103a8.68 8.68 0 0 1 1.141.195v3.325a8.623 8.623 0 0 0-.653-.036 26.805 26.805 0 0 0-.733-.009c-.707 0-1.259.096-1.675.309a1.686 1.686 0 0 0-.679.622c-.258.42-.374.995-.374 1.752v1.297h3.919l-.386 2.103-.287 1.564h-3.246v8.245C19.396 23.238 24 18.179 24 12.044c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.628 3.874 10.35 9.101 11.647Z"/></svg></span>
        <b>صفحة فيسبوك</b>
        <span class="comm-handle">Ezz Library</span>
        <span class="comm-desc">أخبار المكتبة والإضافات اليومية</span>
      </a>
      <a class="comm-card" href="https://www.facebook.com/groups/2669027500204753/" target="_blank" rel="noopener noreferrer">
        <span class="comm-ico" aria-hidden="true"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false"><path fill="currentColor" d="M9.101 23.691v-7.98H6.627v-3.667h2.474v-1.58c0-4.085 1.848-5.978 5.858-5.978.401 0 .955.042 1.468.103a8.68 8.68 0 0 1 1.141.195v3.325a8.623 8.623 0 0 0-.653-.036 26.805 26.805 0 0 0-.733-.009c-.707 0-1.259.096-1.675.309a1.686 1.686 0 0 0-.679.622c-.258.42-.374.995-.374 1.752v1.297h3.919l-.386 2.103-.287 1.564h-3.246v8.245C19.396 23.238 24 18.179 24 12.044c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.628 3.874 10.35 9.101 11.647Z"/></svg></span>
        <b>مجموعة فيسبوك</b>
        <span class="comm-handle">Ezz Library Group</span>
        <span class="comm-desc">اسأل، اقترح، وشارك مع باقي المستخدمين</span>
      </a>
      <a class="comm-card" href="https://www.youtube.com/@ezzlibraryai" target="_blank" rel="noopener noreferrer">
        <span class="comm-ico" aria-hidden="true"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false"><path fill="currentColor" d="M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z"/></svg></span>
        <b>يوتيوب</b>
        <span class="comm-handle">@ezzlibrary</span>
        <span class="comm-desc">شروحات وفيديوهات قصيرة عن الموارد</span>
      </a>
      <a class="comm-card" href="https://www.tiktok.com/@ezzlibrary" target="_blank" rel="noopener noreferrer">
        <span class="comm-ico" aria-hidden="true"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false"><path fill="currentColor" d="M12.525.02c1.31-.02 2.61-.01 3.91-.02.08 1.53.63 3.09 1.75 4.17 1.12 1.11 2.7 1.62 4.24 1.79v4.03c-1.44-.05-2.89-.35-4.2-.97-.57-.26-1.1-.59-1.62-.93-.01 2.92.01 5.84-.02 8.75-.08 1.4-.54 2.79-1.35 3.94-1.31 1.92-3.58 3.17-5.91 3.21-1.43.08-2.86-.31-4.08-1.03-2.02-1.19-3.44-3.37-3.65-5.71-.02-.5-.03-1-.01-1.49.18-1.9 1.12-3.72 2.58-4.96 1.66-1.44 3.98-2.13 6.15-1.72.02 1.48-.04 2.96-.04 4.44-.99-.32-2.15-.23-3.02.37-.63.41-1.11 1.04-1.36 1.75-.21.51-.15 1.07-.14 1.61.24 1.64 1.82 3.02 3.5 2.87 1.12-.01 2.19-.66 2.77-1.61.19-.33.4-.67.41-1.06.1-1.79.06-3.57.07-5.36.01-4.03-.01-8.05.02-12.07z"/></svg></span>
        <b>تيك توك</b>
        <span class="comm-handle">@ezzlibrary</span>
        <span class="comm-desc">نصيحة سريعة في دقيقة</span>
      </a>
      <a class="comm-card" href="https://www.instagram.com/ezzailibrary" target="_blank" rel="noopener noreferrer">
        <span class="comm-ico" aria-hidden="true"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false"><path fill="currentColor" d="M7.0301.084c-1.2768.0602-2.1487.264-2.911.5634-.7888.3075-1.4575.72-2.1228 1.3877-.6652.6677-1.075 1.3368-1.3802 2.127-.2954.7638-.4956 1.6365-.552 2.914-.0564 1.2775-.0689 1.6882-.0626 4.947.0062 3.2586.0206 3.6671.0825 4.9473.061 1.2765.264 2.1482.5635 2.9107.308.7889.72 1.4573 1.388 2.1228.6679.6655 1.3365 1.0743 2.1285 1.38.7632.295 1.6361.4961 2.9134.552 1.2773.056 1.6884.069 4.9462.0627 3.2578-.0062 3.668-.0207 4.9478-.0814 1.28-.0607 2.147-.2652 2.9098-.5633.7889-.3086 1.4578-.72 2.1228-1.3881.665-.6682 1.0745-1.3378 1.3795-2.1284.2957-.7632.4966-1.636.552-2.9124.056-1.2809.0692-1.6898.063-4.948-.0063-3.2583-.021-3.6668-.0817-4.9465-.0607-1.2797-.264-2.1487-.5633-2.9117-.3084-.7889-.72-1.4568-1.3876-2.1228C21.2982 1.33 20.628.9208 19.8378.6165 19.074.321 18.2017.1197 16.9244.0645 15.6471.0093 15.236-.005 11.977.0014 8.718.0076 8.31.0215 7.0301.0839m.1402 21.6932c-1.17-.0509-1.8053-.2453-2.2287-.408-.5606-.216-.96-.4771-1.3819-.895-.422-.4178-.6811-.8186-.9-1.378-.1644-.4234-.3624-1.058-.4171-2.228-.0595-1.2645-.072-1.6442-.079-4.848-.007-3.2037.0053-3.583.0607-4.848.05-1.169.2456-1.805.408-2.2282.216-.5613.4762-.96.895-1.3816.4188-.4217.8184-.6814 1.3783-.9003.423-.1651 1.0575-.3614 2.227-.4171 1.2655-.06 1.6447-.072 4.848-.079 3.2033-.007 3.5835.005 4.8495.0608 1.169.0508 1.8053.2445 2.228.408.5608.216.96.4754 1.3816.895.4217.4194.6816.8176.9005 1.3787.1653.4217.3617 1.056.4169 2.2263.0602 1.2655.0739 1.645.0796 4.848.0058 3.203-.0055 3.5834-.061 4.848-.051 1.17-.245 1.8055-.408 2.2294-.216.5604-.4763.96-.8954 1.3814-.419.4215-.8181.6811-1.3783.9-.4224.1649-1.0577.3617-2.2262.4174-1.2656.0595-1.6448.072-4.8493.079-3.2045.007-3.5825-.006-4.848-.0608M16.953 5.5864A1.44 1.44 0 1 0 18.39 4.144a1.44 1.44 0 0 0-1.437 1.4424M5.8385 12.012c.0067 3.4032 2.7706 6.1557 6.173 6.1493 3.4026-.0065 6.157-2.7701 6.1506-6.1733-.0065-3.4032-2.771-6.1565-6.174-6.1498-3.403.0067-6.156 2.771-6.1496 6.1738M8 12.0077a4 4 0 1 1 4.008 3.9921A3.9996 3.9996 0 0 1 8 12.0077"/></svg></span>
        <b>إنستجرام</b>
        <span class="comm-handle">@ezzailibrary</span>
        <span class="comm-desc">أرقام المكتبة وإنفوجرافيك</span>
      </a>
      <a class="comm-card" href="mailto:&#101;zz&#46;ailibrary&#64;gmail&#46;com" target="_blank" rel="noopener noreferrer">
        <span class="comm-ico" aria-hidden="true"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false"><path fill="currentColor" d="M20 4H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zm0 4-8 5-8-5V6l8 5 8-5v2z"/></svg></span>
        <b>البريد</b>
        <span class="comm-handle">ezz.ailibrary@gmail.com</span>
        <span class="comm-desc">اقترح موردًا أو أبلغ عن رابط</span>
      </a>
      </div>
    </div>
  </section>"""

def section_href(slug):
    """رابط القسم الصح. ١٨ سجل كانوا بيربطوا /catalog/s/research و/selfdev
    وهي صفحات مش موجودة → ٤٠٤ للزائر. لو مفيش صفحة قسم، نروح لصفحة المكتبة،
    ولو مفيش، للفهرس."""
    if os.path.exists('catalog/s/%s.html' % slug):
        return '/catalog/s/%s' % slug
    if os.path.exists('%s.html' % slug):
        return '/%s' % slug
    return '/catalog/'


SCORES = {}
def _load_scores():
    """درجات التقييم الداخلي من data/record_scores.json.

    (١ يناير ٢٠٢٧) قرار main: التقييم يظهر على صفحة السجل **جزئيًا وبمسمّاه**:
    «تقييم جزئي: ٧٢ من ١٠٠ — على ٦ معايير من ١٠». ممنوع رقم مجرد، وممنوع مقام
    بيوحي بتغطية كاملة وهو مش كامل. السجل اللي مفيش معيار مقاس ليه بيتكتب
    «لم يُقيَّم بعد» — مش صفر.
    ده تعديل على قرار ٣١ ديسمبر (التقييم داخلي) بتاريخ ١ يناير ٢٠٢٧.
    """
    global SCORES
    path = _arg('--scores', 'data/record_scores.json')
    try:
        d = json.load(open(path, encoding='utf-8'))
    except (OSError, ValueError):
        SCORES = {}
        return
    total = len(d.get('criteria') or []) or 10
    for r in d.get('rows') or []:
        rid = r.get('id')
        if rid:
            SCORES[rid] = (r.get('score'), len(r.get('measured') or []), total)


def rating_html(rid):
    """سطر التقييم على صفحة السجل — الصيغة النهائية (قرار main ١ يناير ٢٠٢٧).

    - كل المعايير مقاسة → «التقييم: س من ١٠٠».
    - بعضها مقاس      → «تقييم جزئي: س٪ على ٤ معايير من ١٠» (نسبة مئوية، **بلا /١٠٠**).
    - مفيش معيار مقاس → «لم يُقيَّم بعد».

    السبب: «١٠٠ من ١٠٠ — على ٤ معايير من ١٠» بيقراها الزائر «السجل مثالي»، وهو
    مش كذلك؛ ستة معايير ما اتقاستش. المقام ١٠٠ ممنوع مع تغطية جزئية.
    """
    got = SCORES.get(rid)
    if not got or not got[1]:
        return ('<div class="rate rate-none">لم يُقيَّم بعد'
                '<span class="rate-note">التقييم بيتحسب من معايير ليها دليل في البيانات؛ '
                'السجل ده لسه من غير معايير مقاسة.</span></div>')
    score, measured, total = got
    if measured >= total:
        return ('<div class="rate">التقييم: <b>%s</b> من ١٠٠'
                '<span class="rate-note">كل المعايير العشرة اتقاست.</span></div>'
                % ar(score))
    return ('<div class="rate">تقييم جزئي: <b>%s٪</b> على <b>%s</b> معايير من %s'
            '<span class="rate-note">النسبة محسوبة على المعايير اللي ليها دليل بس — '
            '%s معايير ما اتقاستش.</span></div>'
            % (ar(score), ar(measured), ar(total), ar(total - measured)))


def page(rid, v, sec_ar, sec_slug, related):
    sec_href = section_href(sec_slug)
    name=v.get('name') or ''
    en=v.get('en') or ''
    desc=v.get('desc') or ''
    # لابل التكلفة بيتولّد من الكود بجدول واحد — مش من حقل مكتوب بالإيد.
    # قبل كده ١٦١ سجل كانوا بيقولوا حاجتين متضادتين: cost=free و cost_ar=«السعر غير معلن».
    # (٢٩ ديسمبر) «غير محسوم» لوحدها بتقرأ كأننا مش عارفين. الصياغة بتقول للزائر
    # إن ده احتياط مش جهل: «السعر غير مؤكد — راجع الموقع».
    # (٢٩ ديسمبر) اللابل على /r/ بيطلع من cost_state — نفس حقل البطاقة، وإلا
    # الزائر بيشوف رقمين متناقضين لنفس السجل (الكارت «مفتوح المصدر» والصفحة «مجاني»).
    # (١ يناير ٢٠٢٧، main) حقل واحد للتكلفة: العرض بيقرا من `cost` — نفس الحقل
    # اللي الرقم بيتحسب منه. قبل كده كان بيقرا `cost_state`، و٣٢ سجل كانوا
    # `cost=free` و`cost_state=H/G`، فالصفحة كانت بتقول «مدفوع» والرقم يقول
    # ١٠٠٪ مجاني.
    cost_ar = COST_AR.get((v.get('cost') or 'unknown'), '')
    if not cost_ar:
        cost_ar = COST_STATE_AR.get(v.get('cost_state'), '')
    # (٢ يناير ٢٠٢٧، main — مراجعة المحتوى) صفة «مجاني» لوحدها ادعاء ناقص:
    # لازم معاها حدّها (سقف/خطة/شرط). `cost_cap` هو الحقل الواحد للحدّ:
    #   'unstated' = الصفحة اتقرت ومفيش سقف منشور → اللابل بيقول ده صريح
    #   أي نص    = الحدّ نفسه، بيتعرض في سطر «حدّ المجانية» تحت
    # سجل `cost=free` بلا `cost_cap` = عيب، وبوابة check_free_claims بتمسكه.
    _cap = str(v.get('cost_cap') or '').strip()
    if (v.get('cost') or '') == 'free' and _cap == 'unstated':
        cost_ar = 'مجاني بسقف غير معلن'
    cost=v.get('cost') or ''
    checked=v.get('checked') or ''
    url=v.get('url') or v.get('source_url') or ''
    country=v.get('country_ar') or ''
    lang=v.get('lang_ar') or ''
    sub=v.get('sub') or ''
    typ=v.get('type') or ''
    st=v.get('status3') or ''
    st_txt,st_cls=STATUS.get(st,('',''))
    is_book = typ in BOOK_TYPES
    dom=re.sub(r'^https?://','',url).split('/')[0] if url else ''
    title_bits=[name]
    if cost_ar: title_bits.append(cost_ar)
    title=f"{name} — {cost_ar} | مكتبة عز" if cost_ar else f"{name} | مكتبة عز"
    # متكررش وسم التكلفة لو الوصف نفسه بينتهي بيه (كان بيطلع «…من مايكروسوفت. مجاني»).
    import re as _re
    _has_cost = bool(cost_ar) and bool(_re.search(r'(?<![\w])%s(?![\w])' % _re.escape(cost_ar), desc or ''))
    _tail_cost = (cost_ar + '،') if (cost_ar and not _has_cost) else ''
    _checked_tail = (f"آخر فحص للرابط {ardate(checked)}." if checked else '')
    # (١ يناير ٢٠٢٧، main) أوصاف متطابقة = جوجل يختار وصفه هو بدل وصفنا.
    # لو الوصف مش بيذكر اسم السجل، بنقدّمه باسمه + نوعه + جهته — كلها حقول
    # حقيقية من السجل. القالب واحد، والمدخلات مختلفة، فالوصف بيختلف.
    if name and (not desc or name not in desc):
        _lead = name
        if typ:
            _lead += ' — ' + typ
        if dom:
            _lead += ' · ' + dom
        desc = (_lead + ': ' + desc) if desc else _lead
    full_descr = ' '.join(x for x in [desc, _tail_cost, _checked_tail] if x)
    # لو النص الكامل أطول من الحد، بنقصّ الوصف نفسه عند كلمة كاملة وبنسيب
    # ذيل التكلفة/التاريخ بره — أحسن من «مجاني جزئيًا» تتقصّ لـ«مجاني».
    if len(full_descr) > 155:
        descr = word_cut(desc or '', 155)
    else:
        descr = full_descr
    canonical=f"https://ezz-library.pages.dev/r/{rid}"
    badges=[]
    # (٢ يناير ٢٠٢٧، main) سجل بلا رابط مصدر ممنوع يبان متحقق: مفيش شارة
    # «الرابط شغال» ولا «آخر فحص للرابط» — بدالها «قيد التأكد — بلا مصدر».
    _has_src = bool((url or '').strip())
    if not _has_src:
        badges.append('<span class="badge warn">قيد التأكد — بلا مصدر</span>')
    if meaningful(cost_ar): badges.append(f'<span class="badge free">{esc(meaningful(cost_ar))}</span>')
    if _has_src and checked: badges.append(f'<span class="badge">آخر فحص للرابط: {ardate(checked)}</span>')
    if _has_src and st_txt: badges.append(f'<span class="badge {st_cls}">{st_txt}</span>')
    if v.get('peer_oa'): badges.append('<span class="badge">محكم مفتوح الوصول</span>')
    # (٣١ ديسمبر) مستوى المراجعة الحقيقي بكلمات الزائر — بدل وسم «متحقق» المبهم.
    _lvl = {'link_checked': 'الرابط شغال', 'source_opened': 'مصدر مفتوح',
            'human_reviewed': 'مراجعة آلية بدليل'}.get(v.get('review_level'))
    if _lvl and _has_src: badges.append('<span class="badge badge-level">%s</span>' % _lvl)
    _cl=[meaningful(country),meaningful(lang)]
    if any(_cl):
        badges.append(f'<span class="badge">{esc(" · ".join(x for x in _cl if x))}</span>')
    rows=[('المعرّف',rid),('القسم',f'<a href="{sec_href}">{esc(sec_ar)}</a>')]
    if meaningful(sub): rows.append(('التصنيف',esc(meaningful(sub))))
    if meaningful(typ): rows.append(('النوع',esc(meaningful(typ))))
    if meaningful(cost_ar): rows.append(('التكلفة',esc(meaningful(cost_ar))))
    if (v.get('cost') or '') == 'free' and _cap and _cap != 'unstated':
        rows.append(('حدّ المجانية', esc(_cap)))
    if meaningful(country): rows.append(('الدولة',esc(meaningful(country))))
    if meaningful(lang): rows.append(('اللغة',esc(meaningful(lang))))
    if dom: rows.append(('الرابط الرسمي',esc(dom)))
    # (٢ يناير ٢٠٢٧، main) الخدمة/الأداة ليها «شروط استخدام»؛ المحتوى ليه
    # «ترخيص». وممنوع سجل يفضل من غير الصف: قيمة أو «غير معلن». و`license_note`
    # (المكتبة بتشاور على الموقع ومش بتستضيف نسخة) لازم يبان للزائر تحت الصف —
    # ده أهم سطر لسجل حقوقه محفوظة.
    _svc = str(typ or '').strip() in ('أداة', 'خدمة', 'أدوات', 'خدمات', 'منصة', 'تطبيق')
    _lic_lbl = 'شروط الاستخدام' if _svc else 'الترخيص'
    _NA = 'غير قابل للتطبيق — خدمة بشروط استخدام'
    _UNSTATED = 'غير معلن — الجهة مش بتعلن ترخيص'
    _SENTINEL = {'external-link', 'external', 'unstated', 'unknown', 'none', 'n/a', '-'}
    _lic_val = str(v.get('license') or '').strip()
    if _lic_val.lower() in _SENTINEL:
        _lic_val = ''
    if v.get('license_url') and _lic_val:
        rows.append((_lic_lbl, '<a href="%s" target="_blank" rel="nofollow noopener">%s</a>'
                     % (esc(v['license_url']), esc(_lic_val))))
    elif _svc:
        # حالة طبيعية مش خطأ ومش فراغ.
        rows.append((_lic_lbl, esc(_lic_val or _NA)))
    else:
        rows.append((_lic_lbl, esc(_lic_val or _UNSTATED)))
    _lnote = str(v.get('license_note') or '').strip()
    if _lnote:
        rows.append(('ملاحظة الترخيص', esc(_lnote)))
    # إعادة الاستخدام ≠ المجانية: بوابة ممكن تكون مجانية القراءة وترخيصها
    # يمنع النشر التجاري. الحقل ده بيقول مسموح إيه فعلًا، و«غير محقق» لما
    # الترخيص ما اتقريش من صفحته (main ٣١ ديسمبر ٢٠٢٦).
    if v.get('license_reuse'):
        rows.append(('إعادة الاستخدام', esc(v['license_reuse'])))
    if is_book and v.get('source_url'):
        src_dom = re.sub(r'^https?://', '', v['source_url']).split('/')[0]
        rows.append(('المصدر', esc(src_dom)))
    # مصدر المجانية: الصفحة اللي قريت منها إن المورد مجاني — مش تخمين.
    # بيظهر بس لما السجل مجاني/مجاني جزئيًا وفيه رابط مصدر مقروء.
    # تاريخ قراءة الشروط: `cost_checked` أو `evidence_checked` بس. ممنوع
    # السقوط على `checked` (تاريخ فحص الرابط) — ده كان بيدي تاريخ فحص لينك
    # على إنه تاريخ قراءة شروط، وده ادعاء مش مسنود (٢٩ ديسمبر ٢٠٢٦).
    # الصف مش بيظهر خالص لو مفيش تاريخ قراءة حقيقي؛ سطر فحص الرابط لوحده هو
    # الحقيقة الوحيدة اللي بنعرفها وقتها.
    # صف دليل التكلفة: عنوانه يتبع حالة السجل (قرار main ٣٠ ديسمبر ٢٠٢٦، بصيغة
    # وكيل التصميم):
    #   free / free_partial / conditional → «شروط المجانية»
    #   paid                              → «مصدر السعر»
    #   غير مؤكد (unknown وأي حالة تانية)  → «مصدر التكلفة» بلا أي تاريخ
    # القاعدة الحاكمة: مفيش سجل يخفي تاريخ حد راجعه، ومفيش سجل يدّعي فحص مش
    # موجود. فالسجل اللي ليه تاريخ قراءة بيقول «اتقرأ في <التاريخ>»، واللي
    # مفيش له تاريخ بيعرض مصدره بس من غير ما يدّعي تاريخ.
    _read = v.get('cost_checked') or v.get('evidence_checked') or ''
    _src = v.get('cost_source') or v.get('source_url') or v.get('evidence_url') or ''

    def _with_src(prefix=''):
        val = prefix
        if _src.startswith('http'):
            _dom = re.sub(r'^https?://', '', _src).rstrip('/')
            if val:
                val += ' — '
            # (١ يناير ٢٠٢٧) الرابط الطويل بيتقص في العرض، فالعنوان الكامل لازم
            # يبقى في title كمان — القصّاصة لوحدها بتخفي آخر العنوان للأبد.
            val += ('<a href="%s" title="%s" target="_blank" rel="nofollow noopener">%s</a>'
                    % (esc(_src), esc(_src), esc(_dom)))
        return val

    if cost in ('free', 'free_partial', 'conditional'):
        if _read:
            rows.append(('شروط المجانية', _with_src('اتقرأت في %s' % ardate(_read))))
    elif cost == 'paid':
        if _read:
            rows.append(('مصدر السعر', _with_src('اتقرأ في %s' % ardate(_read))))
        elif _src.startswith('http'):
            rows.append(('مصدر السعر', _with_src()))
    else:
        if _src.startswith('http'):
            rows.append(('مصدر التكلفة', _with_src()))
    # حقول البطاقة الستة: بتظهر **بس** لما تكون مسنودة بجملة + لينك + تاريخ.
    # القيمة اللي بلا دليل بتختفي خالص، ومش بنكتب «غير معروف» — صف بلا معنى
    # بيعلّم الزائر يتجاهل باقي الصفوف (قرار main ٢٨ ديسمبر).
    _ATTRS = (
        ('works_in_egypt', 'متاح في مصر'),
        ('signup_required', 'التسجيل مطلوب'),
        ('commercial_use', 'الاستخدام التجاري'),
        ('needs_vpn', 'يحتاج VPN'),
    )
    for _f, _label in _ATTRS:
        _val = v.get(_f)
        _src = str(v.get(_f + '_source') or '')
        _ev = str(v.get(_f + '_evidence') or '').strip()
        _chk = v.get(_f + '_checked') or ''
        if _val is None or not _src.startswith('http') or not _ev:
            continue
        if _val is False:
            _txt = 'لا'
        elif _val is True:
            _txt = 'نعم'
        else:
            _txt = esc(str(_val))
        _dom2 = re.sub(r'^https?://', '', _src).split('/')[0]
        _cell = '%s — <a href="%s" target="_blank" rel="nofollow noopener">%s</a>' % (
            _txt, esc(_src), esc(_dom2))
        if _chk:
            _cell += ' · %s' % ardate(_chk)
        rows.append((_label, _cell))
    # (١ يناير ٢٠٢٧، main) حقلان في المخطط ومش ظاهرين على الصفحة: level
    # (٧١ سجل) وfree_limits (٤). الحقل الفاضي مايتكتبش خالص — مفيش ليبل بلا قيمة،
    # ومفيش قيمة من عندنا. free_limits أهم سطر في البطاقة لما يكون موجود، لأنه
    # اللي بيقول للزائر الخطة المجانية بتغطي احتياجه ولا لأ.
    _LVL = {'high': 'متقدم', 'mid': 'متوسط', 'low': 'مبتدئ',
            'beginner': 'مبتدئ', 'intermediate': 'متوسط', 'advanced': 'متقدم'}
    _lvl = str(v.get('level') or '').strip()
    if _lvl and _lvl.lower() not in ('unknown', 'غير محدد'):
        rows.append(('المستوى', esc(_LVL.get(_lvl.lower(), _lvl))))
    _fl = str(v.get('free_limits') or '').strip()
    # 'unknown' تصريح بعدم المعرفة، مش قيمة — مالوش ليبل على الصفحة.
    if _fl and _fl.lower() not in ('unknown', 'غير محدد'):
        rows.append(('حدود الخطة المجانية', esc(_fl)))
    # (٢ يناير ٢٠٢٧) التقييم كان على البطاقة بس؛ بقى على صفحة السجل كمان،
    # بنفس الصيغة وبنفس رابط طريقة التقييم. «غير محسوب» تفضل غير محسوب.
    _sc = v.get('score')
    if v.get('score_state') == 'computed' and isinstance(_sc, int):
        _grade = str(v.get('grade_ar') or '').strip()
        _val = '%d/100' % _sc + (' · %s' % esc(_grade) if _grade else '')
        rows.append(('التقييم', '<a href="/policies/score-100">%s</a>' % _val))
    if checked: rows.append(('تاريخ آخر فحص للرابط',ardate(checked)))
    # (٢ يناير ٢٠٢٧، main) سياسة النشر بتوعد بمستوى مراجعة مكتوب على كل سجل.
    _RL = {'link_checked': 'فحص آلي للرابط', 'source_opened': 'مراجعة آلية بدليل',
           'human_reviewed': 'مراجعة تحريرية', 'browser_checked': 'فحص متصفح'}
    _rdec = str(v.get('review_decision') or '').strip()
    _rl = _RL.get(str(v.get('review_level') or '').strip())
    if _rdec or _rl:
        rows.append(('مستوى المراجعة', esc(_rdec or _rl)))
    facts=''.join(f'<dt>{k}</dt><dd>{v2}</dd>' for k,v2 in rows)
    # (٢ يناير ٢٠٢٧، main) بلوك «من المصدر»: المقتطف زي ما هو من الصفحة بين
    # علامتي اقتباس + لينك المصدر + تاريخ الفحص. شرط محمد: مفيش مقتطف حقيقي
    # = مفيش بلوك خالص (ممنوع بلوك فاضي أو نص مولّد)، ومفيش تحرير ولا تلخيص.
    _ex = (v.get('evidence_excerpt') or '').strip()
    _eu = (v.get('evidence_url') or '').strip()
    _ed = (v.get('evidence_checked') or '').strip()
    evblock = ''
    _REASON_AR = {'http_403': 'المصدر بيرفض الطلب الآلي (403)',
                  'http_401': 'المصدر بيطلب تسجيل دخول (401)',
                  'http_404': 'صفحة المصدر مش موجودة (404)',
                  'no_readable_text': 'صفحة المصدر من غير نص مقروء',
                  'not_html': 'رابط المصدر مش صفحة HTML',
                  'URLError': 'تعذّر الوصول للمصدر',
                  'timeout': 'المصدر مش بيرد'}
    if (not _ex) and v.get('evidence_state') == 'unreachable':
        _why = _REASON_AR.get(str(v.get('evidence_reason') or ''), 'المصدر مش متاح للفحص الآلي')
        evblock = ('<section class="from-src" aria-label="حالة الدليل">'
                   '<h2>قيد التأكد</h2>'
                   '<p class="src-line">لسه مفيش مقتطف من المصدر: %s.</p></section>' % esc(_why))
    elif _ex and _eu.startswith('http'):
        _edx = (v.get('evidence_excerpt_date') or '').strip()
        _edtxt = (' · الاقتباس مسحوب من الصفحة في %s' % ardate(_edx)) if _edx else ''
        # (٢ يناير ٢٠٢٧، main) وسم «دليل ضعيف» لازم يبان للزائر، مش يتخبى في
        # الداتا. السجل صاحبه مقتطف حقيقي بس جملة قالب مش وصف محتوى —
        # فبيتعرض، وبيتنبّه إنه مش دليل كامل، ومش بيتحسب في عدّاد التغطية.
        _weaknote = ('<p class="src-weak">دليل ضعيف: الاقتباس جملة عامة من الصفحة، '
                     'مش وصف للمحتوى — مش بيتحسب دليل كامل.</p>'
                     if v.get('evidence_weak') else '')
        evblock = ('<section class="from-src" aria-label="من المصدر">'
                   '<h2>من المصدر</h2>'
                   '<blockquote>«%s»</blockquote>'
                   '<p class="src-line"><a href="%s" target="_blank" rel="nofollow noopener">المصدر</a>%s</p>%s'
                   '</section>' % (esc(_ex), esc(_eu), _edtxt, _weaknote))
    if is_book:
        cta = f'<a class="cta" href="{esc(url)}" target="_blank" rel="nofollow noopener">اقرأ أو حمّل من المصدر</a>\n<div class="hint">الرابط بيوديك لصفحة الكتاب عند مصدره. المكتبة مش بتستضيف أي ملف ومش بتعيد توزيعه.</div>' if url else ''
    else:
        cta = f'<a class="cta" href="{esc(url)}" target="_blank" rel="nofollow noopener">افتح الموقع الرسمي</a>\n<div class="hint">الرابط بيوديك للموقع الرسمي مباشرة. المكتبة مش بتستضيف أي ملف من الموقع.</div>' if url else ''

    # (٢ يناير ٢٠٢٧، main) لافتة الحقوق فوق الصفحة لسجل حقوقه محفوظة بنص صريح —
    # القرار: الكتاب يفضل في المكتبة، واللافتة تبان واضحة مش مدفونة في صف.
    _rights = ''
    if v.get('license_state') == 'rights_reserved' and str(v.get('license') or '').strip():
        _n_v, _n_all = rights_verified_counts()
        _rights = ('<div class="rights-banner" role="note">'
                   '<strong>%s</strong>'
                   '<span>المكتبة بتشاور على ملف الوزارة الرسمي ومش بتحتفظ بنسخة.'
                   '%s</span>'
                   '</div>' % (esc(str(v['license']).strip()),
                               (' متأكد على %s من %s.' % (ar(_n_v), ar(_n_all)))
                               if _n_all else ''))
    # (٢ يناير ٢٠٢٧، main) تحذيرات الاستخدام: شارة على البطاقة، والنص كامل هنا.
    _warns = [w for w in (v.get('warnings') or []) if isinstance(w, dict) and w.get('text_ar')]
    warnblock = ''
    if _warns:
        warnblock = ('<section class="warn-block" aria-label="تحذيرات الاستخدام">'
                     '<h2>قبل ما تستخدمه</h2><ul>'
                     + ''.join('<li>%s</li>' % esc(w['text_ar']) for w in _warns)
                     + '</ul></section>')
    # (٢ يناير ٢٠٢٧، main) حالة النص القانوني: ساري/معدَّل بمصدره وتاريخه ومقتطفه،
    # واللي مش متحقق بيفضل «لم يُتحقق منها من مصدر رسمي» — أمانة مش عيب.
    _ts = str(v.get('text_status') or '').strip()
    statusblock = ''
    if _ts:
        _tsd = str(v.get('text_status_checked') or '').strip()
        _tss = str(v.get('text_status_source_name') or '').strip()
        _tsx = str(v.get('text_status_excerpt') or '').strip()
        _tsu = str(v.get('text_status_source') or '').strip()
        statusblock = ('<section class="text-status" aria-label="حالة النص">'
                       '<h2>حالة النص: %s</h2>'
                       '<p class="ts-line">%s%s</p>'
                       '%s'
                       '</section>'
                       % (esc(_ts),
                          ('الجهة: %s' % esc(_tss)) if _tss else '',
                          (' · آخر تحقق: %s' % ardate(_tsd)) if _tsd else '',
                          ('<blockquote>«%s»</blockquote>' % esc(_tsx)) if _tsx else ''))
        if _tsu.startswith('http'):
            statusblock = statusblock.replace('</section>',
                '<p class="ts-line"><a href="%s" target="_blank" rel="nofollow noopener">المصدر الرسمي</a></p></section>'
                % esc(_tsu))
    _share_txt = esc(name) + ' — مكتبة عز للذكاء الاصطناعي'
    _share_msg = _share_txt + '\n' + canonical
    _wa = 'https://wa.me/?text=' + quote(_share_msg)
    _tg = 'https://t.me/share/url?url=' + quote(canonical) + '&text=' + quote(_share_txt)
    _em = 'mailto:?subject=' + quote(_share_txt) + '&body=' + quote(_share_msg)
    share = ('<div class="share"><span class="share-h">شارك عبر</span>'
             '<a class="share-btn wa" href="' + _wa + '" target="_blank" rel="noopener noreferrer" aria-label="مشاركة على واتساب" title="واتساب">'
             '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="currentColor" d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z"/></svg></a>'
             '<a class="share-btn tg" href="' + _tg + '" target="_blank" rel="noopener noreferrer" aria-label="مشاركة على تليجرام" title="تليجرام">'
             '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="currentColor" d="M11.944 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0a12 12 0 0 0-.056 0zm4.962 7.224c.1-.002.321.023.465.14a.506.506 0 0 1 .171.325c.016.093.036.306.02.472-.18 1.898-.962 6.502-1.36 8.627-.168.9-.499 1.201-.82 1.23-.696.065-1.225-.46-1.9-.902-1.056-.693-1.653-1.124-2.678-1.8-1.185-.78-.417-1.21.258-1.91.177-.184 3.247-2.977 3.307-3.23.007-.032.014-.15-.056-.212s-.174-.041-.249-.024c-.106.024-1.793 1.14-5.061 3.345-.48.33-.913.49-1.302.48-.428-.008-1.252-.241-1.865-.44-.752-.245-1.349-.374-1.297-.789.027-.216.325-.437.893-.663 3.498-1.524 5.83-2.529 6.998-3.014 3.332-1.386 4.025-1.627 4.476-1.635z"/></svg></a>'
             '<a class="share-btn em" href="' + _em + '" aria-label="مشاركة عبر الإيميل" title="إيميل">'
             '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><rect x="2.5" y="5" width="19" height="14" rx="2.5" fill="none" stroke="currentColor" stroke-width="1.8"/>'
             '<path d="M3.2 6.4 12 13l8.8-6.6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg></a></div>')
    rel=''.join(f'<li><a href="/r/{r["id"]}">{esc(r["name"])}</a><span class="rid">{r["id"]}</span></li>' for r in related)
    # JSON-LD
    entity={'@type':TYPE_MAP.get(typ,'CreativeWork'),'@id':f'{canonical}#item','name':name,
            'description':desc or None,'url':url or None,'inLanguage':'ar'}
    if en: entity['alternateName']=en
    if url: entity['sameAs']=url
    if cost=='free': entity['isAccessibleForFree']=True; entity['offers']={'@type':'Offer','price':'0','priceCurrency':'USD'}
    if typ in ('أداة','منصة'): entity['applicationCategory']='UtilitiesApplication'; entity['operatingSystem']='Web'
    entity={k:v2 for k,v2 in entity.items() if v2 not in (None,'')}
    ld={'@context':'https://schema.org','@graph':[
        entity,
        {'@type':'WebPage','@id':f'{canonical}#page','url':canonical,'name':title,'inLanguage':'ar',
         'dateModified':checked or None,'mainEntity':{'@id':f'{canonical}#item'},
         'isPartOf':{'@type':'WebSite','name':'مكتبة عز للذكاء الاصطناعي','url':'https://ezz-library.pages.dev/'}},
        {'@type':'BreadcrumbList','itemListElement':[
            {'@type':'ListItem','position':1,'name':'الرئيسية','item':'https://ezz-library.pages.dev/'},
            {'@type':'ListItem','position':2,'name':'الفهرس الشامل','item':'https://ezz-library.pages.dev/catalog/'},
            {'@type':'ListItem','position':3,'name':sec_ar,'item':f'https://ezz-library.pages.dev{sec_href}'},
            {'@type':'ListItem','position':4,'name':name,'item':canonical}]}]}
    ld={k:v2 for k,v2 in ld.items()}
    ld['@graph'][1]={k:v2 for k,v2 in ld['@graph'][1].items() if v2 is not None}
    # (٢ يناير ٢٠٢٧، main) قرار: حقل واحد للتقييم — 73/100 بتاع البطاقة.
    # «التقييم الجزئي» (record_scores.json) اتشال من الصفحة نهائيًا.
    rating = ''
    fav = ('<div class="favwrap"><button class="favbtn" type="button" data-fav="%s" '
           'aria-pressed="false"><span class="favstar">☆</span> أضف للمفضلة</button>'
           '<span class="favhint">المفضلة بتتحفظ على المتصفح ده بس — زي صفحة المفضلة.</span></div>'
           % esc(rid))
    html_doc=f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8"><meta name="google" content="notranslate">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(descr)}">
<link rel="canonical" href="{canonical}">
<link rel="stylesheet" href="/soc.css">
<link rel="manifest" href="/manifest.webmanifest">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:type" content="article">
<meta property="og:title" content="{esc(name)}">
<meta property="og:description" content="{esc(descr)}">
<meta property="og:url" content="{canonical}">
<meta property="og:locale" content="ar_EG">
<meta name="DC.title" content="{esc(name)}">
<meta name="DC.creator" content="{esc(dom)}">
<meta name="DC.subject" content="{esc(sec_ar)} · {esc(sub)}">
<meta name="DC.description" content="{esc(descr)}">
<meta name="DC.publisher" content="مكتبة عز للذكاء الاصطناعي">
<meta name="DC.date" content="{checked}">
<meta name="DC.type" content="{esc(typ)}">
<meta name="DC.format" content="text/html">
<meta name="DC.identifier" content="{canonical}">
<meta name="DC.source" content="{esc(url)}">
<meta name="DC.language" content="{esc(lang)}">
<meta name="DC.rights" content="{esc(cost_ar)}">
<style>{CSS}</style>
</head>
<body>
<a class="skip" href="#main">تخطي إلى المحتوى</a>
<main id="main" class="wrap">
<header class="top"><div class="brand">مكتبة عز <span class="sub">للذكاء الاصطناعي</span></div></header>
<nav class="crumb"><a href="/">الرئيسية</a> › <a href="/catalog/">الفهرس الشامل</a> › <a href="{sec_href}">{esc(sec_ar)}</a> › {esc(name)}</nav>
<h1>{esc(name)}</h1>
{f'<div class="en">{esc(en)}</div>' if en else ''}
<div class="badges">{''.join(badges)}</div>
{f'<div class="desc">{esc(desc)}</div>' if desc else ''}
{_rights}
{statusblock}
{warnblock}
<dl class="facts">{facts}</dl>
{cta}
{evblock}
{rating}
{fav}
{share}
<h2>موارد قريبة من نفس القسم</h2>
<ul class="related">{rel}<li><a href="{sec_href}">كل {esc(sec_ar)} ←</a></li></ul>
{NAV}
<footer>مكتبة عز للذكاء الاصطناعي — المعرفة متاحة للجميع · <a href="https://ezz-library.pages.dev">ezz-library.pages.dev</a></footer>
</main>
<script src="/pwa.js" defer></script>
<script src="/a11y.js" defer></script>
<script src="../count.js" defer></script>
<script>
/* (١ يناير ٢٠٢٧) زرار المفضلة على صفحة السجل — نفس مفتاح app.js (ezz_favs_v1)
   ونفس شكل البيانات (مصفوفة معرّفات)، فالمفضلة وصفحة /favorites بيتقروا نفس الحاجة. */
(function(){{
  var KEY='ezz_favs_v1';
  function read(){{try{{var r=localStorage.getItem(KEY);return r?JSON.parse(r):[]}}catch(e){{return []}}
  function write(v){{try{{localStorage.setItem(KEY,JSON.stringify(v))}}catch(e){{}}
  function paint(b,on){{b.setAttribute('aria-pressed',on?'true':'false');
    b.innerHTML='<span class="favstar">'+(on?'★':'☆')+'</span> '+(on?'في المفضلة':'أضف للمفضلة');}}
  var b=document.querySelector('[data-fav]'); if(!b) return;
  var id=b.getAttribute('data-fav');
  paint(b, read().indexOf(id)>-1);
  b.addEventListener('click',function(){{
    var f=read(), i=f.indexOf(id);
    if(i>-1){{f.splice(i,1);}}else{{f.push(id);}}
    write(f); paint(b, f.indexOf(id)>-1);
    var c=document.getElementById('favCount'); if(c) c.textContent=String(f.length);
  }});
}})();
</script>
<!-- شريط «أدوات العرض» ثابت فوق المحتوى (في a11y.js: .a11y ثابت تحت بـposition: fixed).
     من غير مساحة تحته، آخر صف في الجدول بيتخفي وراه على الموبايل: القياس على
     ٣٩٠px (٢٩ ديسمبر) كان الصف عند ٧٨٢-٨١٢ والشريط عند ٧٩١-٨٣٩ = تقاطع ٢١ بكسل.
     بنقيس ارتفاع الشريط من الـDOM مش رقم ثابت، عشان لو الشريط اتغيّر بكره
     المساحة تفضل صح؛ وبناخد الأكبر من الـpadding الموجود عشان ما نلغيش تنسيقًا. -->
<script>
(function(){{
  function pad(){{
    var bar=document.querySelector('.a11y'); if(!bar) return false;
    var need=Math.round(bar.getBoundingClientRect().height)+24;
    var cur=parseFloat(getComputedStyle(document.body).paddingBottom)||0;
    if(need>cur) document.body.style.paddingBottom=need+'px';
    return true;
  }}
  function start(){{
    if(pad()) return;
    var n=0, t=setInterval(function(){{ if(pad()||++n>20) clearInterval(t); }},250);
  }}
  if(document.readyState==='complete') start(); else window.addEventListener('load',start);
  window.addEventListener('resize',pad);
}})();
</script>
<script type="application/ld+json">
{json.dumps(ld,ensure_ascii=False,indent=1)}
</script>
</body>
</html>
"""
    return html_doc, dict(title=title, descr=descr, ld_type=entity['@type'], has_price=('offers' in entity),
                          has_url=bool(url), has_en=bool(en), has_desc=bool(desc), checked=checked)

_load_scores()
os.makedirs(OUT,exist_ok=True)
manifest=[]; sm=[]
by_sec={}
for r in pri: by_sec.setdefault(r['section'],[]).append(r['id'])
for r in pri:
    rid=r['id']; v=E[rid]
    sec_ar=r['section_ar']; sec_slug=r['section']
    peers=[x for x in by_sec[r['section']] if x!=rid][:3]
    related=[{'id':p,'name':E[p].get('name','')} for p in peers]
    doc,meta=page(rid,v,sec_ar,sec_slug,related)
    open(f"{OUT}/{rid}.html",'w',encoding='utf-8').write(doc)
    manifest.append(dict(id=rid, file=f"{rid}.html", url=f"https://ezz-library.pages.dev/r/{rid}",
                         section=sec_slug, section_ar=sec_ar, **meta))
    sm.append(f"  <url>\n    <loc>https://ezz-library.pages.dev/r/{rid}</loc>\n    <lastmod>{meta['checked'] or '2026-12-26'}</lastmod>\n  </url>")
open(f"{OUT}/sitemap-records.xml",'w',encoding='utf-8').write(
 '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+"\n".join(sm)+"\n</urlset>\n")
json.dump(dict(generated_at="2026-12-26T21:18:00+02:00", source="data/canonical.json (live, 1308 entries)",
               count=len(manifest), records=manifest), open(f"{OUT}/manifest.json",'w'),ensure_ascii=False,indent=1)
from collections import Counter
print("built:",len(manifest))
print("no url:",sum(1 for m in manifest if not m['has_url']))
print("no en:",sum(1 for m in manifest if not m['has_en']))
print("with price:",sum(1 for m in manifest if m['has_price']))
print("ld types:",Counter(m['ld_type'] for m in manifest))
print("sizes avg KB:", round(sum(os.path.getsize(f"{OUT}/{m['file']}") for m in manifest)/len(manifest)/1024,1))
