#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يغيّر ادعاء المجانية: السجل اللي ماعندهوش `cost_evidence` مايقولش «مجاني بالكامل».

قاعدة main (٣١ ديسمبر ٢٠٢٦) من مخطط ٣.٠: «ممنوع اعتبار مورد مجاني بدون تحقق».
الواقع: ٨١٣ سجل في الفهرس الشامل معروض عليهم «مجاني بالكامل» بلا دليل سعر.

التغيير **مش حذف ومش إخفاء**: البادج بيتحوّل لـ«مجاني حسب المصدر» + لينك المصدر
(اللي البطاقة بتعرضه أصلًا من `cost_source`). السجل اللي عنده `cost_evidence`
بيفضل «مجاني بالكامل».

idempotent: تشغيله مرتين ما بيغيّرش حاجة.

    python3 tools/free_badge_honesty.py .            # تقرير بس
    python3 tools/free_badge_honesty.py . --write    # يكتب في canonical.json
"""
import json
import sys

CANON = 'data/canonical.json'
FULL = 'مجاني بالكامل'
BY_SOURCE = 'مجاني حسب المصدر'


def main(argv):
    root = '.'
    for a in argv[1:]:
        if not a.startswith('--'):
            root = a
    write = '--write' in argv
    path = '%s/%s' % (root.rstrip('/'), CANON)
    canon = json.load(open(path, encoding='utf-8'))
    full = by_src = no_cost = changed = 0
    for e in canon.get('entries', []):
        r = (e.get('views') or {}).get('catalog') or {}
        if not r:
            continue
        cost = (r.get('cost') or '').strip()
        if cost != 'free':
            if cost:
                no_cost += 1
            continue
        if (r.get('cost_evidence') or '').strip():
            full += 1
            if r.get('cost_ar') == BY_SOURCE:
                r['cost_ar'] = FULL
                changed += 1
        else:
            by_src += 1
            if r.get('cost_ar') != BY_SOURCE:
                r['cost_ar'] = BY_SOURCE
                changed += 1
    print('مجاني بالكامل (بدليل): %d' % full)
    print('مجاني حسب المصدر (بلا دليل): %d' % by_src)
    print('سجلات بتكلفة تانية: %d' % no_cost)
    print('اتغيّر: %d' % changed)
    if write and changed:
        json.dump(canon, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('اتكتب في %s' % path)
    elif not write:
        print('dry run — زوّد --write')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
