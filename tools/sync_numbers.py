#!/usr/bin/env python3
"""Keep every displayed number on the same source: data/stats.json and the records themselves.

What it does (idempotent):
  1. every element carrying data-stat="..." gets its no-JS text from data/stats.json
  2. every page that displays a number also loads stats.js, so the live value comes from the same file
  3. the home-page section cards print their count, computed from resources.json
  4. the footer description must not carry a hand-written number

Usage (repo root):
  python3 tools/sync_numbers.py            # write
  python3 tools/sync_numbers.py --check    # compare only, exit 1 on any drift
"""
import json
import os
import re
import sys

STAT_ATTR = re.compile(r'<(b|strong)([^>]*\bdata-stat="([^"]+)"[^>]*)>([^<]*)</\1>')
AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
FOOT = re.compile(r'data-i18n="footDesc"[^>]*>([^<]*)<')
CARD = re.compile(r'<span data-count="([^"]+)">([^<]*)</span><em data-count-en="[^"]+">([^<]*)</em>')


def pick(obj, path):
    v = obj
    for k in path.split('.'):
        if not isinstance(v, dict):
            return None
        v = v.get(k)
    return v


def pages():
    for base, dirs, files in os.walk('.'):
        if '.git' in base.split(os.sep):
            continue
        for f in files:
            if f.endswith('.html'):
                yield os.path.join(base, f)


def script_tag(path):
    depth = path.count(os.sep) - 1 if path.startswith('./') else path.count(os.sep)
    return '<script src="%sstats.js" defer></script>' % ('../' * depth)


def fix_page(path, stats, cards):
    src = open(path, encoding='utf-8').read()
    out = src

    def rep(m):
        tag, attrs, key, txt = m.group(1), m.group(2), m.group(3), m.group(4)
        if 'data-ui-count' in attrs:
            return m.group(0)
        v = pick(stats, key)
        if v is None or isinstance(v, (dict, list)):
            return m.group(0)
        new = str(v)
        if 'data-stat-fmt="ar"' in attrs:
            new = str(v).translate(AR)
        return '<%s%s>%s</%s>' % (tag, attrs, new, tag)

    out = STAT_ATTR.sub(rep, out)

    # (١ يناير ٢٠٢٧) العناصر اللي جواها وسوم مش بتتمسك بالـregex فوق: عدّاد
    # الأقسام في catalog/index.html جواه سبانين، فالرقم كان بيفضل ٢٧ بعد ما
    # الأقسام بقوا ٣٤ — والزائر اللي من غير JS (وجوجل) بيشوف الرقم القديم.
    def sections_rep(m):
        tag, attrs = m.group(1), m.group(2)
        live = pick(stats, 'catalog.sections_live')
        total = pick(stats, 'catalog.sections')
        if live is None or total is None:
            return m.group(0)
        return ('<%s%s><span data-stat="catalog.sections_live">%s</span> / '
                '<span data-stat="catalog.sections">%s</span></%s>'
                % (tag, attrs, str(live).translate(AR), str(total).translate(AR), tag))

    NESTED = re.compile(r'<(b|strong)([^>]*\bid="statSections"[^>]*)>.*?</\1>', re.S)
    out = NESTED.sub(sections_rep, out)

    if 'data-stat=' in out and 'stats.js' not in out:
        out = out.replace('</body>', script_tag(path) + '\n</body>', 1)

    def card(m):
        sid, ar, en = m.group(1), m.group(2), m.group(3)
        if sid not in cards:
            return m.group(0)
        n, subs = cards[sid]
        return ('<span data-count="%s">%s موردًا · %s تصنيفًا</span>'
                '<em data-count-en="%s">%s resources · %s categories</em>'
                % (sid, n, subs, sid, n, subs))

    out = CARD.sub(card, out)
    return out, out != src


def main(root, check=False):
    os.chdir(root)
    stats = json.load(open('data/stats.json', encoding='utf-8'))
    lib = json.load(open('resources.json', encoding='utf-8'))
    cards = {}
    for s in lib['sections']:
        cards[s['id']] = (sum(1 for r in lib['resources'] if r.get('s') == s['id']),
                          len(s.get('subs') or []))

    problems, changed = [], []
    for path in pages():
        new, diff = fix_page(path, stats, cards)
        if diff:
            changed.append(path)
            if not check:
                open(path, 'w', encoding='utf-8').write(new)
        for m in FOOT.finditer(new):
            if re.search(r'[0-9٠-٩]', m.group(1)):
                problems.append('%s: footer description carries a number' % path)

    if check:
        for p in changed:
            print('DRIFT  %s' % p)
        for p in problems:
            print('FAIL   %s' % p)
        if changed or problems:
            return 1
        print('OK: every displayed number comes from data/stats.json')
        return 0

    for p in changed:
        print('updated  %s' % p)
    for p in problems:
        print('WARN   %s' % p)
    print('%d pages updated' % len(changed))
    return 0


if __name__ == '__main__':
    sys.exit(main('.', '--check' in sys.argv[1:]))
