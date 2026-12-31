#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مولّد صفحة «الكتب المجانية» (/books/) من data/free_books.json.

القاعدة الحاكمة (قرار main ٢٨ ديسمبر ٢٠٢٦): المكتبة **بتدل** على المصادر، ومش
بتنشر محتواها. ممنوع تحميل أو استضافة أو نسخ أي كتاب جوه مكتبة عز — كل بطاقة
بتفتح على الموقع الأصلي، ومفيش أي رابط ملف مباشر على موقعنا.

وعشان كده الصفحة بتتولّد من ملف بيانات، مش بتتكتب بالإيد: أي مصدر جديد أو
تعديل في حدوده بيتكتب في data/free_books.json ويتولّد هنا.

  python3 tools/gen_free_books.py .          # يكتب books/index.html
  python3 tools/gen_free_books.py . --check  # يقارن بس
"""
import html
import json
import os
import re
import sys

DATA = 'data/free_books.json'
OUT = 'books/index.html'
SHELL_FROM = 'opps/index.html'
KICKER = 'مكتبة متخصصة داخل مكتبة عز'


MONTHS_AR = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو',
             'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
AR_DIGITS = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')


def ar_date(iso):
    """2026-12-28 -> ٢٨ ديسمبر ٢٠٢٦ — صيغة الموقع، مش ISO خام."""
    try:
        y, m, d = (iso or '').split('-')
        return '%s %s %s' % (str(int(d)).translate(AR_DIGITS), MONTHS_AR[int(m) - 1],
                             str(y).translate(AR_DIGITS))
    except (ValueError, IndexError):
        return iso or ''


def esc(s):
    return html.escape(s or '', quote=True)


def read(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


def shell(root):
    """هيدر وفوتر وذيل الصفحة من صفحة مكتبة موجودة — نفس الهوية بالحرف."""
    src = read(os.path.join(root, SHELL_FROM))
    head = src[:src.index('</head>')]
    # صفحة المصدر بتحمل بلوك هيرو مدسوس جوّه الـhead (unify بيحطّه بين
    # <!doc و type html>). بنشيله هنا، وإلا الصفحة الجديدة تطلع بهيرو مكرر
    # وبالدوك تايب مقطوع.
    head = re.sub(r'<!--\s*shell:hero\s*-->.*?<!--\s*/shell:hero\s*-->', '', head, flags=re.S)
    head = re.sub(r'<!doc\s*\n?', '<!doctype html>\n', head, count=1)
    head = head.replace('\ntype html>', '')
    header = src[src.index('<header'):src.index('</header>') + len('</header>')]
    footer = src[src.index('<footer'):]
    return head, header, footer


def card(s):
    badge = ('<span class="badge ok">%s</span>' % esc(s['status_ar'])) if s.get('status') == 'available' \
        else ('<span class="badge warn">%s</span>' % esc(s['status_ar']))
    note = ('<p class="fb-note">%s</p>' % s['note_ar']) if s.get('note_ar') else ''
    return """      <article class="fb-card">
        <h3><a href="%(url)s" target="_blank" rel="noopener">%(name)s</a> %(badge)s</h3>
        <p class="fb-en">%(en)s</p>
        <p><b>إيه اللي بيقدمه:</b> %(offers)s</p>
        <p><b>إزاي توصله مجانًا:</b> %(access)s</p>
        <p class="fb-limits"><b>حدود الاستخدام:</b> %(limits)s</p>
        %(note)s
        <p class="fb-meta">المصدر: <a href="%(limits_source)s" target="_blank" rel="noopener">%(limits_source)s</a> · آخر تحقق: <time datetime="%(checked_iso)s">%(checked_ar)s</time></p>
      </article>""" % {
        'url': esc(s['url']), 'name': esc(s['name_ar']), 'en': esc(s['name_en']),
        'badge': badge, 'offers': s['offers_ar'], 'access': s['access_ar'],
        'limits': s['limits_ar'], 'note': note,
        'limits_source': esc(s['limits_source']),
        'checked_iso': esc(s['checked']), 'checked_ar': ar_date(s['checked']),
    }


BOOK_TITLE = 'الكتب المجانية — مكتبات تفتح كتبها مجانًا | مكتبة عز'
BOOK_DESC = ('ست مكتبات رقمية بتتيح كتبها مجانًا: المكتبة الوقفية، الشاملة، هنداوي، '
             'جوتنبرج، Standard Ebooks، Open Library — بحدود استخدام كل واحدة مكتوبة من صفحتها.')

OPPS_PAGES = ('admin', 'alerts', 'careers', 'courses', 'finder', 'index',
              'opportunity', 'scholarships', 'search', 'technical', 'tracking')


def absolutize(s):
    """قشرة الصفحة بتتنسخ من opps/index.html، فلازم أي لينك نسبي فيها يتحوّل مطلق
    على /opps/ — وإلا بيتحل على /books/ ويرجع ٤٠٤ (٩ لينكات + ملف CSS، اتكشفوا ٣٠ ديسمبر)."""
    s = re.sub(r'href="(%s)\.html((?:#[^"]*|\?[^"]*)?)"' % '|'.join(OPPS_PAGES),
               r'href="/opps/\1.html\2"', s)
    s = re.sub(r'(href|src)="assets/', r'\1="/opps/assets/', s)
    return s


def build(root):
    data = json.load(open(os.path.join(root, DATA), encoding='utf-8'))
    srcs = data['sources']
    head, header, footer = (absolutize(x) for x in shell(root))

    # العنوان والوصف والكانونيكال بتاعة الصفحة دي
    head = re.sub(r'<title>.*?</title>',
                  '<title>' + BOOK_TITLE + '</title>',
                  head, count=1, flags=re.S)
    head = re.sub(r'<meta name="description" content="[^"]*">',
                  '<meta name="description" content="' + BOOK_DESC + '">', head, count=1)
    # (٣١ ديسمبر ٢٠٢٦) القشرة جاية من opps/index.html، فكانت /books بتورّث
    # og:title وog:description وtwitter:* بتوع «بوابة الفرص» — يعني مشاركة
    # صفحة الكتب كانت بتظهر باسم بوابة الفرص. الوسوم بتتكتب هنا مع العنوان.
    head = re.sub(r'(<meta property="og:title" content=")[^"]*(")',
                  lambda m: m.group(1) + BOOK_TITLE + m.group(2), head, count=1)
    head = re.sub(r'(<meta property="og:description" content=")[^"]*(")',
                  lambda m: m.group(1) + BOOK_DESC + m.group(2), head, count=1)
    head = re.sub(r'(<meta name="twitter:title" content=")[^"]*(")',
                  lambda m: m.group(1) + BOOK_TITLE + ' | Ezz Library' + m.group(2), head, count=1)
    head = re.sub(r'(<meta name="twitter:description" content=")[^"]*(")',
                  lambda m: m.group(1) + BOOK_DESC + m.group(2), head, count=1)
    head = re.sub(r'(<meta property="og:url" content=")[^"]*(")',
                  lambda m: m.group(1) + 'https://ezz-library.pages.dev/books/' + m.group(2), head, count=1)
    head = re.sub(r'<link rel="canonical" href="[^"]*">',
                  '<link rel="canonical" href="https://ezz-library.pages.dev/books/">',
                  head, count=1)
    head = head.replace('../', '../')

    avail = sum(1 for s in srcs if s.get('status') == 'available')
    unver = len(srcs) - avail
    hero = """<!-- shell:hero -->
  <section class="hero">
    <div class="wrap hero-in">
      <span class="kicker">%s</span>
      <h1>الكتب المجانية</h1>
      <p class="h1en">Free Books</p>
      <p class="sub">مكتبات رقمية بتفتح كتبها مجانًا — إحنا بندلّك عليها، والكتاب بيتقرا من عندها</p>
      <p class="hero-suggest"><a class="btn btn-gold" href="../report.html">اقترح مصدرًا أو أبلغ عن رابط</a></p>
      <div class="stats">
        <div class="stat"><b>%d</b><span>مصادر موثّقة<em>documented sources</em></span></div>
        <div class="stat"><b>%d</b><span>لم نتحقق من شروطه<em>terms unverified</em></span></div>
      </div>
    </div>
  </section>
  <!-- /shell:hero -->
