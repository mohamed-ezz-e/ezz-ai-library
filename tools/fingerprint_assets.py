#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بصمة أصول (?v=) تتحدّث مع الملف نفسه — عشان تعديل CSS يوصل للزائر.

العلة اللي الملف ده موجود عشانها (٢ يناير ٢٠٢٧): `home-hero-v2.css` اتعدّل
مرتين والنشر نجح، والزائر (وأنا معاه) شايف النسخة القديمة — لأن اللينك في
`index.html` مكتوب بالإيد `?v=940215e6` ومفيش حاجة بتغيّره. «الكود اتغيّر»
مش دليل إن اللي على الدومين اتغيّر.

بيربط كل `<link href="/x.css?v=…">` و`<script src="/y.js?v=…">` ببصمة
md5[:8] لمحتوى الملف. idempotent، و`--check` بيفشل لو البصمة قديمة.

    python3 tools/fingerprint_assets.py
    python3 tools/fingerprint_assets.py --check
"""
import glob
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {'.git', 'node_modules', '_public', '.wrangler', 'data', 'tools'}
LINK = re.compile(r'(href|src)="(/([A-Za-z0-9._/-]+\.(?:css|js)))\?v=([0-9a-f]*)"')


def digest(rel):
    p = os.path.join(ROOT, rel.lstrip('/'))
    if not os.path.isfile(p):
        return None
    with open(p, 'rb') as fh:
        return hashlib.md5(fh.read()).hexdigest()[:8]


def main(argv):
    check = '--check' in argv
    bad = fixed = total = 0
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in SKIP_DIRS and not d.startswith('.')]
        for f in fn:
            if not f.endswith('.html'):
                continue
            p = os.path.join(dp, f)
            try:
                s = open(p, encoding='utf-8').read()
            except (UnicodeDecodeError, OSError):
                continue
            total += 1

            def repl(m):
                nonlocal bad, fixed
                attr, url, rel, old = m.group(1), m.group(2), m.group(3), m.group(4)
                want = digest(rel)
                if not want or want == old:
                    return m.group(0)
                if check:
                    print('FAIL %s — %s?v=%s المفروض %s'
                          % (os.path.relpath(p, ROOT), rel, old, want))
                    bad += 1
                    return m.group(0)
                fixed += 1
                return '%s="%s?v=%s"' % (attr, url, want)

            new = LINK.sub(repl, s)
            if not check and new != s:
                open(p, 'w', encoding='utf-8').write(new)
    if check:
        print('أصول: %d صفحة · %d بصمة قديمة' % (total, bad))
        return 1 if bad else 0
    print('أصول: %d صفحة · %d بصمة اتحدّثت' % (total, fixed))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
