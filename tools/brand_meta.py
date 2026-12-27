#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""صورة المكتبة الرسمية في الميتا: og:image + شعار الـOrganization في JSON-LD.

اللوجو المعتمد (٢٧/١٢/٢٠٢٦) اتولّد منه `og-image.png` (1200×630) و`logo-512.png`،
والهيدر والـfavicon بياخدوا `logo.svg` نفسه. السكربت ده بيمشي على كل الصفحات
ويضيف/يصلّح الوسمين، ومن غير تكرار: الصفحة اللي فيها الوسم بالقيمة الصح ما بتتلمسش.

    python3 tools/brand_meta.py            # كل *.html
    python3 tools/brand_meta.py --check    # exit 1 لو صفحة ناقصة
"""
import io
import os
import re
import sys

BASE = 'https://ezz-library.pages.dev'
OG = BASE + '/og-image.png'
LOGO = BASE + '/logo-512.png'
SKIP_DIRS = ('.git', 'node_modules', 'pagefind', 'data', 'tools', 'tests')


def pages(root='.'):
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            if f.endswith('.html'):
                yield os.path.join(base, f)


def main(argv):
    check = '--check' in argv
    missing, touched = [], 0
    for path in sorted(pages('.')):
        if os.path.basename(path).startswith('google'):
            continue
        h = io.open(path, encoding='utf-8').read()
        new = h
        if 'property="og:image"' not in new:
            tag = ('<meta property="og:image" content="%s">\n'
                   '<meta property="og:image:width" content="1200">\n'
                   '<meta property="og:image:height" content="630">\n'
                   '<meta name="twitter:card" content="summary_large_image">\n' % OG)
            i = new.find('</head>')
            if i != -1:
                new = new[:i] + tag + new[i:]
        new = re.sub(r'"logo":"[^"]*"', '"logo":"%s"' % LOGO, new)
        if new != h:
            missing.append(path)
            if not check:
                io.open(path, 'w', encoding='utf-8').write(new)
                touched += 1
    if check:
        print('%d صفحة ناقصها brand meta' % len(missing))
        for p in missing[:10]:
            print('  ' + p)
        return 1 if missing else 0
    print('brand meta على %d صفحة' % touched)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
