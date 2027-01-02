#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني `/sections` — فهرس واحد بينادي صفحات الأقسام الـ٢٦ الموجودة.

main طلب (٣١ ديسمبر ٢٠٢٦): صفحة فهرس واحدة بدل ٢٦ بندًا في الشريط العلوي، **بس**
كل قسم يفضل ليه صفحته بلينك مباشر (`/catalog/s/<slug>`) عشان يتشارك ويتفهرس لوحده.

الصفحة بتاخد الهيكل (head · شريط التنقل · التذييل · السكربتات) من صفحة منشورة
موجودة (`numbers.html`)، وبيتغيّر العنوان والوصف والـcanonical والمحتوى. السبب:
نسخ الهيكل بالإيد بيخلّيه يتقادم مع أول تعديل في الشريط، وده اللي بيحصل في
مولّدات تانية ومكتوب عندها تحذير.

    python3 tools/gen_sections_index.py .            # اكتب sections.html
    python3 tools/gen_sections_index.py . --check    # فشل لو الصفحة قديمة
"""
import io
import json
import os
import re
import sys

OUT = 'sections.html'
SHELL = 'numbers.html'
SITE = 'https://ezz-library.pages.dev'
AR = '٠١٢٣٤٥٦٧٨٩'


def ar(n):
    return ''.join(AR[int(c)] if c.isdigit() else c for c in str(n))


def esc(s):
    return (s or '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def card(sec):
    slug = sec.get('slug') or ''
    count = sec.get('count') or 0
    verified = sec.get('verified') or 0
    # (٣١ ديسمبر، main) الأرقام مفصولة على تصنيف الدليل مش على التير:
    # عدد السجلات الأول، وبعده «موثّق بالدليل» و«بانتظار التوثيق».
    meta = ['%s سجل' % ar(count)]
    if verified:
        meta.append('%s موثّق بالدليل' % ar(verified))
    if sec.get('no_evidence'):
        meta.append('%s بانتظار التوثيق' % ar(sec.get('no_evidence')))
    if sec.get('shallow'):
        meta.append('%s دليل شكلي' % ar(sec.get('shallow')))
    return ('<a class="secx-card" href="/catalog/s/{slug}">'
            '<span class="secx-n">{n}</span>'
            '<strong>{title}</strong>'
            '<span class="secx-desc">{desc}</span>'
            '<span class="secx-meta">{meta}</span>'
            '<span class="secx-go">افتح القسم ←</span></a>').format(
        slug=esc(slug), n=ar(sec.get('n') or 0), title=esc(sec.get('title')),
        desc=esc(sec.get('desc')), meta=' · '.join(meta))


STYLE = '''<style>
.secx-wrap{max-width:1000px;margin:0 auto;padding:28px 16px 60px}
.secx-wrap h1{font-size:27px;margin:0 0 8px;color:var(--text-strong)}
.secx-intro{color:var(--text-muted);line-height:1.9;margin:0 0 22px;max-width:70ch}
.secx-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:14px}
.secx-card{display:flex;flex-direction:column;gap:6px;background:var(--bg-surface);border:1px solid #E3E8EF;border-radius:16px;padding:16px 18px;text-decoration:none;color:inherit;box-shadow:0 6px 20px rgba(10,26,51,.05)}
.secx-card:hover{border-color:var(--text-gold)}
.secx-n{font-size:12.5px;color:var(--text-gold);font-weight:700}
.secx-card strong{font-size:17px;color:var(--text-strong);line-height:1.5}
.secx-desc{font-size:13.5px;color:var(--text-sec-desc);line-height:1.8}
.secx-meta{font-size:12.5px;color:var(--text-muted);margin-top:auto}
.secx-go{font-size:13.5px;color:var(--text-gold);font-weight:700;margin-top:6px}
/* (١ يناير ٢٠٢٧) التوكين الليلي جوه المولّد نفسه. قبل كده كان الهيكس الخام
   #3A4A66 هو اللي في المولّد، والإصلاح اليدوي في 55c549f كان على المخرج بس —
   فأول تشغيل للـchain رجّع الهيكس ومسح قاعدة الليلي، والبوابتين (الهيكس
   وقواعد الليلي) رجعوا حمر. الإصلاح لازم يكون في المولّد، مش في الصفحة. */
html[data-theme="dark"] .secx-desc{color:var(--text-on-dark-muted-2)}
</style>'''


def build(root='.'):
    # (٣١ ديسمبر) الأرقام من العرض المولّد (catalog/data/catalog.json) مش من
    # canonical: تصنيف الدليل (verified/shallow/no_evidence) بيتحسب في gen_views،
    # وcanonical لسه شايل تير قديم كان بيطبع «متحقق» مضخوم على الصفحة دي.
    cat = json.load(io.open(os.path.join(root, 'catalog/data/catalog.json'), encoding='utf-8'))
    secs = cat.get('sections') or []
    total = sum(s.get('count') or 0 for s in secs)
    shell = io.open(os.path.join(root, SHELL), encoding='utf-8').read()
    # الصفحة المانحة بتيجي من الـchain بعد `version_assets`، يعني لينكاتها شايلة
    # `?v=<hash>`. لو نسخناها كده، أول تشغيل في الـchain (قبل version_assets)
    # بيطلع ناتج مختلف عن التاني → بوابة الـidempotency بتحمرّ. بنشيل النسخة هنا
    # وسايبين `version_assets` يحطها زي ما بيعمل في كل صفحة.
    shell = re.sub(r'(\?v=[0-9a-f]{6,})', '', shell)

    body = ('<main class="secx-wrap" id="main">'
            '<h1>كل أقسام المكتبة</h1>'
            '<p class="secx-intro">%s قسمًا، كل واحد بصفحته المستقلة اللي تقدر تفتحها '
            'وتشاركها لوحدها. المجموع %s سجلًا. الأقسام الـ١٣ اللي لها مكتبة كاملة '
            'موجودة كمان في شريط التنقل فوق.</p>'
            '<div class="secx-grid">%s</div></main>') % (
        ar(len(secs)), ar(total), ''.join(card(s) for s in secs))

    title = 'كل أقسام المكتبة — مكتبة عز للذكاء الاصطناعي'
    desc = ('فهرس الأقسام الـ%s في مكتبة عز: %s سجلًا موزّعين على الذكاء الاصطناعي '
            'والبرمجة والتعليم والصحة والقانون والبيئة وغيرها، كل قسم بصفحته.') % (
        ar(len(secs)), ar(total))

    out = shell
    out = re.sub(r'<title>.*?</title>', '<title>%s</title>' % esc(title), out, count=1, flags=re.S)
    out = re.sub(r'<meta name="description" content="[^"]*">',
                 '<meta name="description" content="%s">' % esc(desc), out, count=1)
    # وسوم المشاركة بتيجي من الصفحة المانحة كمان: أول تشغيل طلّع og:title بتاع
    # numbers.html على sections.html، وبوابة `check_og_titles` مسكتها.
    out = re.sub(r'<meta property="og:title" content="[^"]*">',
                 '<meta property="og:title" content="%s">' % esc(title), out, count=1)
    out = re.sub(r'<meta property="og:description" content="[^"]*">',
                 '<meta property="og:description" content="%s">' % esc(desc), out, count=1)
    out = re.sub(r'<meta name="twitter:title" content="[^"]*">',
                 '<meta name="twitter:title" content="%s">' % esc(title), out, count=1)
    out = re.sub(r'<meta name="twitter:description" content="[^"]*">',
                 '<meta name="twitter:description" content="%s">' % esc(desc), out, count=1)
    out = re.sub(r'<link rel="canonical" href="[^"]*">',
                 '<link rel="canonical" href="%s/sections">' % SITE, out, count=1)
    out = re.sub(r'<body([^>]*)>', lambda m: '<body%s>' % re.sub(r'data-page="[^"]*"', 'data-page="sections"', m.group(1)), out, count=1)
    out = re.sub(r'<main.*?</main>', body, out, count=1, flags=re.S)
    out = out.replace('</head>', STYLE + '\n</head>', 1)
    return out


def main(argv):
    root = '.'
    for a in argv[1:]:
        if not a.startswith('-'):
            root = a
    new = build(root)
    path = os.path.join(root, OUT)
    old = io.open(path, encoding='utf-8').read() if os.path.exists(path) else ''
    if '--check' in argv:
        if new != old:
            print('FAIL sections.html مش مطابق للمولّد — شغّل: python3 tools/gen_sections_index.py .')
            return 1
        print('PASS sections.html مطابق للفهرس')
        return 0
    io.open(path, 'w', encoding='utf-8').write(new)
    n = new.count('class="secx-card"')
    print('wrote %s — %d قسم' % (OUT, n))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
