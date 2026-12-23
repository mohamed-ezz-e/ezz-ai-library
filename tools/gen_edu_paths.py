#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Write the education path counts from the pages' own cards.

The path page lists its sources as cards and the tools page lists its tools as
cards, so the number a visitor reads has to be the number of cards on the page.
A hand-typed count drifted from the page once already (it said 29 while the page
carried 33), so the count is generated here and checked in check_canonical.sh.

    python3 tools/gen_edu_paths.py           # write the counts
    python3 tools/gen_edu_paths.py --check   # fail if a count disagrees
"""
import io
import re
import sys

PAGES = [
    # page, card marker, the counter keys it may carry
    ('edu/paths/ai-engineer.html', 'class="src"', {'sources': 'edu/paths/ai-engineer.html',
                                                   'tools': 'edu/paths/tools.html'}),
    ('edu/paths/tools.html', 'class="rcard"', {'tools': 'edu/paths/tools.html'}),
    ('edu/paths/index.html', None, {'sources': 'edu/paths/ai-engineer.html',
                                    'tools': 'edu/paths/tools.html'}),
    ('edu/index.html', None, {'sources': 'edu/paths/ai-engineer.html',
                              'tools': 'edu/paths/tools.html'}),
]

MARKER = 'class="src"'
TOOLS_MARKER = 'class="rcard"'


def arabic(n):
    return ''.join('٠١٢٣٤٥٦٧٨٩'[int(c)] for c in str(n))


def counts():
    src = io.open('edu/paths/ai-engineer.html', encoding='utf-8').read()
    tools = io.open('edu/paths/tools.html', encoding='utf-8').read()
    return {'sources': src.count(MARKER), 'tools': tools.count(TOOLS_MARKER)}


def main(argv):
    check = '--check' in argv
    c = counts()
    bad = []
    for page, _, keys in PAGES:
        if not __import__('os').path.exists(page):
            continue
        s = io.open(page, encoding='utf-8').read()
        new = s
        for key in keys:
            want = arabic(c[key])
            new = re.sub(r'(<span data-path-count="%s">)[٠-٩0-9]+(</span>)' % key,
                         lambda m, w=want: m.group(1) + w + m.group(2), new)
        if new != s:
            if check:
                bad.append(page)
            else:
                io.open(page, 'w', encoding='utf-8').write(new)
                print('updated %s' % page)
    if check:
        if bad:
            print('FAIL these pages carry a stale path count: %s' % ', '.join(bad))
            return 1
        print('PASS the path counts equal the cards on the page (%d sources, %d tools)'
              % (c['sources'], c['tools']))
        return 0
    print('path counts: %d sources, %d tools' % (c['sources'], c['tools']))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
