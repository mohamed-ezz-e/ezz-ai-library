#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تقييم داخلي لكل سجل من ١٠٠ نقطة — بالوزنات المنصوصة في برومبت المكتبة.

الوزنات (البرومبت التنفيذي): الموثوقية ٢٠ · جودة المحتوى ١٥ · القيمة المجانية ١٥ ·
سهولة الاستخدام ١٠ · ملاءمة الجمهور العربي ١٠ · الخصوصية والأمان ١٠ ·
الاستمرارية ٥ · وضوح الترخيص ٥ · توافق الهاتف ٥ · القيمة العملية ٥.

قاعدة أساسية (قرار main ٣١ ديسمبر): **المعيار اللي مالهوش حقل بيانات بيتكتب
«غير مقيمة» وميتحسبش بصفر**. النتيجة بتتطبّع على مجموع أوزان المعايير اللي
اتقاست فعلًا، والملف بيقول كام وزن اتقاس من ١٠٠ — عشان الرقم مايبقاش ادعاء.

التقييم **داخلي**: بيتكتب في data/record_scores.json، ومش بيتعرض على بطاقة
المورد. اللي بيظهر للزائر هو المنهجية والتوزيع على /numbers.

  python3 tools/score_records.py            # يكتب الملف ويطبع ملخص
  python3 tools/score_records.py --check    # 0 = مطابق · 1 = محتاج تحديث
"""
import json
import os
import sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CANON = os.path.join(ROOT, 'data', 'canonical.json')
OUT = os.path.join(ROOT, 'data', 'record_scores.json')
TODAY = date(2026, 12, 31)

CRITERIA = [
    ('reliability', 'الموثوقية', 20),
    ('content', 'جودة المحتوى', 15),
    ('free_value', 'القيمة المجانية', 15),
    ('usability', 'سهولة الاستخدام', 10),
    ('arabic_fit', 'ملاءمة الجمهور العربي', 10),
    ('privacy', 'الخصوصية والأمان', 10),
    ('continuity', 'الاستمرارية', 5),
    ('license', 'وضوح الترخيص', 5),
    ('mobile', 'توافق الهاتف', 5),
    ('practical', 'القيمة العملية', 5),
]
WEIGHT = {k: w for k, _, w in CRITERIA}


def days_since(iso):
    try:
        y, m, d = (int(x) for x in str(iso)[:10].split('-'))
        return (TODAY - date(y, m, d)).days
    except Exception:
        return None


def score_reliability(v):
    st = str(v.get('st') or '')
    if 'تم التحقق' in st:
        return 20
    if 'مراجعة' in st:
        return 10
    if 'مرفوض' in st:
        return 0
    return None                      # مفيش حالة تحقق مسجّلة → غير مقيمة


def score_content(v):
    d = str(v.get('d') or '').strip()
    if not d:
        return None                  # وصف فاضي = مفيش بيانات، مش صفر
    n = len(d)
    if n >= 120:
        return 15
    if n >= 60:
        return 11
    if n >= 20:
        return 7
    return 4


def score_free(v):
    f = str(v.get('f') or '')
    if 'مجاني بالكامل' in f:
        return 15
    if 'بدون تسجيل' in f:
        return 14
    if 'خطة مجانية' in f or 'خطة مجاني' in f:
        return 11
    if 'بتسجيل' in f or 'بالتسجيل' in f:
        return 10
    if 'محدود' in f:
        return 7
    if 'مدفوع' in f:
        return 0
    return None                      # «غير محقق» أو فاضي → غير مقيمة


def score_arabic(v):
    l = str(v.get('l') or '')
    if 'عربي' in l and 'إنجليزي' in l:
        return 8
    if 'عربي' in l:
        return 10
    if 'إنجليزي' in l:
        return 4
    return None


def score_continuity(v):
    d = days_since(v.get('chk'))
    if d is None:
        return None
    if d <= 30:
        return 5
    if d <= 90:
        return 3
    return 1


def score_license(v):
    lic = v.get('license') or v.get('lic')
    if not lic:
        return None                  # مفيش حقل ترخيص → غير مقيمة
    return 5


def score(v):
    parts = {
        'reliability': score_reliability(v),
        'content': score_content(v),
        'free_value': score_free(v),
        'usability': None,
        'arabic_fit': score_arabic(v),
        'privacy': None,
        'continuity': score_continuity(v),
        'license': score_license(v),
        'mobile': None,
        'practical': None,
    }
    measured = {k: p for k, p in parts.items() if p is not None}
    got = sum(measured.values())
    possible = sum(WEIGHT[k] for k in measured)
    return parts, got, possible, (round(got * 100.0 / possible) if possible else None)


def build():
    with open(CANON, encoding='utf-8') as fh:
        data = json.load(fh)
    rows = []
    for e in data.get('entries', []):
        views = e.get('views') or {}
        v = views.get('library') or views.get('catalog') or {}
        if not v:
            continue
        parts, got, possible, norm = score(v)
        rows.append({
            'id': e['eid'],
            'score': norm,
            'points': got,
            'possible': possible,
            'measured': sorted(k for k, p in parts.items() if p is not None),
            'not_measured': sorted(k for k, p in parts.items() if p is None),
        })
    scored = [r for r in rows if r['score'] is not None]
    bands = {'90-100': 0, '75-89': 0, '60-74': 0, '0-59': 0}
    for r in scored:
        s = r['score']
        bands['90-100' if s >= 90 else '75-89' if s >= 75 else '60-74' if s >= 60 else '0-59'] += 1
    return {
        'kind': 'ezz-record-scores',
        'note': 'تقييم داخلي بالوزنات المنصوصة في برومبت المكتبة. المعيار بلا حقل بيانات = غير مقيمة ومش محسوب بصفر.',
        'as_of': TODAY.isoformat(),
        'criteria': [{'key': k, 'name': ar, 'weight': w} for k, ar, w in CRITERIA],
        'records': len(rows),
        'scored': len(scored),
        'unscored': len(rows) - len(scored),
        'bands': bands,
        'max_possible_measured': max((r['possible'] for r in scored), default=0),
        'rows': sorted(rows, key=lambda r: (r['score'] is None, -(r['score'] or 0), r['id'])),
    }


def main(argv):
    data = build()
    text = json.dumps(data, ensure_ascii=False, indent=1)
    old = open(OUT, encoding='utf-8').read() if os.path.exists(OUT) else None
    if '--check' in argv:
        if (old or '').strip() != text.strip():
            print('FAIL: data/record_scores.json قديم — شغّل python3 tools/score_records.py')
            return 1
        print('OK: تقييم السجلات مطابق للبيانات')
        return 0
    with open(OUT, 'w', encoding='utf-8') as fh:
        fh.write(text + '\n')
    print('سجلات: %d · اتقيّمت: %d · بلا تقييم: %d · أقصى وزن مقيس: %d/100'
          % (data['records'], data['scored'], data['unscored'], data['max_possible_measured']))
    print('توزيع:', data['bands'])
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
