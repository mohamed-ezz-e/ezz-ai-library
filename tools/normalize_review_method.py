#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يوحّد `review_method` على القرار النهائي (٢ يناير ٢٠٢٧): مفيش مراجعين بشر.

  python3 tools/normalize_review_method.py            # يطبّق
  python3 tools/normalize_review_method.py --check    # يقول بس

القاعدة:
  • السجل اللي عنده دليل كامل (evidence_url + evidence_excerpt + evidence_checked
    بطول ١٠) بيتحوّل لـautomated — لأن مفيش مراجعة بشرية حصلت فعلًا، والوسم
    «human» كان ادعاءً مش حقيقي.
  • `reviewed_by` اللي فيه اسم مش في القائمة المعتمدة بيتشال (توثيق اختياري
    ومضلّل، مش شرط فشل).
  • السجل اللي دليله ناقص مايتلمسش — الحارس هو اللي بيبلّغ عنه.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CANON = os.path.join(ROOT, 'data', 'canonical.json')
APPROVED = {'وكيل المصادر'}


def full_evidence(rec):
    return (bool((rec.get('evidence_url') or '').strip())
            and bool((rec.get('evidence_excerpt') or '').strip())
            and len((rec.get('evidence_checked') or '').strip()) == 10)


def main(argv):
    check = '--check' in argv
    can = json.load(open(CANON, encoding='utf-8'))
    changed = 0
    dropped = 0
    for e in can.get('entries', []):
        rec = (e.get('views') or {}).get('catalog')
        if not rec:
            continue
        by = (rec.get('reviewed_by') or '').strip()
        if by and by not in APPROVED:
            dropped += 1
            if not check:
                rec.pop('reviewed_by', None)
        method = (rec.get('review_method') or '').strip().lower()
        if method != 'automated' and full_evidence(rec):
            changed += 1
            if not check:
                rec['review_method'] = 'automated'
    if check:
        print('هيتحوّل لـautomated: %d · هيتشال منه reviewed_by: %d' % (changed, dropped))
        return 0
    if changed or dropped:
        json.dump(can, open(CANON, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('اتحوّل لـautomated: %d · اتشال reviewed_by: %d' % (changed, dropped))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
