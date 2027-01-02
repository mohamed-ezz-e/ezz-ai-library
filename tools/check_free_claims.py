#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة: ممنوع «مجاني» بلا حدّها.

قاعدة ٢ يناير ٢٠٢٧ (مراجعة المحتوى): أي سجل بيقول «مجاني» لازم يكون معاه حدّه
(سقف/خطة/شرط) أو اللابل المؤهَّل «مجاني بسقف غير معلن» (cost_cap=unstated).

بترجع ١ لو فيه سجل بيقول «مجاني» من غير حدّ ومن غير التأهيل، و٣ لو الملف
مش مقروء (يعني مش قادر أقيس — مش نجاح).
"""
import io
import json
import os
import re
import sys

CANON = 'data/canonical.json'
CAP_MARK = re.compile(r'(\d|\$|€|سقف|خطة|بحدود|حدّ|\bحد\b)')


def main(argv):
    root = [a for a in argv[1:] if not a.startswith('--')]
    root = root[0] if root else '.'
    try:
        d = json.load(io.open(os.path.join(root, CANON), encoding='utf-8'))
        entries = d['entries']
    except Exception as e:  # noqa: BLE001
        print('مش قادر أقرا %s — %s' % (CANON, e))
        return 3
    checked = 0
    bad = []
    qualified = 0
    with_cap = 0
    for e in entries:
        v = (e.get('views') or {}).get('catalog')
        if not v:
            continue
        cost = v.get('cost') or ''
        cap = str(v.get('cost_cap') or '').strip()
        label = str(v.get('cost_ar') or '').strip()
        # «مجاني» المطلق بس. «مجاني جزئيًا» و«مجاني بشروط» و«مجاني بحدود»
        # كلها بتقول حدّها في نصها، فمش داخلة الفحص.
        claims_free = (cost == 'free') or (label == 'مجاني')
        if not claims_free:
            continue
        checked += 1
        if cap == 'unstated':
            qualified += 1
            if label == 'مجاني':
                bad.append((v.get('id'), 'cost_ar', '«مجاني» والسقف مش معلن — لازم «مجاني بسقف غير معلن»'))
            continue
        if cap:
            with_cap += 1
            continue
        s = ' '.join(str(v.get(k) or '') for k in ('cost_reason', 'cost_evidence'))
        if CAP_MARK.search(s):
            with_cap += 1
            continue
        bad.append((v.get('id'), 'cost_cap', 'مجاني بلا حدّ منشور ولا cost_cap'))
    print('سجلات بتقول «مجاني»: %d · مؤهّلة (سقف غير معلن): %d · معاها حدّ: %d · عيب: %d'
          % (checked, qualified, with_cap, len(bad)))
    for b in bad[:40]:
        print('  %s · %s · %s' % b)
    if bad:
        print('FAIL — «مجاني» بلا حدّ: %d سجل' % len(bad))
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
