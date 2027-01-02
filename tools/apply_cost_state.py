#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يطبّق تصنيف المجانية بثمان حالات (+U) على السجلات، ويحسب التوزيع والتغييرات.

  python3 tools/apply_cost_state.py . --report            # توزيع فقط، بلا كتابة
  python3 tools/apply_cost_state.py . --sample 50         # توزيع على عيّنة
  python3 tools/apply_cost_state.py . --write             # يكتب cost_state في canonical

الحالات: A مجاني بالكامل · B مجاني بدون تسجيل · C مجاني مع تسجيل · D مجاني بحدود ·
E مفتوح المصدر · F مفتوح الوصول · G تجربة مؤقتة · H مدفوع · U غير محسوم.
المصدر: حقول السجل نفسها (cost · cost_class · license · card_required) — مفيش تخمين.
"""
import argparse
import collections
import io
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
from score_records import COST_STATES, cost_state  # noqa: E402

# الحالات اللي بتتحسب «مجاني» في العرض القديم
FREE_OLD = {'free'}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('root', nargs='?', default='.')
    ap.add_argument('--write', action='store_true')
    ap.add_argument('--sample', type=int, default=0)
    a = ap.parse_args()

    path = os.path.join(a.root, 'data/canonical.json')
    canon = json.load(io.open(path, encoding='utf-8'))
    rows = [(e['eid'], e.get('views', {}).get('catalog') or {}) for e in canon.get('entries', [])]
    rows = [(eid, r) for eid, r in rows if r]

    sample = rows[:a.sample] if a.sample else rows
    dist = collections.Counter()
    changed = []
    became_u = []
    for eid, r in sample:
        st, why = cost_state(r)
        dist[st] += 1
        old_cost = (r.get('cost') or '').strip()
        if r.get('cost_state') != st:
            changed.append((eid, r.get('cost_state'), st, old_cost))
        if st == 'U' and old_cost in FREE_OLD:
            became_u.append((eid, r.get('name'), old_cost, r.get('cost_class')))

    print('السجلات: %d%s' % (len(sample), ' (عيّنة)' if a.sample else ''))
    for k in 'ABCDEFGHU':
        if dist[k]:
            print('  %s %-22s %4d' % (k, COST_STATES[k], dist[k]))
    print('اتغيّر تصنيفه:', len(changed))
    print('بقى U وكان مجاني:', len(became_u))
    for row in became_u[:8]:
        print('   ', row[0], '|', str(row[1])[:30], '| cost=', row[2], '| cost_class=', row[3])

    if a.write:
        n = 0
        for eid, r in rows:
            st, _ = cost_state(r)
            if r.get('cost_state') != st:
                r['cost_state'] = st
                n += 1
        io.open(path, 'w', encoding='utf-8').write(json.dumps(canon, ensure_ascii=False, indent=1) + '\n')
        print('اتكتب cost_state على %d سجل' % n)
    return 0


if __name__ == '__main__':
    sys.exit(main())
