#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build data/changelog.json — what was added to the library on each recent day.

The home page reads it for «أحدث إضافات اليوم». Dates come from the `added`
stamp every record carries, so the changelog can never drift from the data.

Usage: python3 tools/gen_changelog.py [root] [--check]
"""
import collections
import datetime
import json
import os
import sys

DAYS = 14
PER_DAY = 12


def build(root):
    canon = json.load(open(os.path.join(root, 'data/canonical.json'), encoding='utf-8'))
    by_day = collections.defaultdict(list)
    for e in canon['entries']:
        cat = e['views'].get('catalog') or {}
        lib = e['views'].get('library') or {}
        date = cat.get('added') or ''
        if not date:
            continue
        by_day[date].append({
            'id': e['eid'],
            'name': cat.get('name') or lib.get('n') or '',
            'en': cat.get('en') or lib.get('e') or '',
            'url': cat.get('url') or lib.get('u') or '',
            'sec': cat.get('sec') or lib.get('s') or '',
            'secn': cat.get('secn') or '',
            'sub': cat.get('sub') or lib.get('c') or '',
            'cost': cat.get('cost_ar') or lib.get('f') or '',
            'lib': bool(lib),
        })
    days = []
    for date in sorted(by_day, reverse=True)[:DAYS]:
        items = by_day[date]
        days.append({
            'date': date,
            'count': len(items),
            'in_library': len([i for i in items if i['lib']]),
            'items': sorted(items, key=lambda i: i['id'])[:PER_DAY],
        })
    return {
        'generated': datetime.datetime.now(
            datetime.timezone(datetime.timedelta(hours=2))).strftime('%Y-%m-%d'),
        'note': 'كل يوم وعدد اللي اتضاف فيه؛ المصدر: data/canonical.json (حقل added).',
        'days': days,
    }


def main(root, argv):
    data = build(root)
    path = os.path.join(root, 'data/changelog.json')
    text = json.dumps(data, ensure_ascii=False, indent=1) + '\n'
    if '--check' in argv:
        try:
            old = open(path, encoding='utf-8').read()
        except FileNotFoundError:
            old = ''
        if old != text:
            print('STALE: data/changelog.json does not match the data - run python3 tools/gen_changelog.py')
            return 1
        print('PASS data/changelog.json is up to date (%d days)' % len(data['days']))
        return 0
    open(path, 'w', encoding='utf-8').write(text)
    top = data['days'][0] if data['days'] else {'date': '-', 'count': 0}
    print('wrote data/changelog.json: %d days, newest %s with %d item(s)'
          % (len(data['days']), top['date'], top['count']))
    return 0


if __name__ == '__main__':
    root = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else '.'
    sys.exit(main(root, sys.argv[2:] if root != '.' else sys.argv[1:]))
