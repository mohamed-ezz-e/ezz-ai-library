# -*- coding: utf-8 -*-
"""حارس الصفات: أي صفة بتقول حاجة عن السجل لازم تكون مسنودة بـsource + evidence + checked.

«unknown» مش صفة — دي علامة «مش عارف»، فمش محتاجة دليل ومش بتتطبع.
الخروج: 0 = تمام · 1 = فيه صفة بلا دليل · 3 = مش قادر أقيس (الملف مش مقروء).
"""
import json, sys
ATTRS = ('works_in_egypt', 'signup_required', 'card_required', 'commercial_use', 'needs_vpn')
EMPTY = {'', 'unknown', 'n/a', 'na', '-', '—', 'none', 'null'}
CANON = sys.argv[1] if len(sys.argv) > 1 else 'data/canonical.json'
try:
    d = json.load(open(CANON, encoding='utf-8'))
    entries = d['entries']
except Exception as e:
    print('مش قادر — %s' % e)
    sys.exit(3)
bad = []
checked = 0
for e in entries:
    v = (e.get('views') or {}).get('catalog')
    if not v:
        continue
    for f in ATTRS:
        val = str(v.get(f) or '').strip()
        if val.lower() in EMPTY:
            continue
        checked += 1
        src = str(v.get(f + '_source') or '')
        ev = str(v.get(f + '_evidence') or '').strip()
        chk = v.get(f + '_checked') or ''
        miss = [n for n, ok in (('source', src.startswith('http')), ('evidence', bool(ev)), ('checked', bool(chk))) if not ok]
        if miss:
            bad.append((v.get('id') or e.get('eid'), f, val, ','.join(miss)))
print('صفات معلنة: %d · بلا دليل: %d' % (checked, len(bad)))
for b in bad[:40]:
    print('  %s · %s = %s · ناقص: %s' % b)
if bad:
    print('FAIL — %d صفة بلا دليل' % len(bad))
    sys.exit(1)
print('OK — كل صفة معلنة مسنودة بدليل')
