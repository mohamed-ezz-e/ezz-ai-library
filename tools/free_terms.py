#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""حقول حدود المجانية — سكيما وقاعدة أهلية، بلا تخمين.

  python3 tools/free_terms.py . --backfill-unknown   # يحط unknown وrecheck_by للسجلات الناقصة
  python3 tools/free_terms.py . --report             # تغطية الحقول
  python3 tools/free_terms.py . --check              # يفشل لو فيه قيمة خارج القوائم
  python3 tools/free_terms.py --selftest

الحقول (في views.catalog):
  free_limits    نص مكتوب بالأرقام زي «٥٠٠٠ طلب شهريًا» — أو فاضي لو مش معروف
  card_required  no | yes | unknown   ← الافتراضي unknown، وممنوع تتخمّن
  tier_kind      permanent | trial | credit | unknown
  recheck_by     تاريخ إعادة فحص التكلفة = آخر فحص للرابط + ٩٠ يومًا

قاعدة الأهلية (زي free-for.dev): الخطة المجانية مش تجربة، ولو محدودة بوقت لازم سنة على الأقل.
السجل اللي مش متأكدين منه بيفضل unknown — وده مقصود: unknown معلومة صادقة، والتخمين كدبة.
"""
import datetime
import json
import os
import sys

CARD = {"no", "yes", "unknown"}
TIER = {"permanent", "trial", "credit", "unknown"}
RECHECK_DAYS = 90


def parse_date(s):
    try:
        return datetime.date.fromisoformat((s or '')[:10])
    except ValueError:
        return None


def recheck_for(checked):
    d = parse_date(checked)
    if not d:
        return None
    return (d + datetime.timedelta(days=RECHECK_DAYS)).isoformat()


def records(canon):
    for e in canon.get('entries', []):
        rec = (e.get('views') or {}).get('catalog')
        if rec:
            yield e.get('eid'), rec


def backfill(canon):
    n = 0
    for eid, rec in records(canon):
        touched = False
        if rec.get('card_required') not in CARD:
            rec['card_required'] = 'unknown'
            touched = True
        if rec.get('tier_kind') not in TIER:
            rec['tier_kind'] = 'unknown'
            touched = True
        rb = recheck_for(rec.get('checked'))
        if rb and rec.get('recheck_by') != rb:
            rec['recheck_by'] = rb
            touched = True
        if touched:
            n += 1
    return n


def check(canon):
    bad = []
    for eid, rec in records(canon):
        cr = rec.get('card_required')
        tk = rec.get('tier_kind')
        if cr is not None and cr not in CARD:
            bad.append((eid, 'card_required', cr))
        if tk is not None and tk not in TIER:
            bad.append((eid, 'tier_kind', tk))
        fl = rec.get('free_limits')
        if fl and len(str(fl)) > 160:
            bad.append((eid, 'free_limits طويلة', len(str(fl))))
    return bad


def report(canon):
    import collections
    cr = collections.Counter()
    tk = collections.Counter()
    fl = 0
    rb = 0
    total = 0
    for eid, rec in records(canon):
        total += 1
        cr[rec.get('card_required') or '—'] += 1
        tk[rec.get('tier_kind') or '—'] += 1
        if rec.get('free_limits'):
            fl += 1
        if rec.get('recheck_by'):
            rb += 1
    print('سجلات: %d' % total)
    print('card_required: ' + ' · '.join('%s=%d' % kv for kv in cr.most_common()))
    print('tier_kind: ' + ' · '.join('%s=%d' % kv for kv in tk.most_common()))
    print('free_limits مكتوبة: %d · recheck_by محسوب: %d' % (fl, rb))
    return total, cr, tk, fl, rb


def selftest():
    canon = {'entries': [
        {'eid': 'A-1', 'views': {'catalog': {'checked': '2026-12-01'}}},
        {'eid': 'A-2', 'views': {'catalog': {'checked': '2026-11-11', 'card_required': 'no',
                                             'tier_kind': 'permanent', 'free_limits': '٥٠٠٠ طلب شهريًا'}}},
        {'eid': 'A-3', 'views': {'catalog': {'card_required': 'maybe'}}},
    ]}
    n = backfill(canon)
    assert n == 3, n   # A-1 وA-3 اتملوا، وA-2 أخد recheck_by بس
    by = {e['eid']: e['views']['catalog'] for e in canon['entries']}
    assert by['A-1']['card_required'] == 'unknown' and by['A-1']['tier_kind'] == 'unknown'
    assert by['A-1']['recheck_by'] == '2027-03-01', by['A-1']['recheck_by']   # 2026-12-01 + 90
    assert by['A-2']['card_required'] == 'no', 'قيمة معروفة اتلمست'
    assert by['A-2']['recheck_by'] == '2027-02-09', by['A-2']['recheck_by']
    assert by['A-3']['card_required'] == 'unknown', 'قيمة خارج القائمة مااتصلحتش'
    bad = check(canon)
    assert bad == [], bad
    by['A-2']['tier_kind'] = 'freemium'
    assert check(canon) == [('A-2', 'tier_kind', 'freemium')], check(canon)
    print('selftest OK — unknown افتراضي، recheck_by +90، والقيم الغلط بتفشل')
    return 0


def main(root, argv):
    if '--selftest' in argv:
        return selftest()
    path = os.path.join(root, 'data/canonical.json')
    canon = json.load(open(path, encoding='utf-8'))
    if '--backfill-unknown' in argv:
        n = backfill(canon)
        json.dump(canon, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('اتحدّث %d سجلًا (unknown افتراضي + recheck_by)' % n)
    if '--report' in argv:
        report(canon)
        return 0
    bad = check(canon)
    for eid, field, val in bad[:10]:
        print('  ✗', eid, field, val)
    if bad and '--check' in argv:
        print('::error::%d قيمة خارج القوائم' % len(bad))
        return 1
    print('فحص الحقول: %d مخالفة' % len(bad))
    return 0


if __name__ == '__main__':
    sys.exit(main('.', sys.argv[1:]))
