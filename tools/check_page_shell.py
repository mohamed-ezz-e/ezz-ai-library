#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة: بنية الصفحة سليمة — مفيش هيرو بره <html> ولا بقايا قالب ظاهرة."""
import io
import os
import re
import sys

SKIP_FILES = {'googlea0a53bc22ed3a2c7.html'}
SKIP_DIRS = {'.git', 'node_modules', 'pagefind', 'tools', 'img', 'fonts', 'data', 'functions'}
MARK_S = '<!-- shell:hero -->'
STRAY = re.compile(r'(?:^|>)\s*type html>\s*<', re.M)


def main(argv):
    root = argv[1] if len(argv) > 1 and not argv[1].startswith('--') else '.'
    bad = []
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            if not name.endswith('.html') or name in SKIP_FILES:
                continue
            p = os.path.join(base, name)
            rel = os.path.relpath(p, root)
            try:
                s = io.open(p, encoding='utf-8').read()
            except (OSError, UnicodeDecodeError):
                continue
            why = []
            i_html = s.find('<html')
            i_hero = s.find(MARK_S)
            if i_hero != -1 and i_html != -1 and i_hero < i_html:
                why.append('الهيرو قبل <html>')
            if not re.search(r'<!DOCTYPE html>', s[:200], re.I):
                why.append('DOCTYPE مش سليم')
            srcs = re.findall(r'<script[^>]+src="([^"]+)"', s)
            seen = {}
            for x in srcs:
                seen[x.split('?')[0]] = seen.get(x.split('?')[0], 0) + 1
            dup = [k for k, v in seen.items() if v > 1]
            if dup:
                why.append('سكربت مكرر: ' + ', '.join(dup[:2]))
            if STRAY.search(s):
                why.append('نص type html> ظاهر')
            if why:
                bad.append('%s (%s)' % (rel, ' · '.join(why)))
    if bad:
        print('FAIL: %d صفحة بنيتها مكسورة — %s' % (len(bad), ' | '.join(bad[:4])))
        return 1
    print('OK: بنية كل صفحة سليمة')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
