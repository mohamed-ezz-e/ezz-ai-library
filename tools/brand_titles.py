#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""اسم المكتبة الكامل في العنوان وفي og:site_name — كل صفحة، بنفس الحرف.

قرار main (٢ يناير ٢٠٢٧): «ezz-library» بتتلخبط في البحث مع مواقع ملفات تانية،
فالاسم المعتمد بقى **مكتبة عز للذكاء الاصطناعي**، والعنوان يبدأ بيه:

    مكتبة عز للذكاء الاصطناعي — <عنوان الصفحة>

الأداة بتشيل أي بادئة/لاحقة قديمة للاسم («| مكتبة عز» · «— مكتبة عز» ·
«| مكتبة عز للذكاء الاصطناعي») وبتحط الاسم الكامل في الأول، وبتضيف
`og:site_name` بالاسم الكامل لو مش موجود.

    python3 tools/brand_titles.py            # يكتب
    python3 tools/brand_titles.py --check    # يفشل لو فيه صفحة مش مطابقة
"""
import html
import io
import os
import re
import sys

FULL = 'مكتبة عز للذكاء الاصطناعي'
SKIP_DIRS = {'.git', '.github', 'docs', 'tests', 'tools', 'functions', 'node_modules',
             'vendor', 'fonts', 'img', 'og', 'brand', 'media', 'pagefind',
             'opps/assets', 'catalog/assets', '_public', '.wrangler'}
TITLE = re.compile(r'<title>(.*?)</title>', re.S | re.I)
SITE = re.compile(r'<meta\s+property="og:site_name"\s+content="[^"]*"\s*/?>', re.I)
OGT = re.compile(r'<meta\s+property="og:title"\s+content="[^"]*"\s*/?>', re.I)
# og:title / twitter:title اللي بيعكسوا عنوان الصفحة لازم يفضلوا عاكسينه
SHARE = re.compile(r'<meta\s+(?:property="og:title"|name="twitter:title")\s+content="([^"]*)"\s*/?>', re.I)

# بادئات/لواحق الاسم القديمة — الأطول الأول عشان ما تتقطعش
BRANDS = [
    'مكتبة عز للذكاء الاصطناعي',
    'مكتبة عز للذكاء الاصطناعى',
    'مكتبة عز',
    'Ezz Library',
    'ezz-library',
]
SEPS = [' — ', ' – ', ' | ', ' - ', ' · ', ': ', '، ']


def strip_brand(t):
    t = html.unescape(t).strip()
    changed = True
    while changed:
        changed = False
        for b in BRANDS:
            for sep in SEPS:
                for s in (b + sep, sep + b):
                    if t.startswith(s) or t.endswith(s):
                        t = t[len(s):] if t.startswith(s) else t[:-len(s)]
                        t = t.strip()
                        changed = True
        # فاصل زايد في الآخر/الأول
        for sep in SEPS:
            sep_s = sep.strip()
            if t.endswith(sep_s):
                t = t[:-len(sep_s)].strip()
            if t.startswith(sep_s):
                t = t[len(sep_s):].strip()
    return t


def build_title(old):
    rest = strip_brand(old)
    if not rest or rest == FULL:
        return FULL
    return '%s — %s' % (FULL, rest)


def process(path):
    text = io.open(path, encoding='utf-8').read()
    m = TITLE.search(text)
    if not m:
        return None, False
    old = m.group(1).strip()
    new_title = build_title(old)
    out = text
    if old != new_title:
        out = out[:m.start(1)] + html.escape(new_title, quote=False) + out[m.end(1):]
        # وسوم المشاركة اللي كانت بتعكس العنوان القديم تعكس الجديد (وإلا البوابة
        # `check_og_titles` هتشوف og:title بيساوي عنوان صفحة تانية)
    def share(mm):
        cur = html.unescape(mm.group(1)).strip()
        # الوسم بيعكس عنوان الصفحة؟ يبقى يعكس الجديد بنفس الصيغة
        if cur == old:
            fixed = new_title
        elif any(b in cur for b in BRANDS) and build_title(cur) != cur:
            fixed = build_title(cur)
        else:
            return mm.group(0)
        return mm.group(0).replace(mm.group(1), html.escape(fixed, quote=True))
    out = SHARE.sub(share, out)
    # og:site_name بالاسم الكامل — في كل صفحة
    if SITE.search(out):
        out = SITE.sub('<meta property="og:site_name" content="%s">' % FULL, out, count=1)
    else:
        ogt = OGT.search(out)
        if ogt:
            out = out[:ogt.end()] + '\n<meta property="og:site_name" content="%s">' % FULL + out[ogt.end():]
        elif '</head>' in out:
            out = out.replace('</head>', '<meta property="og:site_name" content="%s">\n</head>' % FULL, 1)
    return out, out != text


def main(argv):
    check = '--check' in argv
    root = '.'
    bad = wrote = total = 0
    for dp, dn, fn in os.walk(root):
        rel_dir = os.path.relpath(dp, root).replace(os.sep, '/')
        top = rel_dir.split('/')[0]
        if top in SKIP_DIRS or rel_dir in SKIP_DIRS:
            dn[:] = []
            continue
        dn[:] = [x for x in dn if x not in SKIP_DIRS]
        for f in sorted(fn):
            if not f.endswith('.html'):
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, root).replace(os.sep, '/')
            if rel in SKIP_DIRS:
                continue
            total += 1
            try:
                out, changed = process(p)
            except Exception as e:
                print('FAIL %-40s %s' % (rel, e))
                bad += 1
                continue
            if changed:
                if check:
                    print('FAIL %-46s العنوان مش بالاسم الكامل' % rel)
                    bad += 1
                else:
                    io.open(p, 'w', encoding='utf-8').write(out)
                    wrote += 1
    if check:
        print('brand: %d صفحة · %d مش مطابقة' % (total, bad))
        return 1 if bad else 0
    print('brand: %d صفحة · %d اتكتب لها الاسم الكامل' % (total, wrote))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
