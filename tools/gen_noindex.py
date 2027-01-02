#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""`noindex` للصفحات الوظيفية — من قائمة واحدة، مش تعديل بإيد على كل صفحة.

الصفحات الوظيفية (نتائج بحث · مفضلة · أخطاء · تفويض · مسودة محلية) مالها
schema ولا فهرسة: بتاخد `noindex` وتخرج من الـsitemap. `gen_sitemap.py` أصلاً
بيسقط أي صفحة فيها `noindex`، فالوسم هنا كفاية.

الوسم بيتحط بعد `<meta name="description">` (أو بعد `<meta charset>` لو مفيش
وصف)، وبيتستبدل لو موجود — فالتشغيل متكرر بلا تكرار.

    python3 tools/gen_noindex.py            # يكتب
    python3 tools/gen_noindex.py --check    # يفشل لو صفحة وظيفية بلا noindex
"""
import io
import os
import re
import sys

# المسار -> القيمة. follow للصفحات اللي محتاجة الزاحف يمشي في لينكاتها،
# وnofollow للصفحات اللي مالهاش لينكات مفيدة (تفويض · مسودة محلية).
PAGES = {
    'search.html': 'noindex,follow',
    'search-all.html': 'noindex,follow',
    'search-advanced.html': 'noindex,follow',
    'catalog/search.html': 'noindex,follow',
    'laws/search.html': 'noindex,follow',
    'favorites.html': 'noindex,follow',
    '404.html': 'noindex,follow',
    'offline.html': 'noindex,follow',
    'oauth/index.html': 'noindex,nofollow',
    'edu/admin/index.html': 'noindex,nofollow',
}

META_RE = re.compile(r'<meta[^>]+name=["\']robots["\'][^>]*>', re.I)
DESC_RE = re.compile(r'<meta name="description"[^>]*>', re.I)
CHARSET_RE = re.compile(r'<meta charset="[^"]*">', re.I)


def ensure(text, value):
    tag = '<meta name="robots" content="%s">' % value
    m = META_RE.search(text)
    if m:
        if m.group(0) == tag:
            return None
        return text[:m.start()] + tag + text[m.end():]
    anchor = DESC_RE.search(text) or CHARSET_RE.search(text)
    if not anchor:
        return None
    return text[:anchor.end()] + '\n' + tag + text[anchor.end():]


ADMIN = ['opps/admin/index.html']


def main(argv):
    root = '.'
    args = [a for a in argv[1:] if not a.startswith('-')]
    if args:
        root = args[0]
    check = '--check' in argv
    changed = ok = missing = 0
    for rel, value in PAGES.items():
        path = os.path.join(root, rel)
        if not os.path.exists(path):
            missing += 1
            print('  ? %-32s مش موجودة' % rel)
            continue
        text = io.open(path, encoding='utf-8').read()
        new = ensure(text, value)
        if new is None:
            if META_RE.search(text) and META_RE.search(text).group(0) == '<meta name="robots" content="%s">' % value:
                ok += 1
            else:
                missing += 1
                print('  ✗ %-32s مفيش مكان للوسم (لا description ولا charset)' % rel)
            continue
        changed += 1
        if check:
            print('  ✗ %-32s محتاجة %s' % (rel, value))
        else:
            io.open(path, 'w', encoding='utf-8').write(new)
    if check:
        print('noindex: %d صفحة محتاجة · %d سليمة · %d متعذّرة' % (changed, ok, missing))
        return 1 if changed or missing else 0
    print('noindex: %d صفحة اتظبطت · %d سليمة · %d متعذّرة' % (changed, ok, missing))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
