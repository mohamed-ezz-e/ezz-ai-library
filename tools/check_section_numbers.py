#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يتأكد إن «القسم X من Y» في كل صفحة قسم بتقول العدد الحقيقي للأقسام.

السبب (٢٩ ديسمبر ٢٠٢٦): ٢٥ صفحة كانت بتقول «من ٢٥» وصفحة واحدة «من ٢٦»،
والفهرس فيه ٢٦ قسمًا. الرقم كان مكتوب بالإيد ومكرر في `catalog.js` كـ`||25`،
فأي قسم جديد كان بيخلّي الصفحات تكدب على الزائر من غير ما حد ياخد باله.

البوابة بتفشل لو:
  - العدد المعلن في أي صفحة ≠ عدد صفحات `catalog/s/*.html`
  - `data-total` ناقص أو مختلف عن العدد الحقيقي
  - الرقم في `catalog/assets/catalog.js` مكتوب بالإيد (`||25` أو ما شابه)

    python3 tools/check_section_numbers.py .
"""
import glob
import os
import re
import sys

AR = '٠١٢٣٤٥٦٧٨٩'
EN = '0123456789'


def to_int(s):
    return int(''.join(str(AR.index(c)) if c in AR else c for c in s))


def main(root='.'):
    pages = sorted(glob.glob(os.path.join(root, 'catalog/s/*.html')))
    total = len(pages)
    fails = []
    for p in pages:
        h = open(p, encoding='utf-8').read()
        m = re.search(r'id="secNum"([^>]*)>([^<]*)<', h)
        if not m:
            fails.append('%s: مفيش #secNum' % os.path.relpath(p, root))
            continue
        attrs, text = m.group(1), m.group(2)
        n = re.search(r'من\s+([٠-٩]+)', text)
        if not n:
            fails.append('%s: «%s» مفيهاش «من N»' % (os.path.relpath(p, root), text))
            continue
        shown = to_int(n.group(1))
        if shown != total:
            fails.append('%s: بتقول «من %d» والصفحات %d' % (os.path.relpath(p, root), shown, total))
        dt = re.search(r'data-total="(\d+)"', attrs)
        if not dt:
            fails.append('%s: data-total ناقص' % os.path.relpath(p, root))
        elif int(dt.group(1)) != total:
            fails.append('%s: data-total=%s والصفحات %d' % (os.path.relpath(p, root), dt.group(1), total))
    js = os.path.join(root, 'catalog/assets/catalog.js')
    if os.path.exists(js):
        s = open(js, encoding='utf-8').read()
        if re.search(r'\|\|\s*25\b', s):
            fails.append('catalog/assets/catalog.js: فيه رقم ٢٥ مكتوب بالإيد كاحتياطي')
    if fails:
        print('FAIL — %d مشكلة في رقم القسم:' % len(fails))
        for f in fails:
            print('  ' + f)
        return 1
    print('OK: %d صفحة قسم كلها بتقول «من %d»، والرقم من البيانات مش من الكود' % (total, total))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
