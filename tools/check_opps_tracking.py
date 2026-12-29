#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة أرقام /opps/tracking: الرقم الكلي من الفهرس، والموثق من مجموع بنوده.

الصفحة كانت بتقول «موثق الآن (39 فرصة)» وبوابة الفرص فيها ٦٦ — رقمين لنفس
الوعد على الموقع. القرار (٢٩ ديسمبر ٢٠٢٦): الرقمين يفضلوا، بس الفرق يتقال
صريح، والرقم الكلي يفضل مطابق لفهرس البوابة.

    python3 tools/check_opps_tracking.py .        # FAIL لو الأرقام اختلفت
"""
import json
import os
import re
import sys

PAGE = 'opps/tracking.html'
INDEX = 'opps/assets/data/search-index.json'
AR2LAT = {ord(a): str(i) for i, a in enumerate('٠١٢٣٤٥٦٧٨٩')}


def num(s):
    return int(s.translate(AR2LAT))


def main(root='.'):
    page = open(os.path.join(root, PAGE), encoding='utf-8').read()
    idx = json.load(open(os.path.join(root, INDEX), encoding='utf-8'))
    total = len(idx if isinstance(idx, list) else idx.get('records') or idx.get('items') or [])

    m = (re.search(r'متابَعة: ([٠-٩0-9]+) فرصة لها سجل متابعة من ([٠-٩0-9]+)', page)
         or re.search(r'موثق الآن: ([٠-٩0-9]+) فرصة موثّقة من ([٠-٩0-9]+)', page))
    if not m:
        print('FAIL: سطر «موثق الآن: X فرصة موثّقة من Y» مش موجود في %s' % PAGE)
        return 1
    documented, claimed_total = num(m.group(1)), num(m.group(2))
    if claimed_total != total:
        print('FAIL: الصفحة بتقول %d في بوابة الفرص والفهرس فيه %d' % (claimed_total, total))
        return 1

    # مجموع البنود في القائمة لازم يساوي الرقم الموثق
    block = page[page.index('سجل متابعة') if 'سجل متابعة' in page else page.index('موثق الآن'):]
    block = block[:block.index('</ul>')]
    items = [num(x) for x in re.findall(r'<li>([٠-٩0-9]+) ', block)]
    if items and sum(items) != documented:
        print('FAIL: مجموع البنود %s = %d والصفحة بتقول %d موثق'
              % ('+'.join(str(i) for i in items), sum(items), documented))
        return 1
    print('OK: %d موثّقة من %d في البوابة (الفرق %d مذكور صريح)'
          % (documented, total, total - documented))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
