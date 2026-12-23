#!/usr/bin/env python3
"""Fail when a paid card has no «البديل المجاني» line.

The rule: every record with cost=paid either names a free alternative that is a
real record in the library (`alt_free` with a url that matches a record) or says
in words that no free alternative exists (`alt_none`). Anything else is a card
that leaves the reader with a paid product and no way out.

Run from the repo root:  python3 tools/check_free_alt.py
"""
import json
import sys

CANON = 'data/canonical.json'


def main():
    canon = json.load(open(CANON, encoding='utf-8'))
    urls = set()
    for e in canon['entries']:
        for rec in e['views'].values():
            u = (rec.get('url') or rec.get('u') or '').strip()
            if u:
                urls.add(u)
    bad = []
    paid = 0
    for e in canon['entries']:
        cat = e['views'].get('catalog') or {}
        if cat.get('cost') != 'paid':
            continue
        paid += 1
        alt = cat.get('alt_free')
        if cat.get('alt_none'):
            continue
        if not alt:
            bad.append('%s (%s): بطاقة مدفوعة بدون سطر البديل المجاني' % (e['eid'], cat.get('name')))
            continue
        if not alt.get('n') or not alt.get('u'):
            bad.append('%s (%s): سطر البديل ناقص (اسم أو رابط)' % (e['eid'], cat.get('name')))
        elif alt.get('u') not in urls:
            bad.append('%s (%s): البديل «%s» مش مورد موجود في المكتبة' % (e['eid'], cat.get('name'), alt.get('n')))
    if bad:
        print('FAIL: %d بطاقة مدفوعة بدون بديل مجاني صحيح' % len(bad))
        for b in bad:
            print(' -', b)
        return 1
    print('OK: كل البطاقات المدفوعة (%d) ليها سطر بديل مجاني أو مكتوب إن مفيش' % paid)
    return 0


if __name__ == '__main__':
    sys.exit(main())
