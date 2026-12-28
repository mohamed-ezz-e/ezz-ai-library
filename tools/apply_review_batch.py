#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تطبيق دفعة مراجعة على canonical — حقول الدليل بس، بلا اختراع قيم.

  python3 tools/apply_review_batch.py data/review_batch_2026-12-28.json

كل سجل في الدفعة لازم يكون فيه: eid · reviewed_by · reviewed_at · cost_source ·
cost_basis · checked · cost · cost_evidence. أي سجل ناقص حقل بيتخطى ويتطبع
بالسبب — مش بيتختم.
"""
import json
import os
import sys

COST_BASIS_MAP = {
    'open_access_observed': 'open_access',
    'license_open_source': 'open_source',
    'portal_no_content_observed': 'unknown',
}


def main(root, argv):
    path = argv[0]
    batch = json.load(open(os.path.join(root, path), encoding='utf-8'))
    recs = batch.get('records') or []
    canon = json.load(open(os.path.join(root, 'data/canonical.json'), encoding='utf-8'))
    by_id = {}
    for e in canon['entries']:
        r = (e.get('views') or {}).get('catalog') or {}
        if r.get('id'):
            by_id[r['id']] = r
    need = ('reviewed_by', 'reviewed_at', 'cost_source', 'cost_basis', 'checked', 'cost', 'cost_evidence')
    applied, skipped = [], []
    for rec in recs:
        eid = rec.get('eid')
        miss = [f for f in need if not (rec.get(f) or '').strip()]
        if miss:
            skipped.append((eid, 'ناقص: ' + ', '.join(miss)))
            continue
        target = by_id.get(eid)
        if target is None:
            skipped.append((eid, 'مش موجود في canonical'))
            continue
        ev = rec['cost_evidence'].strip()
        if len(ev) > 140:
            skipped.append((eid, 'cost_evidence أطول من ١٤٠ حرف (%d)' % len(ev)))
            continue
        target['reviewed_by'] = rec['reviewed_by'].strip()
        target['reviewed_at'] = rec['reviewed_at'].strip()
        target['cost_source'] = rec['cost_source'].strip()
        target['cost_class'] = COST_BASIS_MAP.get(rec['cost_basis'], rec['cost_basis'])
        target['cost_checked'] = rec['checked'].strip()
        target['checked'] = rec['checked'].strip()
        target['cost'] = rec['cost'].strip()
        target['cost_evidence'] = ev
        applied.append(eid)
    json.dump(canon, open(os.path.join(root, 'data/canonical.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    with open(os.path.join(root, 'data/canonical.json'), 'a', encoding='utf-8') as f:
        f.write('\n')
    print('اتطبّق %d · اتخطى %d' % (len(applied), len(skipped)))
    for eid, why in skipped:
        print('  ✗ %s — %s' % (eid, why))
    return 0 if not skipped else 1


if __name__ == '__main__':
    root = '.' 
    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    sys.exit(main(root, args))
