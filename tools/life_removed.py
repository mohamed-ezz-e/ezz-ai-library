#!/usr/bin/env python3
"""Record a service removed from the life directory.

    python3 tools/life_removed.py list
    python3 tools/life_removed.py add --id LIF-012 --name 'اسم الخدمة' \
        --reason 404 --date 2026-12-26 --note 'الرابط رجع 404'

The spec asks for a removal log, and the live directory had none: services
disappeared from data/life_services.json with nothing left behind saying when
or why. Every removal appends here, before or together with the edit that
removes the service. Reasons are the three the spec names: 404, جهة غير
متحققة, مكررة.
"""
import json
import sys
from datetime import date

PATH = 'data/life_removed.json'
REASONS = ('404', 'جهة غير متحققة', 'مكررة')


def main(argv):
    with open(PATH, encoding='utf-8') as f:
        log = json.load(f)

    if not argv or argv[0] == 'list':
        rows = log.get('removed', [])
        print('المشال: %d · السجل بيبدأ من %s' % (len(rows), log.get('not_recorded_before', '?')))
        for r in rows:
            print('  %s · %s · %s · %s' % (r['id'], r['name'], r['removed_on'], r['reason']))
        return 0

    if argv[0] != 'add':
        raise SystemExit('usage: life_removed.py [list | add --id ID --name NAME --reason R]')

    def opt(flag, required=True, default=None):
        if flag in argv:
            return argv[argv.index(flag) + 1]
        if required:
            raise SystemExit('missing %s' % flag)
        return default

    eid = opt('--id')
    name = opt('--name')
    reason = opt('--reason')
    if reason not in REASONS:
        raise SystemExit('reason must be one of: %s' % ' · '.join(REASONS))
    if any(r['id'] == eid for r in log.get('removed', [])):
        raise SystemExit('already recorded as removed: %s' % eid)

    log.setdefault('removed', []).append({
        'id': eid,
        'name': name,
        'removed_on': opt('--date', required=False, default=date.today().isoformat()),
        'reason': reason,
        'note': opt('--note', required=False, default=''),
    })
    with open(PATH, 'w', encoding='utf-8') as f:
        json.dump(log, f, ensure_ascii=False, indent=1)
    print('سُجّل شيل %s (%s) — %s' % (eid, name, reason))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
