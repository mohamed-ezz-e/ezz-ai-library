#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يضمن أن i18n.js محمّل على كل صفحة HTML (تبديل اللغة لكل الصفحات)."""
import io
import os
import re
import sys

SKIP_DIRS = {'.git', 'node_modules', 'pagefind', 'tools', 'data', 'img', 'fonts', 'functions'}
SKIP_FILES = {'googlea0a53bc22ed3a2c7.html'}
TAG = re.compile(r'<script[^>]+src="[^"]*(?:app|hdr3)\.js[^"]*"[^>]*>\s*</script>')


def main(argv):
    args = [a for a in argv[1:] if not a.startswith('--')]
    root = args[0] if args else '.'
    check = '--check' in argv
    added = missing = 0
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            if not name.endswith('.html') or name in SKIP_FILES:
                continue
            p = os.path.join(base, name)
            rel = os.path.relpath(p, root)
            s = io.open(p, encoding='utf-8').read()
            if 'i18n.js' in s:
                continue
            m = list(TAG.finditer(s))
            if not m:
                if '</head>' not in s:
                    continue
            missing += 1
            if check:
                continue
            prefix = '../' * rel.count(os.sep)
            ins = '<script src="%si18n.js" defer></script>\n' % prefix
            if m:
                s = s[:m[0].start()] + ins + s[m[0].start():]
            else:
                s = s.replace('</head>', ins + '</head>', 1)
            io.open(p, 'w', encoding='utf-8').write(s)
            added += 1
    if check:
        if missing:
            print('FAIL: %d صفحة من غير i18n.js' % missing)
            return 1
        print('OK: i18n.js على كل صفحة')
        return 0
    print('apply_i18n: %d صفحة' % added)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
