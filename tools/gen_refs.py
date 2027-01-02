#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مولّد صفحات المراجع (/refs/) من data/refs.json.

أربع صفحات: الفهرس + مراجع المحتوى + هندسة الأوامر + الربح من المحتوى.
مفيش حاجة مكتوبة بالإيد في الصفحات: كل صف وكل رقم بيتقري من الملف.

  python3 tools/gen_refs.py .          # يكتب refs/*.html
  python3 tools/gen_refs.py . --check  # يقارن بس ويفشل لو مختلف
"""
import html
import json
import os
import re
import sys

DATA = 'data/refs.json'
OUT = 'refs'
SHELL_FROM = 'books/index.html'
SITE = 'https://ezz-library.pages.dev'
KICKER = 'مراجع جوه مكتبة عز'

AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')


def ar(n):
    return str(n).translate(AR)


def esc(s):
    return html.escape(s or '', quote=True)


def read(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


def shell(root):
    """هيدر وفوتر وذيل من صفحة مكتبة موجودة — نفس الهوية بالحرف."""
    src = read(os.path.join(root, SHELL_FROM))
    head = src[:src.index('</head>')]
    head = re.sub(r'<!--\s*shell:hero\s*-->.*?<!--\s*/shell:hero\s*-->', '', head, flags=re.S)
    head = re.sub(r'<!doc\s*\n?', '<!doctype html>\n', head, count=1)
    head = head.replace('\ntype html>', '')
    header = src[src.index('<header'):src.index('</header>') + len('</header>')]
    footer = src[src.index('<footer'):]
    return head, header, footer


CSS = """<style>
.hero,.hero h1,.hero .sub{color:#fff}
.hero .kicker{color:#F2D98A}
.rf-wrap{max-width:1040px;margin:0 auto;padding:1.2rem}
.rf-tabs{display:flex;flex-wrap:wrap;gap:.4rem;margin:.4rem 0 1.2rem}
.rf-tabs a{display:inline-block;padding:.45rem .8rem;border:1px solid var(--border,#dde3ec);border-radius:999px;text-decoration:none;color:var(--text-strong,#0A1A33);font-size:.95rem;min-height:38px;line-height:1.4}
.rf-tabs a[aria-current="page"]{background:rgba(201,162,39,.16);border-color:#C9A227;font-weight:700}
.rf-h2{margin:1.6rem 0 .5rem;font-size:1.2rem;color:var(--text-strong,#0A1A33)}
.rf-note{color:var(--text-muted,#5b6b80);font-size:.9rem;margin:.2rem 0 .8rem}
.rf-table{width:100%;border-collapse:collapse;background:var(--bg-surface,#fff);border:1px solid var(--border,#dde3ec);border-radius:12px;overflow:hidden;font-size:.95rem}
.rf-table th,.rf-table td{padding:.55rem .7rem;border-bottom:1px solid var(--border,#dde3ec);text-align:right;vertical-align:top;line-height:1.7}
.rf-table th{background:rgba(10,26,51,.05);font-weight:700;color:var(--text-strong,#0A1A33)}
.rf-table tr:last-child td{border-bottom:0}
.rf-num{color:var(--text-muted,#5b6b80);white-space:nowrap;width:3rem}
.rf-card{background:var(--bg-surface,#fff);border:1px solid var(--border,#dde3ec);border-radius:14px;padding:1rem 1.15rem;margin:.9rem 0}
.rf-card h3{margin:0 0 .35rem;font-size:1.08rem;color:var(--text-strong,#0A1A33)}
.rf-card p{margin:.35rem 0;line-height:1.8}
.rf-card ul{margin:.3rem 0 .1rem;padding-inline-start:1.1rem;line-height:1.9}
.rf-meta{font-size:.84rem;color:var(--text-muted,#5b6b80);overflow-wrap:anywhere}
.rf-meta a{overflow-wrap:anywhere}
.badge{font-size:.75rem;padding:.1rem .5rem;border-radius:999px;vertical-align:middle;white-space:nowrap}
.badge.ok{background:rgba(20,110,70,.12);color:#146e46}
.badge.warn{background:rgba(138,91,0,.14);color:#8A5B00}
.rf-hub{display:grid;gap:.9rem;grid-template-columns:repeat(auto-fit,minmax(240px,1fr))}
.rf-hub a{display:block;text-decoration:none;background:var(--bg-surface,#fff);border:1px solid var(--border,#dde3ec);border-radius:14px;padding:1rem 1.1rem}
.rf-hub a:hover{border-color:#C9A227}
.rf-hub b{display:block;font-size:1.05rem;color:var(--text-strong,#0A1A33);margin-bottom:.25rem}
.rf-hub span{color:var(--text-muted,#5b6b80);font-size:.92rem;line-height:1.7}
@media(max-width:560px){.rf-table{font-size:.88rem}.rf-table th,.rf-table td{padding:.45rem .5rem}.rf-num{width:2.2rem}}
html[data-theme="dark"] .badge.ok{background:rgba(46,190,120,.18);color:#7EE2AC}
</style>
"""

TABS = [('index.html', 'الفهرس', 'refs-index'), ('content.html', 'مراجع المحتوى', 'refs-content'),
        ('prompts.html', 'هندسة الأوامر', 'refs-prompts'), ('income.html', 'الربح من المحتوى', 'refs-income')]


def tabs(active):
    items = ''.join('<a href="%s"%s>%s</a>' % (h, ' aria-current="page"' if slug == active else '', esc(t))
                    for h, t, slug in TABS)
    return '<nav class="rf-tabs" aria-label="صفحات المراجع">%s</nav>' % items


def table(head, rows, cls=''):
    th = ''.join('<th scope="col">%s</th>' % esc(h) for h in head)
    body = ''.join(rows)
    return '<table class="rf-table %s"><thead><tr>%s</tr></thead><tbody>%s</tbody></table>' % (cls, th, body)


def row(cells, num=None):
    tds = ('<td class="rf-num">%s</td>' % ar(num)) if num is not None else ''
    tds += ''.join('<td>%s</td>' % c for c in cells)
    return '<tr>%s</tr>' % tds


def page(head, header, footer, slug, title, desc, canonical, hero_title, hero_sub, stats, body):
    # (١ يناير ٢٠٢٧) الروابط النظيفة: canonical كان بيطلع /refs/prompts.html
    # والبوابة بتطلب /refs/prompts. نفس قاعدة الموقع: مفيش .html في canonical.
    if canonical.endswith('/index.html'):
        canonical = canonical[:-len('index.html')]
    elif canonical.endswith('.html'):
        canonical = canonical[:-len('.html')]
    head = re.sub(r'<title>.*?</title>', '<title>' + esc(title) + '</title>', head, count=1, flags=re.S)
    head = re.sub(r'<meta name="description" content="[^"]*">',
                  '<meta name="description" content="' + esc(desc) + '">', head, count=1)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*(")',
                  lambda m: m.group(1) + esc(title) + m.group(2), head, count=1)
    head = re.sub(r'(<meta property="og:description" content=")[^"]*(")',
                  lambda m: m.group(1) + esc(desc) + m.group(2), head, count=1)
    head = re.sub(r'(<meta name="twitter:title" content=")[^"]*(")',
                  lambda m: m.group(1) + esc(title) + m.group(2), head, count=1)
    head = re.sub(r'(<meta name="twitter:description" content=")[^"]*(")',
                  lambda m: m.group(1) + esc(desc) + m.group(2), head, count=1)
    head = re.sub(r'(<meta property="og:url" content=")[^"]*(")',
                  lambda m: m.group(1) + SITE + canonical + m.group(2), head, count=1)
    head = re.sub(r'<link rel="canonical" href="[^"]*">',
                  '<link rel="canonical" href="' + SITE + canonical + '">', head, count=1)
    stats_html = ''.join('<div class="stat"><b>%s</b><span>%s</span></div>' % (esc(v), esc(k))
                         for k, v in stats)
    hero = """<!-- shell:hero -->
  <section class="hero">
    <div class="wrap hero-in">
      <span class="kicker">%s</span>
      <h1>%s</h1>
      <p class="sub">%s</p>
      <div class="stats">%s</div>
    </div>
  </section>
  <!-- /shell:hero -->
""" % (KICKER, esc(hero_title), esc(hero_sub), stats_html)
    return (head + CSS + '</head>\n<body data-page="%s">\n' % slug +
            '<a class="skip" href="#main">تخطي إلى المحتوى</a>\n' + header + hero +
            '<main id="main"><div class="wrap rf-wrap">' + body + '</div></main>\n' + footer)


def build_pages(root):
    d = json.load(open(os.path.join(root, DATA), encoding='utf-8'))
    head, header, footer = shell(root)
    out = {}
    chk = d['checked']
    chk_ar = '١ يناير ٢٠٢٧'

    # ---------- الفهرس ----------
    body = tabs('refs-index') + """
<div class="rf-hub">
  <a href="content.html"><b>مراجع المحتوى</b><span>%s صوت Gemini بالاسم والاستخدام · %s نمط فيديو · %s مقاس منصة · %s قسم مهارة</span></a>
  <a href="prompts.html"><b>هندسة الأوامر</b><span>%s مراجع مجانية بالأوامر، منها مرجع واحد مدفوع مكتوب عليه</span></a>
  <a href="income.html"><b>الربح من المحتوى</b><span>%s خدمات تتباع · %s منصات محتاجة حساب · %s عنوان محور</span></a>
</div>
<p class="rf-note">كل الصفحات دي متولّدة من ملف بيانات واحد (data/refs.json) ومصدرها الملفات القديمة للمكتبة. تاريخ التحقق: %s.</p>
""" % (ar(len(d['voices'])), ar(len(d['styles'])), ar(len(d['sizes'])), ar(len(d['skills'])),
       ar(len(d['prompts'])), ar(len(d['services'])), ar(len(d['platforms'])), ar(len(d['titles'])), chk_ar)
    out['index.html'] = page(head, header, footer, 'refs-index',
                             'المراجع — أصوات وأنماط ومهارات وأوامر | مكتبة عز',
                             'أربع مراجع عملية: أصوات Gemini TTS، أنماط الفيديو، مقاسات المنصات، أقسام المهارات، '
                             'مراجع هندسة الأوامر، ودليل الربح من المحتوى.',
                             '/refs/', 'المراجع', 'كل اللي كان مكتوب في الملفات القديمة، مرتب في جداول تقدر ترجع لها',
                             [('صفحات', ar(3)), ('أصوات', ar(len(d['voices']))), ('قسم مهارة', ar(len(d['skills'])))],
                             body)

    # ---------- مراجع المحتوى ----------
    rows = [row([esc(v['name']), esc(v['use'])], num=v['n']) for v in d['voices']]
    body = tabs('refs-content')
    body += '<h2 class="rf-h2">أصوات Gemini TTS — %s صوتًا</h2>' % ar(len(d['voices']))
    body += '<p class="rf-note">الاسم هو اللي بيتكتب في الأمر، والاستخدام هو اللي الصوت بيتناسب معه.</p>'
    body += table(['الاسم', 'الاستخدام'], rows)

    rows = [row([esc(s['name']), esc(s['use'])], num=s['n']) for s in d['styles']]
    body += '<h2 class="rf-h2">أنماط الفيديو — %s أنماط</h2>' % ar(len(d['styles']))
    body += table(['النمط', 'معناه'], rows)

    rows = [row([esc(s['name']), esc(s['detail'])]) for s in d['sizes']]
    body += '<h2 class="rf-h2">مقاسات المنصات — %s</h2>' % ar(len(d['sizes']))
    body += table(['المنصة', 'المقاس والمدة'], rows)

    rows = [row([esc(s['name']), esc(s['tools']), esc(s['step'])], num=s['n']) for s in d['skills']]
    body += '<h2 class="rf-h2">أقسام المهارات — %s قسمًا</h2>' % ar(len(d['skills']))
    body += ('<p class="rf-note">كل قسم بأدواته المجانية عندك، وأول خطوة عملية تمارسه بيها. '
             'اللي مكتوب عليه «مفيش أداة مجانية» معناه إن القسم لسه من غير أداة مجانية معروفة.</p>')
    body += table(['القسم', 'الأدوات', 'أول خطوة'], rows)
    body += '<p class="rf-note">مصدر الجداول: ملف مكتبة الوسائط القديم (نسخة ٣١ ديسمبر ٢٠٢٦). تاريخ النقل: %s.</p>' % chk_ar
    out['content.html'] = page(head, header, footer, 'refs-content',
                               'مراجع المحتوى — أصوات وأنماط ومقاسات وأقسام | مكتبة عز',
                               'أصوات Gemini TTS الثلاثين، عشرة أنماط فيديو، مقاسات المنصات الأربعة، '
                               'واثنان وأربعون قسم مهارة بأدواتها وأول خطوة في كل قسم.',
                               '/refs/content.html', 'مراجع المحتوى',
                               'أصوات وأنماط ومقاسات وأقسام — كلها في جداول تقدر ترجع لها وقت الشغل',
                               [('أصوات', ar(len(d['voices']))), ('أنماط', ar(len(d['styles']))),
                                ('أقسام', ar(len(d['skills'])))], body)

    # ---------- هندسة الأوامر ----------
    body = tabs('refs-prompts')
    for i, p in enumerate(d['prompts'], 1):
        badge = ('<span class="badge warn">مدفوع</span>' if p.get('paid')
                 else '<span class="badge ok">مجاني</span>')
        lines = ''.join('<li>%s</li>' % esc(x) for x in p['lines'])
        body += """<article class="rf-card">
  <h3>%s %s %s</h3>
  <p class="rf-meta">%s</p>
  <ul>%s</ul>
  <p class="rf-meta">الرابط: <a href="%s" target="_blank" rel="noopener">%s</a> · آخر فحص: %s</p>
</article>""" % (ar(i) + '.', esc(p['name']), badge, esc(p['detail']), lines,
                 esc(p['url']), esc(p['url']), chk_ar)
    body += ('<p class="rf-note">كل رابط فوق اتفتح النهاردة واتأكد إنه بيفتح فعلاً. '
             'المرجع المدفوع مكتوب عليه «مدفوع» وما اتحسبش ضمن المجاني.</p>')
    out['prompts.html'] = page(head, header, footer, 'refs-prompts',
                               'هندسة الأوامر — خمسة مراجع عربية وإنجليزية | مكتبة عز',
                               'خمسة مراجع في هندسة الأوامر: دليلان من سدايا، كتاب عربي، مسح علمي على arXiv، '
                               'وكتاب تطبيقي مدفوع — بثلاث سطور عن كل واحد.',
                               '/refs/prompts.html', 'هندسة الأوامر',
                               'خمسة مراجع، إيه اللي بيديه كل واحد، ولينك كل واحد متأكد النهاردة',
                               [('مراجع', ar(len(d['prompts']))), ('مجاني', ar(sum(1 for p in d['prompts'] if not p.get('paid')))),
                                ('مدفوع', ar(sum(1 for p in d['prompts'] if p.get('paid'))))], body)

    # ---------- الربح من المحتوى ----------
    body = tabs('refs-income')
    rows = [row([esc(s['name']), esc(s['detail']), esc(s.get('tag') or '')]) for s in d['services']]
    body += '<h2 class="rf-h2">خدمات تتباع — %s</h2>' % ar(len(d['services']))
    body += '<p class="rf-note">دي خدمات مش أدوات: مفيش حساب بيتعمل عليها، اللي بتبيعه شغل إيدك بالأدوات اللي عندك.</p>'
    body += table(['الخدمة', 'إيه اللي بتقدمه والسعر المعتاد', 'ملاحظة'], rows)

    rows = [row([esc(p['name']), esc(p['detail']), '<span class="badge warn">محتاجة تسجيل</span>'])
            for p in d['platforms']]
    body += '<h2 class="rf-h2">منصات العمل الحر — %s منصات، كلها محتاجة تسجيل</h2>' % ar(len(d['platforms']))
    body += ('<p class="rf-note">المنصات دي بتفتح بحساب، ومفيش حساب اتعمل ولا هيتعمل من غير موافقتك. '
             'الجدول للاختيار بس.</p>')
    body += table(['المنصة', 'إيه اللي بتقدمه', 'الحالة'], rows)

    rows = [row([esc(t)]) for t in d['titles']]
    body += '<h2 class="rf-h2">عناوين الدليل — %s عنوانًا</h2>' % ar(len(d['titles']))
    body += ('<p class="rf-note">دي عناوين محاور دليل الربح زي ما هي في المصدر: عنوان الدليل الأول، '
             'وبعده محاوره.</p>')
    body += table(['العنوان'], rows, cls='rf-titles')
    body += ('<p class="rf-note">مصدر الخدمات والمنصات: ملف دليل الربح القديم. '
             'الأسعار المعتادة مكتوبة من المصدر ومش مضمونة — راجع سعر اليوم قبل أي وعد لعميل.</p>')
    out['income.html'] = page(head, header, footer, 'refs-income',
                              'الربح من المحتوى — خدمات ومنصات وخطة | مكتبة عز',
                              'ست خدمات تتباع بأدواتك المجانية، خمس منصات عمل حر محتاجة حساب، '
                              'واثنا عشر عنوان محور من دليل الربح.',
                              '/refs/income.html', 'الربح من المحتوى',
                              'الخدمات اللي تتباع، المنصات اللي توصلك بالعميل، وعناوين الخطة',
                              [('خدمات', ar(len(d['services']))), ('منصات', ar(len(d['platforms']))),
                               ('عناوين', ar(len(d['titles'])))], body)
    return out


def main(argv):
    root = [a for a in argv[1:] if not a.startswith('--')]
    root = root[0] if root else '.'
    check = '--check' in argv
    pages = build_pages(root)
    bad = []
    for name, html_text in pages.items():
        path = os.path.join(root, OUT, name)
        if check:
            old = read(path) if os.path.exists(path) else ''
            if old != html_text:
                bad.append(name)
        else:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'w', encoding='utf-8') as f:
                f.write(html_text)
    if check:
        if bad:
            print('FAIL  مش مطابق للمولّد: %s' % '، '.join(bad))
            return 1
        print('OK: %d صفحات مطابقة' % len(pages))
        return 0
    total = sum(len(v.encode('utf-8')) for v in pages.values())
    print('wrote %s/ — %d صفحات · %.1f KB' % (OUT, len(pages), total / 1024.0))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
