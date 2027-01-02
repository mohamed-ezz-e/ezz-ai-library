#!/usr/bin/env python3
"""بوابة قشرة صفحات السجلات.

ليه (٣١ ديسمبر ٢٠٢٦): `record_page_generator.py` بيولّد `/r/*.html` من
`data/canonical.json` بقالب من غير القشرة — لا CSP ولا og:image ولا brand3
ولا i18n ولا ezzbot. الـ`chain.py` بيلحق يضيفهم بعد المولّد، لكن
`prepare_publish.sh` (اللي بيشتغل وقت النشر) كان بيشغّل المولّد وبس — فالملفات
اللي بتنشر كانت نسخة المولّد، وشغل الطبقات كل تشغيل كان بيترمى.

البوابة دي بتقيس المخرج اللي هيطلع للناس: كل صفحة سجل لازم يكون فيها
الخمسة. أي واحدة ناقصة = FAIL، مش تحذير.
"""
import glob
import os
import sys

REQUIRED = {
    'brand3.css': 'brand3.css',
    'i18n.js': 'i18n.js',
    'ezzbot.js': 'ezzbot.js',
    'Content-Security-Policy': 'http-equiv="Content-Security-Policy"',
    'og:image': 'property="og:image"',
}

def main(argv):
    root = argv[1] if len(argv) > 1 else '.'
    files = sorted(glob.glob(os.path.join(root, 'r', '*.html')))
    if not files:
        print('FAIL: مفيش صفحات سجلات في %s' % os.path.join(root, 'r'))
        return 1
    missing = {}
    for path in files:
        with open(path, encoding='utf-8') as fh:
            html = fh.read()
        gone = [name for name, needle in REQUIRED.items() if needle not in html]
        if gone:
            missing[path] = gone
    if missing:
        print('FAIL: %d من %d صفحة سجل ناقصة القشرة' % (len(missing), len(files)))
        for path, gone in list(missing.items())[:5]:
            print('  %s -> ناقص: %s' % (path, ' · '.join(gone)))
        return 1
    print('OK: %d صفحة سجل كلها فيها القشرة (brand3 · i18n · ezzbot · CSP · og:image)'
          % len(files))
    return 0

if __name__ == '__main__':
    sys.exit(main(sys.argv))
