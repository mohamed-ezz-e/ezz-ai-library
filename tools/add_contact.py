#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Put the library's public contact email in the footer of every page.

القرار (٢٧ ديسمبر ٢٠٢٦): بريد المكتبة ezz.ailibrary@gmail.com ظاهر للجميع.

- العنوان مكتوب بحروف HTML entities، فالمتصفح بيعرضه عادي لكن برامج جمع
  العناوين بتقرا كيانات مش بريد صريح. من غير جافاسكريبت: اللي مانع السكريبت
  برضه بيشوف العنوان ويضغط عليه.
- الإدخال idempotent: صفحة فيها البريد بالفعل ما بتتلمسش.

    python3 tools/add_contact.py .            # كل صفحات *.html
    python3 tools/add_contact.py . --check    # exit 1 لو صفحة ناقصها
"""
import io
import os
import re
import sys

EMAIL = 'ezz.ailibrary@gmail.com'
ENC = '&#101;zz&#46;ailibrary&#64;gmail&#46;com'
MARK = 'class="ct-mail"'
BLOCK = ('<p class="ct-mail"><span>تواصل مع المكتبة: </span>'
         '<a href="mailto:%s">%s</a></p>' % (ENC, ENC))
SKIP_DIRS = ('.git', 'node_modules', 'pagefind', 'tools', 'tests')


def pages(root='.'):
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            if f.endswith('.html'):
                yield os.path.join(base, f)


def main(root='.', check=False):
    missing, touched = [], 0
    for path in pages(root):
        html = io.open(path, encoding='utf-8').read()
        if MARK in html or EMAIL in html:
            continue
        if os.path.basename(path).startswith('google') or '/data/' in path.replace(os.sep, '/'):
            continue  # ملفات تحقق جوجل وملفات المصدر مش صفحات موقع
        if '</footer>' in html:
            html = html.replace('</footer>', BLOCK + '\n</footer>', 1)
        elif '</body>' in html:
            # صفحة من غير فوتر: البريد يتحط آخر الصفحة قبل إغلاق body
            html = html.replace('</body>', '<div class="wrap">' + BLOCK + '</div>\n</body>', 1)
        else:
            missing.append(path)
            continue
        if check:
            continue
        io.open(path, 'w', encoding='utf-8').write(html)
        touched += 1
    if check:
        if missing:
            print('add_contact: %d صفحة ناقصها البريد' % len(missing))
            for p in missing[:10]:
                print('  ' + p)
            return 1
        print('add_contact: كل الصفحات فيها بريد التواصل')
        return 0
    print('add_contact: %d صفحة اتضاف لها البريد' % touched)
    return 0


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    sys.exit(main(args[0] if args else '.', '--check' in sys.argv))
