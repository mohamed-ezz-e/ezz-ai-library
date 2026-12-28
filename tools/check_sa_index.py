#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة: فهرس البحث (data/sa-index.json) لازم يطابق الداتا الحقيقية.

السبب (٢٨ ديسمبر): المولّد gen_sa_index.py كان بيتشغّل بالإيد وبرّه chain.py،
فالفهرس فضل ٧٨١/٦٠ والصفحة بتعلن أرقام قديمة، والفرق كان بالظبط السجلات
اللي اتضافت في نفس اليوم. نفس عيب /r/ — مولّد برّه السلسلة.

الاستخدام: python3 tools/check_sa_index.py .
خروم: 0 مطابق · 1 فيه نقص/زيادة · 3 مش قادر أقيس (ملف ناقص أو تالف)
"""
import json
import sys
import os


def load(root, rel):
    p = os.path.join(root, rel)
    if not os.path.exists(p):
        print('CANNOT MEASURE: %s مش موجود' % rel)
        sys.exit(3)
    try:
        with open(p, encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print('CANNOT MEASURE: %s تالف (%s)' % (rel, e))
        sys.exit(3)


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    idx = load(root, 'data/sa-index.json')
    res = load(root, 'resources.json')
    stats = load(root, 'data/stats.json')
    life = load(root, 'data/life_services.json')

    lib = stats.get('library') or {}
    opps_stats = None
    for b in (stats.get('libraries') or {}).get('breakdown') or []:
        if b.get('id') == 'opps':
            opps_stats = b.get('resources')
    if opps_stats is None:
        print('CANNOT MEASURE: stats.json مالوش breakdown/opps')
        sys.exit(3)

    want = {
        'resources': (len(res.get('resources') or []), len(idx.get('resources') or [])),
        'opps': (opps_stats, len(idx.get('opps') or [])),
        'services': (len((life.get('services') if isinstance(life, dict) else life) or []),
                     len(idx.get('services') or [])),
    }
    bad = 0
    for k, (expected, got) in want.items():
        ok = expected == got
        print('%-10s expected=%-5s index=%-5s %s' % (k, expected, got, 'OK' if ok else 'MISMATCH'))
        if not ok:
            bad += 1
    if bad:
        print('فهرس البحث قديم — شغّل: python3 tools/gen_sa_index.py')
        return 1
    print('فهرس البحث مطابق للداتا')
    return 0


if __name__ == '__main__':
    sys.exit(main())
