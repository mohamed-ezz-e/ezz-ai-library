#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يضيف CSP لأي صفحة HTML ناقصاها.

الصفحات اللي بيولّدها مولّد بيحمل CSP في القالب، لكن صفحات مولّدة من قوالب
قديمة (opps/، team-work، صفحات المصادر المتنزّلة) كانت بتطلع بلا CSP،
و`audit_security.py` بيرفضها. الأداة دي بتسدّ الفجوة من غير ما تلمس صفحة
فيها CSP أصلاً.

  python3 tools/add_csp.py [root]
"""
import os
import re
import sys

BASE = ("default-src 'self'; "
        "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://abacus.jasoncameron.dev{w}; "
        "style-src 'self' 'unsafe-inline'; "
        "font-src 'self' data:; "
        "img-src 'self' data: blob: https:; "
        "connect-src 'self' https://abacus.jasoncameron.dev https://api.quran.com "
        "https://dspace.id.com.eg https://cdn.jsdelivr.net; "
        "worker-src 'self' blob:; frame-src 'self'; base-uri 'self'; "
        "form-action 'self'; object-src 'none'")
SKIP_DIRS = {'.git', 'node_modules', 'tools', 'data/downloads/src'}


def main(root='.'):
    added = 0
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            if not f.endswith('.html'):
                continue
            p = os.path.join(base, f)
            s = open(p, encoding='utf-8', errors='replace').read()
            if 'http-equiv="Content-Security-Policy"' in s or 'http-equiv="refresh"' in s:
                continue
            if '</head>' not in s:
                continue
            wasm = " 'wasm-unsafe-eval'" if 'pagefind' in s else ''
            meta = ('<meta http-equiv="Content-Security-Policy" content="%s">'
                    % BASE.format(w=wasm))
            s = s.replace('</head>', meta + '\n</head>', 1)
            open(p, 'w', encoding='utf-8').write(s)
            added += 1
    print('csp: %d صفحة اتضاف لها CSP' % added)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
