#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة جملة حالة الروابط: الأرقام المعلنة لازم تجمع للإجمالي.

السبب (٢٨ ديسمبر ٢٠٢٦): /compare و/why كانوا بيقولوا «١٢٨٦ يعمل، ١١ مراجعة،
٢ متوقف، و٣٥ بلا رابط خارجي» = **١٣٣٤**، والإجمالي المعلن على نفس الصفحة
**١٣٣٧**. الناقص ٣ سجلات «إعادة فحص» مكانتش مذكورة خالص — رقم على صفحة
عامة مش بيجمع، وده بالظبط نوع العيب اللي بيخلي المكتبة تكدب على نفسها.

البوابة بتقرا الأرقام من `data/stats.json` وبتتأكد إن الجملة على الصفحات
بتذكر كل مساحة: works · review · recheck · down · no_url، والمجموع = records.

  python3 tools/check_link_sentence.py .
"""
import io
import json
import os
import re
import sys

PAGES = ('compare.html', 'why.html')
KEYS = ('catalog.link_works', 'catalog.link_review', 'catalog.link_recheck',
        'catalog.link_down', 'catalog.link_no_url')


def main(argv):
    root = argv[1] if len(argv) > 1 and not argv[1].startswith('-') else '.'
    stats = json.load(io.open(os.path.join(root, 'data', 'stats.json'), encoding='utf-8'))
    cat = stats['catalog']
    total = cat['records']
    s = sum(int(cat.get(k.split('.')[1]) or 0) for k in KEYS)
    fails = []
    if s != total:
        fails.append('stats.json: مساحات الروابط %d ≠ الإجمالي %d' % (s, total))
    for page in PAGES:
        path = os.path.join(root, page)
        if not os.path.exists(path):
            continue
        html = io.open(path, encoding='utf-8').read()
        for key in KEYS:
            if 'data-stat="%s"' % key not in html:
                fails.append('%s: مش بذكر %s — يعني رقم ناقص في جملة بتجمع' % (page, key))
    if fails:
        print('FAIL — %d مشكلة في جملة حالة الروابط:' % len(fails))
        for f in fails:
            print('  ✗ ' + f)
        return 1
    print('OK: جملة حالة الروابط بتذكر المساحات الخمس ومجموعها %d = الإجمالي' % total)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
