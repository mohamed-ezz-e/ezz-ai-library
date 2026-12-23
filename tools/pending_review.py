#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Human review gate for sensitive content.

Nothing in a sensitive section is published on its own: a batch item for LAW,
GOV, SCH, JOB, FIN, HLTH or TRAV is parked in data/pending-review.json until
Mohamed approves it. The library's Islamic content is reviewed in its own data
file, so it is listed here too.

  python3 tools/pending_review.py list                 # what is waiting
  python3 tools/pending_review.py approve PR-3 [PR-4]  # publish those items
  python3 tools/pending_review.py reject PR-5 --why "…"  # drop them
"""
import datetime
import json
import os
import subprocess
import sys

SENSITIVE = {
    'LAW': 'نصوص قانونية',
    'GOV': 'خدمات حكومية',
    'SCH': 'منح وتمويل',
    'JOB': 'وظائف وفرص عمل',
    'FIN': 'استثمار وتمويل شخصي',
    'HLTH': 'صحة وطب',
    'TRAV': 'سفر وهجرة',
    'ISL': 'محتوى إسلامي',
}
QUEUE = 'data/pending-review.json'
CAIRO = datetime.timezone(datetime.timedelta(hours=2))


def load():
    try:
        return json.load(open(QUEUE, encoding='utf-8'))
    except FileNotFoundError:
        return {'note': 'محتوى حساس مستني موافقة محمد قبل ما ينشر. SENSITIVE = '
                        + ', '.join(sorted(SENSITIVE)),
                'items': []}


def save(data):
    json.dump(data, open(QUEUE, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open(QUEUE, 'a', encoding='utf-8').write('\n')


def queue_item(item, why=''):
    """Called by add_batch.py: park one batch item instead of publishing it."""
    data = load()
    n = len(data['items']) + 1
    sec = item['cat'].get('sec')
    data['items'].append({
        'id': 'PR-%d' % n,
        'queued_at': datetime.datetime.now(CAIRO).strftime('%Y-%m-%dT%H:%M:%S%z'),
        'sec': sec,
        'sec_reason': SENSITIVE.get(sec, ''),
        'name': item['cat'].get('name') or item['cat'].get('en') or '',
        'url': item.get('url') or '',
        'why': why,
        'item': item,
        'state': 'pending',
    })
    save(data)
    return data['items'][-1]['id']


def cmd_list():
    data = load()
    pending = [i for i in data['items'] if i.get('state') == 'pending']
    if not pending:
        print('OK: مفيش محتوى حساس مستني موافقة (%d في السجل)' % len(data['items']))
        return 0
    print('PENDING REVIEW: %d item(s)' % len(pending))
    for i in pending:
        print('  %-6s %-4s %-32s %s' % (i['id'], i['sec'], i['name'][:32], i['url'][:60]))
    return 0


def cmd_approve(ids):
    data = load()
    by_id = {i['id']: i for i in data['items']}
    chosen = [by_id[x] for x in ids if x in by_id and by_id[x].get('state') == 'pending']
    if not chosen:
        print('nothing to approve:', ids)
        return 1
    batch = {'items': [c['item'] for c in chosen]}
    path = 'data/approved_review_%s.json' % datetime.datetime.now(CAIRO).strftime('%Y%m%d-%H%M%S')
    json.dump(batch, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    r = subprocess.run(['python3', 'tools/add_batch.py', path, '--approve-review'], text=True)
    if r.returncode != 0:
        print('add_batch failed — nothing approved')
        return r.returncode
    for c in chosen:
        c['state'] = 'approved'
        c['approved_at'] = datetime.datetime.now(CAIRO).strftime('%Y-%m-%dT%H:%M:%S%z')
    save(data)
    print('approved %d item(s); rerun the chain' % len(chosen))
    return 0


def cmd_reject(ids, why):
    data = load()
    n = 0
    for i in data['items']:
        if i['id'] in ids and i.get('state') == 'pending':
            i['state'] = 'rejected'
            i['why'] = why or i.get('why', '')
            n += 1
    save(data)
    print('rejected %d item(s)' % n)
    return 0


def main(argv):
    if not argv or argv[0] == 'list':
        return cmd_list()
    if argv[0] == 'approve':
        return cmd_approve(argv[1:])
    if argv[0] == 'reject':
        why = ''
        ids = []
        rest = argv[1:]
        for i, a in enumerate(rest):
            if a == '--why':
                why = ' '.join(rest[i + 1:])
                break
            ids.append(a)
        return cmd_reject(ids, why)
    raise SystemExit(__doc__)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
