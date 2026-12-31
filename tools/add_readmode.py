#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يحقن «وضع القراءة» في كل صفحة فيها a11y.js.

السبب (٣١ ديسمبر ٢٠٢٦، main): ملف `readmode.js` بيضيف زرار سادس جوه لوحة
الإتاحة، وشرط صريح إن `a11y.js` ما يتلمسش. فالربط بيحصل من برّه: سطر CSS في
الـhead وسطر script قبل </body> في أي صفحة فيها `a11y.js`.

السكربت idempotent: لو السطرين موجودين مايعملش حاجة، وبيتشغّل في
`prepare_publish.sh` عشان أي صفحة جديدة تتولد بعد كده تاخدهم برضه.

    python3 tools/add_readmode.py .
"""
import hashlib
import os
import sys


def ver(path):
    with open(path, 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()[:8]


def main(root='.'):
    css = os.path.join(root, 'readmode.css')
    js = os.path.join(root, 'readmode.js')
    if not (os.path.exists(css) and os.path.exists(js)):
        print('readmode.css/js مش موجودين — مفيش حقن')
        return 1
    cv, jv = ver(css), ver(js)
    link = '<link rel="stylesheet" href="/readmode.css?v=%s">' % cv
    script = '<script src="/readmode.js?v=%s" defer></script>' % jv
    touched = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in
                       ('.git', 'node_modules', '.wrangler', 'dist')]
        for fn in filenames:
            if not fn.endswith('.html'):
                continue
            p = os.path.join(dirpath, fn)
            try:
                h = open(p, encoding='utf-8').read()
            except (UnicodeDecodeError, OSError):
                continue
            if 'a11y.js' not in h:
                continue
            changed = False
            if 'readmode.css' not in h:
                i = h.find('</head>')
                if i >= 0:
                    h = h[:i] + link + h[i:]
                    changed = True
            if 'readmode.js' not in h:
                j = h.rfind('</body>')
                if j >= 0:
                    h = h[:j] + script + h[j:]
                    changed = True
            if changed:
                open(p, 'w', encoding='utf-8').write(h)
                touched += 1
    print('وضع القراءة: %d صفحة اتحقنت (css %s · js %s)' % (touched, cv, jv))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
