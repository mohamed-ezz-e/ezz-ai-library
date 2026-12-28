#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تصدير بطاقة المورد لكل سجل في المكتبة — JSON وCSV من canonical.json.

الحقول: المعرّف · الاسم · القسم · التصنيف الفرعي · الرابط · الترخيص ·
تاريخ الإضافة · تاريخ آخر فحص للرابط · حالة الرابط · نوع المجانية (cost_class).

قاعدة صارمة: أي حقل مش موجود عندنا يطلع **null** — مش سلسلة فاضية ولا
"unknown". اللي بيقرأ الملف يقول «غير محقق» بنفسه؛ إحنا مش بنخترع.

  python3 tools/gen_library_export.py .           # يكتب data/library-export.json + .csv
  python3 tools/gen_library_export.py . --check   # يقارن بس
"""
import csv
import io
import json
import os
import sys

# بطاقة المورد — ٢٢ حقلًا بترتيب المواصفة.
# checked = فحص آلي للرابط (كل السجلات). human_reviewed_at = مراجعة بشرية فعلية
# (٤ سجلات فقط اليوم، والباقي null — الرقم الحقيقي، مش مكمّل بشكل مصطنع).
# tier_kind اتشال من التصدير بقرار ٢٦ ديسمبر؛ الحقل في البيانات ما اتلمسش.
# الوصف العربي مش في التصدير (٢٢ حقل بالظبط): بيظهر على بطاقة الموقع نفسها.
# قاعدة دائمة (٢٦ ديسمبر): أي حقل دليل مايتكتبش غير ومعاه اللينك اللي اتقرا منه.
# evidence بلا source = غير متحقق، وممنوع يتصدّر كأنه دليل. و`checked` (آلي) و
# `human_reviewed_at` (بني آدم) رقمين منفصلين، وممنوع يتجمعوا في رقم واحد.
FIELDS = ('id', 'name', 'sec', 'sub', 'url', 'license', 'added', 'checked', 'link',
          'cost_class', 'cost_source', 'cost_evidence', 'cost_checked', 'cost_reason',
          'card_required', 'signup_required', 'works_in_egypt', 'commercial_use', 'needs_vpn',
          'free_limits', 'arabic_support', 'human_reviewed_at')


def build(root):
    d = json.load(open(os.path.join(root, 'data', 'canonical.json'), encoding='utf-8'))
    rows = []
    for e in d['entries']:
        c = e['views'].get('catalog')
        if not c:
            continue
        row = {}
        # cost_evidence: الدليل اللي classify_cost.py بيكتبه باسم cost_class_evidence
        if not c.get('cost_evidence') and c.get('cost_class_evidence'):
            c = dict(c)
            c['cost_evidence'] = c['cost_class_evidence']
        # قاعدة الدليل (٢٨ ديسمبر): دليل بلا مصدر = غير متحقق، وممنوع يتصدّر
        # كأنه دليل. لو مفيش cost_source، cost_evidence بيطلع null — مش سلسلة
        # من غير لينك وراها.
        if not str(c.get('cost_source') or '').startswith('http'):
            c = dict(c)
            c['cost_evidence'] = None
        c.setdefault('human_reviewed_at', c.get('reviewed_at'))
        if 'arabic_support' not in c:
            la = c.get('lang_ar')
            c['arabic_support'] = None if not la else ('العربية' in la)
        for f in FIELDS:
            v = c.get(f)
            if v in ('', 'unknown', 'unrecorded'):
                v = None
            row[f] = v
        rows.append(row)
    rows.sort(key=lambda r: (r.get('sec') or '', r.get('id') or ''))
    return rows


def main(argv):
    root = [a for a in argv[1:] if not a.startswith('--')]
    root = root[0] if root else '.'
    check = '--check' in argv
    rows = build(root)
    payload = {'generated': json.load(open(os.path.join(root, 'data', 'stats.json'), encoding='utf-8')).get('as_of'),
               'note': 'بطاقة المورد لكل سجل. الحقل غير الموجود عندنا = null، مش سلسلة فاضية ولا "unknown".',
               'count': len(rows), 'fields': list(FIELDS), 'items': rows}
    js = json.dumps(payload, ensure_ascii=False, indent=1) + '\n'
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(FIELDS), lineterminator='\n')
    w.writeheader()
    for r in rows:
        w.writerow({k: ('' if r.get(k) is None else r.get(k)) for k in FIELDS})
    cs = buf.getvalue()
    jp = os.path.join(root, 'data', 'library-export.json')
    cp = os.path.join(root, 'data', 'library-export.csv')
    if check:
        ok = (os.path.exists(jp) and open(jp, encoding='utf-8').read() == js
              and os.path.exists(cp) and open(cp, encoding='utf-8').read() == cs)
        print('PASS library export up to date' if ok else 'FAIL library export out of date')
        return 0 if ok else 1
    open(jp, 'w', encoding='utf-8').write(js)
    open(cp, 'w', encoding='utf-8').write(cs)
    print('wrote data/library-export.json + .csv (%d records)' % len(rows))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
