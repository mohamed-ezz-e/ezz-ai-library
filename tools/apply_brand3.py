#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يضيف طبقة الهوية ٣.٠ (brand3.css) لكل صفحة HTML ناقصاها.

  python3 tools/apply_brand3.py .           # يضيف
  python3 tools/apply_brand3.py . --check   # يفشل لو فيه صفحة ناقصة

السبب (٢٨ ديسمبر): gen_islamic / gen_lit / gen_life / gen_team_page /
record_page_generator بيعيدوا بناء صفحاتهم من غير الرابط، فمن غير الخطوة دي أي
run للـchain بيرجّع صفحات للهوية القديمة — نفس اللي حصل مع hero-images.css.
"""
import io
import os
import re
import sys

SKIP_DIRS = {'.git', 'node_modules', 'pagefind', 'tools', 'img', 'fonts', 'data', 'functions'}
SKIP_FILES = {'googlea0a53bc22ed3a2c7.html'}
# نسخة في الرابط: من غيرها المتصفح بيفضل على CSS قديم مخزّن (اتأكد ٢٨ ديسمبر).
VER = '3.3'
LINK = re.compile(r'<link[^>]+rel="stylesheet"[^>]*>')


def main(argv):
    root = argv[1] if len(argv) > 1 and not argv[1].startswith('--') else '.'
    check = '--check' in argv
    added = missing = 0
    misses = []
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            if not name.endswith('.html') or name in SKIP_FILES:
                continue
            p = os.path.join(base, name)
            rel = os.path.relpath(p, root)
            s = io.open(p, encoding='utf-8').read()
            if 'brand3.css' in s:
                new_s = re.sub(r'href="([^"]*brand3\.css)(\?v=[^"]*)?"',
                               lambda m: 'href="%s"' % m.group(1), s)
                if new_s != s:
                    if check:
                        missing += 1
                        misses.append(rel)
                        continue
                    io.open(p, 'w', encoding='utf-8').write(new_s)
                    added += 1
                continue
            links = list(LINK.finditer(s))
            if not links:
                continue
            missing += 1
            if check:
                misses.append(rel)
                continue
            prefix = '../' * rel.count(os.sep)
            ins = '\n<link rel="stylesheet" href="%sbrand3.css">' % prefix
            s = s[:links[-1].end()] + ins + s[links[-1].end():]
            io.open(p, 'w', encoding='utf-8').write(s)
            added += 1
    if check:
        if missing:
            print('FAIL: %d صفحة من غير brand3.css — %s' % (missing, ', '.join(misses[:5])))
            return 1
        print('OK: brand3.css على كل صفحة')
        return 0
    print('apply_brand3: %d صفحة اتضاف لها brand3.css' % added)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
