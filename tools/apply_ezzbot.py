#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يضمن تحميل ezzbot.css + ezzbot.js على كل صفحة HTML.

  python3 tools/apply_ezzbot.py .
  python3 tools/apply_ezzbot.py . --check

السبب (٢٨ ديسمبر ٢٠٢٦): البوت كان جوه lib-shell.js، والملف ده مربوط في صفحة
واحدة (/opps) — فمحمد شاف «البوت مش ظاهر» على كل الموقع. البوت بقى ملف مستقل
ويتحمّل على كل صفحة، والفهرس (data/sa-index.json) بيتجاب **لما المستخدم يفتح
البوت** بس — فمفيش وزن على اللي مش هيسأل.
"""
import io
import os
import sys

SKIP_DIRS = {'.git', 'node_modules', 'pagefind', 'tools', 'data', 'img', 'fonts', 'functions'}
SKIP_FILES = {'googlea0a53bc22ed3a2c7.html'}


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
            if 'ezzbot.js' in s:
                continue
            if '</head>' not in s:
                continue
            missing += 1
            if check:
                continue
            prefix = '../' * rel.count(os.sep)
            ins = ('<link rel="stylesheet" href="%sezzbot.css">\n'
                   '<script src="%sezzbot.js" defer></script>\n' % (prefix, prefix))
            s = s.replace('</head>', ins + '</head>', 1)
            io.open(p, 'w', encoding='utf-8').write(s)
            added += 1
    if check:
        if missing:
            print('FAIL: %d صفحة من غير ezzbot' % missing)
            return 1
        print('OK: ezzbot على كل صفحة')
        return 0
    print('apply_ezzbot: %d صفحة' % added)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
