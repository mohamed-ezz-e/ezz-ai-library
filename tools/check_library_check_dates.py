#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تحذير: تاريخ «آخر فحص للروابط» لكل مكتبة — لو عدّى MAX_DAYS بنسمّي المكتبة والتاريخ.

  python3 tools/check_library_check_dates.py .            # تحذير بلا فشل
  python3 tools/check_library_check_dates.py . --strict    # يفشل لو فيه مكتبة قديمة

التاريخ مكتوب بالإيد في data/library_shell.json (ملاحظة كل مكتبة)، وبيقادم بصمت.
البوابة دي تحذير مش فشل: مفيش مكتبة بتتقفل عشان تاريخها قديم، بس مفيش حد بيقول
إنه مش عارف.
"""
import datetime
import json
import os
import re
import sys

MAX_DAYS = 7
MONTHS = {'يناير': 1, 'فبراير': 2, 'مارس': 3, 'أبريل': 4, 'ابريل': 4, 'مايو': 5, 'يونيو': 6,
          'يوليو': 7, 'أغسطس': 8, 'اغسطس': 8, 'سبتمبر': 9, 'أكتوبر': 10, 'اكتوبر': 10,
          'نوفمبر': 11, 'ديسمبر': 12}
PAT = re.compile(r'(\d{1,2})\s+([^\s]+)\s+(\d{4})')


def parse(note):
    m = PAT.search(note or '')
    if not m:
        return None
    d, mon, y = int(m.group(1)), MONTHS.get(m.group(2)), int(m.group(3))
    if not mon:
        return None
    try:
        return datetime.date(y, mon, d)
    except ValueError:
        return None


def main(root, argv):
    strict = '--strict' in argv
    today = datetime.date.today()
    shell = json.load(open(os.path.join(root, 'data/library_shell.json'), encoding='utf-8'))
    stale, unknown = [], []
    for lib in shell.get('libraries') or []:
        name = lib.get('name') or lib.get('path') or '؟'
        dt = parse(lib.get('note'))
        if dt is None:
            unknown.append(name)
            continue
        age = (today - dt).days
        if age > MAX_DAYS:
            stale.append((name, dt.isoformat(), age))
    for name, dt, age in sorted(stale, key=lambda x: -x[2]):
        print('  ⚠ %s — آخر فحص للروابط %s (عدّى %d يومًا، الحد %d)' % (name, dt, age, MAX_DAYS))
    for name in unknown:
        print('  ⚠ %s — تاريخ آخر فحص مش مقروء في library_shell.json' % name)
    if not stale and not unknown:
        print('OK: كل المكتبات اتفحصت خلال %d أيام' % MAX_DAYS)
        return 0
    print('تحذير: %d مكتبة تاريخها قديم · %d بلا تاريخ مقروء (مش فشل)' % (len(stale), len(unknown)))
    return 1 if (strict and (stale or unknown)) else 0


if __name__ == '__main__':
    root = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else '.'
    sys.exit(main(root, sys.argv[1:]))
