# -*- coding: utf-8 -*-
"""حارس الصفات: أي صفة بتقول حاجة عن السجل لازم تكون مسنودة بـsource + evidence + checked.

«unknown» مش صفة — دي علامة «مش عارف»، فمش محتاجة دليل ومش بتتطبع.
الخروج: 0 = تمام · 1 = فيه صفة بلا دليل · 3 = مش قادر أقيس (الملف مش مقروء).
"""
import json, sys
ATTRS = ('works_in_egypt', 'signup_required', 'commercial_use', 'needs_vpn')
COST_AR = {'free':'مجاني','free_partial':'مجاني جزئيًا','paid':'مدفوع','conditional':'مجاني بشروط','unknown':''}
# صياغات مقبولة لنفس الكود: النص هو الحقيقة (قرار ٢٩ ديسمبر)، والبوابة لازم
# تعرف تعبّر عن «مجاني بحدود» بدل ما تجبر حد يكتب «مجاني جزئيًا» وهو أعم.
COST_AR_ALIASES = {'free_partial': ('مجاني جزئيًا', 'مجاني بحدود')}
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
# وسم التكلفة مصدره `cost` بس — مش `cost_ar` المكتوب ولا `tier` ولا نموذج العمل.
for e in entries:
    v = (e.get('views') or {}).get('catalog')
    if not v: continue
    code = (v.get('cost') or 'unknown')
    if code not in COST_AR:
        bad.append((v.get('id'), 'cost', code, 'كود مش في جدول التكلفة'))
        continue
    want = COST_AR[code]
    got = str(v.get('cost_ar') or '').strip()
    # unknown = «مش عارف»: السطر اللي فيه ملاحظة للقارئ («السعر غير مؤكد — راجع
    # الموقع») مش ادعاء سعر، فمش بيتقارن بوسم.
    if code == 'unknown':
        continue
    allowed = COST_AR_ALIASES.get(code, (want,))
    # (٢ يناير ٢٠٢٧) «مجاني» لازم معاها حدّها. السجل اللي سقفه مش منشور لابله
    # «مجاني بسقف غير معلن» — والاسم ده مسموح بكود free بشرط cost_cap=unstated.
    if code == 'free' and str(v.get('cost_cap') or '').strip() == 'unstated':
        allowed = tuple(allowed) + ('مجاني بسقف غير معلن',)
    if got and got not in allowed:
        bad.append((v.get('id'), 'cost_ar', got, 'لازم يكون %s' % (' أو '.join(a for a in allowed if a) or '(فاضي)')))

# الطباعة بعد الفحصين مع بعض: قبل كده كانت بينهم، فأي عيب في جدول التكلفة
# كان بيطلع «FAIL — 1 صفة بلا دليل» من غير ما يقول أنهي صفة ولا أنهي سجل
# (اتكشف ٢٩ ديسمبر). الرسالة لازم تسمّي السجل والصفة والسبب.
print('صفات معلنة: %d · بلا دليل: %d' % (checked, len(bad)))
for b in bad[:40]:
    print('  %s · %s = %s · ناقص: %s' % b)
if bad:
    print('FAIL — %d صفة/وسم محتاج دليل: %s' % (
        len(bad), ' · '.join('%s/%s' % (b[0], b[1]) for b in bad[:8])))
    sys.exit(1)
print('OK — كل صفة معلنة مسنودة بدليل')
