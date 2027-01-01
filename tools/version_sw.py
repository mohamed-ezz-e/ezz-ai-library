#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يربط نسخة كاش الـservice worker بمحتوى الموقع بدل رقم ثابت.

المشكلة (١ يناير ٢٠٢٧): `sw.js` كان فيه `var VERSION = 'v43'` ثابت، فالكاش
مايتغيّرش مع النشر. الزائر اللي عنده الـSW القديم يقدر يشوف HTML قديم من الكاش
(لأن networkFirst بيرجع للكاش لو الشبكة اتأخرت)، والـHTML القديم بيشاور على
`?v=` قديمة — يعني JS قديم. محمد شاف الموقع بالإنجليزي بعد ما اتشال، وده كان
كاش مش انحدار.

الحل: VERSION = بصمة محتوى كل JS وCSS. أي نشر بيغيّر ملف منهم بيغيّر اسم
الكاش، فـ`activate` بيمسح الكاشات القديمة (الكود موجود أصلًا).

Idempotent: نفس المحتوى = نفس البصمة = نفس الملف.
"""
import hashlib
import io
import os
import re
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
CHECK = '--check' in sys.argv
SW = os.path.join(ROOT, 'sw.js')


def digest():
    h = hashlib.sha1()
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in ('.git', 'tmp', 'node_modules', 'assets') and not d.startswith('.')]
        for f in sorted(files):
            if f.endswith(('.js', '.css')) and f != 'sw.js':
                h.update(f.encode())
                h.update(io.open(os.path.join(base, f), 'rb').read())
    return 'v' + h.hexdigest()[:10]


def main():
    want = digest()
    src = io.open(SW, encoding='utf-8').read()
    new = re.sub(r"var VERSION = '[^']*';", "var VERSION = '%s';" % want, src, count=1)
    if new == src:
        print('version_sw: %s (unchanged)' % want)
        return 0
    if CHECK:
        print('version_sw: STALE — لازم %s' % want)
        return 1
    io.open(SW, 'w', encoding='utf-8').write(new)
    print('version_sw: %s' % want)
    return 0


if __name__ == '__main__':
    sys.exit(main())
