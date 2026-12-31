#!/usr/bin/env python3
"""بوابة ١:١ بين الفهرس وصفحات السجل.

ليه (٣١ ديسمبر ٢٠٢٦): سجل بيتضاف لـ`data/canonical.json` وصفحته `/r/<eid>`
ما بتتولدش، فالزائر بيدخل من جوجل على ٤٠٤. حصل تالت مرة (٣٨٦ صفحة ناقصة،
ثم ٨ سجلات بيانات مفتوحة). المولّد موجود — اللي كان ناقص هو حد يقول «لأ».

كل `eid` في الفهرس لازم يكون له `r/<eid>.html`. أي واحد ناقص = FAIL، مش تحذير.
"""
import glob
import json
import os
import sys


def main(argv):
    root = argv[1] if len(argv) > 1 else '.'
    canon = os.path.join(root, 'data', 'canonical.json')
    if not os.path.exists(canon):
        print('FAIL: مفيش %s' % canon)
        return 1
    with open(canon, encoding='utf-8') as fh:
        data = json.load(fh)
    ids = [e.get('eid') for e in data.get('entries', []) if e.get('eid')]
    pages = set(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(root, 'r', '*.html')))
    missing = [i for i in ids if i not in pages]
    extra = sorted(p for p in pages if p not in set(ids))
    if missing:
        print('FAIL: %d سجل في الفهرس بلا صفحة /r/ (من %d)' % (len(missing), len(ids)))
        print('  أمثلة: %s' % ' · '.join(missing[:8]))
        print('  الإصلاح: python3 tools/record_page_generator.py --canon data/canonical.json')
        return 1
    if extra:
        # صفحة بلا سجل مش خطأ قاتل، بس بتخفي سجل اتشال من غير ما تتشال صفحته.
        print('تحذير: %d صفحة /r/ مالهاش سجل في الفهرس: %s'
              % (len(extra), ' · '.join(extra[:5])))
    print('OK: %d سجل = %d صفحة /r/ (١:١)' % (len(ids), len(pages)))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