""" % (KICKER, len(srcs), unver)

    body = """
<div class="wrap fb-wrap">
  <div class="notice info">
    <b>المكتبة بتدل، مش بتنشر.</b> مفيش كتاب واحد من دول محمّل أو مستضاف على مكتبة عز.
    كل بطاقة بتفتح على الموقع الأصلي، والملف بيتحمّل من عنده. الحدود القانونية لكل مصدر
    مكتوبة بالنص من صفحته، وتاريخ التحقق جنبها — واللي مش مقروء مكتوب عليه «لم نتحقق»،
    مش متخمّن.
  </div>
%s
</div>
""" % ('\n'.join(card(s) for s in srcs))

    css = """<style>
.hero h1{color:var(--text-strong,#0A1A33)}
.hero .stat em{display:block;font-style:normal;font-size:.72em;color:var(--text-muted,#5b6b80)}
.fb-wrap{max-width:1000px;margin:0 auto;padding:1.2rem}
.fb-card{background:var(--bg-surface,#fff);border:1px solid var(--border,#dde3ec);border-radius:14px;padding:1rem 1.15rem;margin:1rem 0}
.fb-card h3{margin:0 0 .25rem;font-size:1.15rem}
.fb-card h3 a{color:var(--text-strong,#0A1A33);text-decoration:none}
.fb-en{margin:0 0 .6rem;color:var(--text-muted,#5b6b80);font-size:.85rem}
.fb-card p{margin:.4rem 0;line-height:1.8}
.fb-limits{background:rgba(138,91,0,.07);border-right:3px solid #8A5B00;padding:.5rem .7rem;border-radius:8px}
.fb-note{color:#8A5B00;font-weight:600}
.fb-meta{font-size:.82rem;color:var(--text-muted,#5b6b80);margin-top:.6rem;overflow-wrap:anywhere}
.fb-meta a,.fb-card p,.fb-card h3{overflow-wrap:anywhere}
.badge{font-size:.75rem;padding:.1rem .5rem;border-radius:999px;vertical-align:middle}
.badge.ok{background:rgba(20,110,70,.12);color:#146e46}
.badge.warn{background:rgba(138,91,0,.14);color:#8A5B00}

html[data-theme="dark"] .badge.ok{background:rgba(46,190,120,.18);color:#7EE2AC}
html[data-theme="dark"] .badge{color:#C3CEE0}
</style>
"""
    page = head + css + '</head>\n<body data-page="books">\n<a class="skip" href="#main">تخطي إلى المحتوى</a>\n' + header + hero + \
        '<main id="main">' + body + '</main>\n' + footer
    return page


def main(argv):
    root = [a for a in argv[1:] if not a.startswith('--')]
    root = root[0] if root else '.'
    check = '--check' in argv
    page = build(root)
    out = os.path.join(root, OUT)
    if check:
        old = read(out) if os.path.exists(out) else ''
        if old != page:
            print('FAIL  %s مش مطابق للمولّد' % OUT)
            return 1
        print('OK: %s مطابق' % OUT)
        return 0
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w', encoding='utf-8') as f:
        f.write(page)
    n = len(json.load(open(os.path.join(root, DATA), encoding='utf-8'))['sources'])
    print('wrote %s — %d مصدر · %.1f KB' % (OUT, n, len(page.encode('utf-8')) / 1024.0))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
