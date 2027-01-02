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

SHORT = ('works', 'review', 'recheck', 'manual', 'down', 'no_url')
BLOCK = re.compile(r'</(?:li|p|div)>', re.I)
SKIP_DIRS = {'.git', 'node_modules', 'pagefind', 'tools'}
KEYS = ('catalog.link_works', 'catalog.link_review', 'catalog.link_recheck',
        'catalog.link_manual', 'catalog.link_down', 'catalog.link_no_url')


def main(argv):
    root = argv[1] if len(argv) > 1 and not argv[1].startswith('-') else '.'
    stats = json.load(io.open(os.path.join(root, 'data', 'stats.json'), encoding='utf-8'))
    cat = stats['catalog']
    total = cat['records']
    s = sum(int(cat.get(k.split('.')[1]) or 0) for k in KEYS)
    fails = []
    if s != total:
        fails.append('stats.json: مساحات الروابط %d ≠ الإجمالي %d' % (s, total))
    # كل صفحة، مش صفحتين: أي جملة بتعدّ مساحات الروابط لازم تذكرهم كلهم.
    # الشرط: بلوك فيه ٣ مساحات أو أكتر = جملة بتجمع، فلازم الخمسة.
    pages_checked = 0
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            if not name.endswith('.html'):
                continue
            path = os.path.join(base, name)
            rel = os.path.relpath(path, root).replace(os.sep, '/')
            html = io.open(path, encoding='utf-8', errors='ignore').read()
            if 'catalog.link_' not in html:
                continue
            pages_checked += 1
            for block in BLOCK.split(html):
                found = set(re.findall(r'data-stat="catalog\.link_(\w+)"', block))
                if len(found) >= 3 and not set(SHORT) <= found:
                    missing = sorted(set(SHORT) - found)
                    fails.append('%s: جملة بتعدّ %d مساحات وناقصة %s'
                                 % (rel, len(found), ' · '.join(missing)))
    print('· اتفحص %d صفحة فيها أرقام روابط' % pages_checked)
    if fails:
        print('FAIL — %d مشكلة في جملة حالة الروابط:' % len(fails))
        for f in fails:
            print('  ✗ ' + f)
        return 1
    print('OK: جملة حالة الروابط بتذكر المساحات الخمس ومجموعها %d = الإجمالي' % total)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
