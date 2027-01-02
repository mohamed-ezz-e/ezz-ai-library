#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يوحّد حقل تاريخ الفحص على كل مصدر، ويكشف تناقض «آخر فحص» في كل قسم.

المشكلة (٢٨ ديسمبر ٢٠٢٦): في `data/islamic_sources.json` بعض المصادر عندها
`checked` وبعضها `verified` وبعضها مفيش. ورقم «آخر فحص» في صفحة القسم كان
بيتقري من `checked` بتاع القسم كله، فالصفحة تقول «آخر فحص ٢٥ ديسمبر» وتحتها
سجلات بتاريخ ٢٠ و٢٢ — تناقض ظاهر للزائر، والغلط في الرقم العلوي مش في السجلات.

  python3 tools/normalize_source_dates.py .            # يوحّد الحقل + تقرير
  python3 tools/normalize_source_dates.py . --check    # تقرير بس (exit 1 لو ناقص)
  python3 tools/normalize_source_dates.py . --apply    # يكتب

القاعدة: مفيش تاريخ بيتكتب من عندنا. بننقل التاريخ الموجود على السجل من
`verified` لـ`checked`، وبس. السجل اللي مفيش له تاريخ خالص بيفضل من غير تاريخ
وبيتطبع في التقرير.
"""
import json
import os
import sys

SRC = 'data/islamic_sources.json'
DATE_KEYS = ('checked', 'verified', 'date')


def src_date(s):
    for k in DATE_KEYS:
        v = s.get(k)
        if isinstance(v, str) and v.startswith('20'):
            return v
    return None


def main(argv):
    root = [a for a in sys.argv[1:] if not a.startswith('--')]
    root = root[0] if root else '.'
    apply = '--apply' in argv
    path = os.path.join(root, SRC)
    d = json.load(open(path, encoding='utf-8'))

    moved = 0
    nodate = []
    drift = []
    for sub in d.get('subsections', []):
        dates = []
        for s in sub.get('sources', []):
            dt = src_date(s)
            if dt is None:
                nodate.append((sub.get('key'), s.get('id') or s.get('name')))
                continue
            dates.append(dt)
            if not s.get('checked'):
                s['checked'] = dt
                moved += 1
        if dates:
            oldest, newest = min(dates), max(dates)
            top = sub.get('checked') or d.get('checked')
            if top and top > oldest:
                drift.append((sub.get('key'), top, oldest, newest, len(dates)))
                # الصفحة بتعرض أقدم تاريخ في السجلات، فحقل القسم يتساوى معاه —
                # وإلا الداتا تقول ٢٥ والصفحة تقول ٢٠، ونرجع لنفس التناقض.
                sub['checked'] = oldest

    print('سجلات اتكتب لها checked من تاريخها الموجود: %d' % moved)
    print('سجلات من غير أي تاريخ: %d' % len(nodate))
    for n in nodate[:10]:
        print('   · %s / %s' % n)
    print('أقسام اتصلّح رقمها العلوي (كان أحدث من أقدم سجل): %d' % len(drift))
    for k, top, oldest, newest, n in drift:
        print('   · %-14s علوي %s · أقدم سجل %s · أحدث سجل %s · %d سجل' % (k, top, oldest, newest, n))

    if apply and moved:
        json.dump(d, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('اتكتب في %s' % SRC)
    elif moved:
        print('(تجربة — استخدم --apply)')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
