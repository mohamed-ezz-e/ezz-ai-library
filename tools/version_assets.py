#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يضع نسخة (hash) في رابط كل ملف ثابت في كل صفحة: hdr3.js?v=ab12cd34

  python3 tools/version_assets.py .
  python3 tools/version_assets.py . --check

السبب (٢٨ ديسمبر): brand3.css وhdr3.js بدون ?v=، فالمتصفح اللي زار قبل كده
بيفضل على نسخة قديمة (شفت brand3.css بحمّل ١٣ قاعدة من ٢١). النسخة بتتحسب من
محتوى الملف، فأي تعديل بيبطل الكاش أوتوماتيك.
"""
import hashlib
import io
import os
import re
import sys

ASSETS = ['opps.js', 'ezzbot.js', 'ezzbot.css', 'i18n.js', 'hero-images.css', 'hdr3.js', 'hdr3.css', 'brand3.css', 'app.js', 'a11y.js', 'count.js',
          'pwa.js', 'soc.css', 'style.css', 'fonts.css', 'search-ar.js', 'readmode.js', 'readmode.css',
          'catalog.css', 'edu.css', 'opps.css', 'islamic.css', 'lib-shell.css', 'lit.css', 'life.css', 'studies.css',
          'edu.js', 'catalog.js', 'stats.js', 'menu-mobile.js', 'lib-shell.js', 'lit.js']
SKIP_DIRS = {'.git', 'node_modules', 'pagefind', 'tools', 'data', 'img', 'fonts'}


def hashes(root):
    out = {}
    extra = {'opps.js': 'opps/assets/opps.js',
             'catalog.css': 'catalog/assets/catalog.css',
             'edu.css': 'edu/assets/edu.css',
             'opps.css': 'opps/assets/opps.css',
             'islamic.css': 'islamic/islamic.css',
             'lit.css': 'lit/lit.css',
             'life.css': 'life/life.css',
             'studies.css': 'studies/studies.css',
             'edu.js': 'edu/assets/edu.js',
             'catalog.js': 'catalog/assets/catalog.js',
             'lit.js': 'lit/lit.js'}
    for a in ASSETS:
        p = os.path.join(root, extra.get(a, a))
        if os.path.exists(p):
            out[a] = hashlib.md5(open(p, 'rb').read()).hexdigest()[:8]
    return out


def main(argv):
    args = [a for a in argv[1:] if not a.startswith('--')]
    root = args[0] if args else '.'
    check = '--check' in argv
    H = hashes(root)
    if not H:
        print('CANNOT MEASURE: مفيش ملفات أصول')
        return 3
    pat = re.compile(r'(?P<attr>(?:src|href))="(?P<path>[^"]*?(?:%s))(?:\?v=[^"]*)?"'
                     % '|'.join(re.escape(a) for a in H))
    changed = bad = 0
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            if not f.endswith('.html'):
                continue
            p = os.path.join(base, f)
            s = io.open(p, encoding='utf-8').read()
            def _sub(m):
                key = os.path.basename(m.group('path'))
                if key not in H:
                    return m.group(0)
                return '%s="%s?v=%s"' % (m.group('attr'), m.group('path'), H[key])
            new = pat.sub(_sub, s)
            if new != s:
                bad += 1
                if check:
                    continue
                io.open(p, 'w', encoding='utf-8').write(new)
                changed += 1
    if check:
        if bad:
            print('FAIL: %d صفحة فيها رابط أصل بلا نسخة أو بنسخة قديمة' % bad)
            return 1
        print('OK: كل ملفات الأصول مربوطة بنسختها الحالية')
        return 0
    print('version_assets: %d صفحة اتحدّثت' % changed)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
