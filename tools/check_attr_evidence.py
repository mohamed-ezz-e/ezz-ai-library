#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة حقول البطاقة: أي قيمة لازم معاها جملة + لينك + تاريخ، وإلا null.

  python3 tools/check_attr_evidence.py .           # فحص (FAIL لو فيه مخالفة)
  python3 tools/check_attr_evidence.py . --report  # سرد بلا فشل
  python3 tools/check_attr_evidence.py . --freeze  # تجميد القيم القديمة

الحقول الستة: card_required · signup_required · works_in_egypt ·
commercial_use · needs_vpn · arabic_support.

القاعدة (٢٨ ديسمبر ٢٠٢٦): قيمة على بطاقة من غير جملة من صفحة المصدر = ادعاء.
فكل قيمة لازم يكون معاها:
    <field>_source   لينك http اتقرأ فعلًا
    <field>_evidence الجملة اللي اتقرأت (≤١٤٠ حرف)
    <field>_checked  تاريخ القراءة
القيمة اللي مش مسنودة بتتشال (null) — مش بتتصلّح بكلام من عندنا.

القيم القديمة اللي اتكتبت قبل القاعدة ومفيهاش دليل بتتجمّد في
data/attr_evidence_baseline.json (الرقم لازم ينزل)، وأي قيمة **جديدة** من غير
دليل = FAIL.
"""
import json
import os
import sys

CANON = 'data/canonical.json'
BASELINE = 'data/attr_evidence_baseline.json'
FIELDS = ('card_required', 'signup_required', 'works_in_egypt',
          'commercial_use', 'needs_vpn', 'arabic_support')
MAX_EV = 140


def load_baseline(root):
    try:
        d = json.load(open(os.path.join(root, BASELINE), encoding='utf-8'))
        return set(d.get('entries') or [])
    except (OSError, ValueError):
        return set()


def main(argv):
    root = [a for a in sys.argv[1:] if not a.startswith('--')]
    root = root[0] if root else '.'
    report = '--report' in argv
    freeze = '--freeze' in argv
    baseline = load_baseline(root)

    can = json.load(open(os.path.join(root, CANON), encoding='utf-8'))
    fails, legacy = [], []
    set_count = {f: 0 for f in FIELDS}
    ev_count = {f: 0 for f in FIELDS}
    for e in can['entries']:
        v = (e.get('views') or {}).get('catalog') or {}
        if not v:
            continue
        eid = e.get('eid') or '?'
        for f in FIELDS:
            if v.get(f) is None:
                continue
            # «unknown» تصريح بعدم المعرفة، مش ادعاء — فمش محتاج دليل.
            # أي قيمة حقيقية (required / not_required …) لازم دليل زي ما هي.
            if str(v.get(f)).strip() in ('unknown', 'غير محدد', ''):
                continue
            set_count[f] += 1
            src = str(v.get(f + '_source') or '')
            ev = str(v.get(f + '_evidence') or '')
            chk = str(v.get(f + '_checked') or '')
            ok = src.startswith('http') and ev and chk
            if ok:
                ev_count[f] += 1
                if len(ev) > MAX_EV:
                    fails.append('%s.%s: الدليل %d حرف (السقف %d)' % (eid, f, len(ev), MAX_EV))
                continue
            key = '%s.%s' % (eid, f)
            if key in baseline:
                legacy.append(key)
            else:
                fails.append('%s: قيمة من غير دليل (source=%r evidence=%r checked=%r)'
                             % (key, src, ev[:40], chk))

    print('حقول البطاقة — قيم مسنودة بدليل:')
    for f in FIELDS:
        print('  %-16s مسنود %-4d من %-4d' % (f, ev_count[f], set_count[f]))

    if freeze:
        keys = sorted(set(legacy + [x.split(':')[0] for x in fails]))
        json.dump({'note': 'قيم قديمة مكتوبة قبل قاعدة الدليل — القائمة لازم تنزل. '
                           'أي قيمة جديدة من غير جملة+لينك+تاريخ = FAIL.',
                   'frozen_at': '2026-12-28', 'count': len(keys), 'entries': keys},
                  open(os.path.join(root, BASELINE), 'w', encoding='utf-8'),
                  ensure_ascii=False, indent=1)
        print('اتجمّد %d قيمة في %s' % (len(keys), BASELINE))
        return 0

    if legacy:
        print('  (قائمة مجمّدة: %d قيمة قديمة من غير دليل — الرقم لازم ينزل)' % len(legacy))
    if fails:
        print('FAIL — %d قيمة من غير دليل:' % len(fails))
        for x in fails[:25]:
            print('  ' + x)
        if len(fails) > 25:
            print('  ... و%d كمان' % (len(fails) - 25))
        return 1
    if not report:
        print('OK: كل قيمة على بطاقة مسنودة بجملة ولينك وتاريخ')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
