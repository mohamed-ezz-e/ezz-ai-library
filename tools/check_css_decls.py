#!/usr/bin/env python3
"""كل تصريح CSS لازم يكون فيه اسم خاصية.

    python3 tools/check_css_decls.py

PR #364 شال اسم الخاصية في ١٢٤٠ تصريح: `background:#fff` بقى `var(--bg-surface)`
جوه قاعدة، فالـCSS بيسقط السطر والعنصر بيبقى من غير خلفية. الفحص ده بيمنع تكراره.
"""
import glob
import re
import sys

BAD = re.compile(r'(?:\{|;)\s*var\(--[A-Za-z0-9_-]+\)')


def main():
    bad = []
    for p in glob.glob('**/*.html', recursive=True) + glob.glob('**/*.css', recursive=True):
        if p.startswith('.git'):
            continue
        with open(p, encoding='utf-8') as f:
            for i, line in enumerate(f, 1):
                for m in BAD.finditer(line):
                    bad.append((p, i, m.group(0)[:40]))
    if bad:
        print('FAIL: تصريح من غير اسم خاصية — %d' % len(bad))
        for p, i, frag in bad[:10]:
            print('  %s:%d  %s' % (p, i, frag))
        return 1
    print('OK: كل تصريح CSS فيه اسم خاصية')
    return 0


if __name__ == '__main__':
    sys.exit(main())
