#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة جمع التفاصيل: أي تفصيل مكتوب في صفحة لازم مجموعه = المجموع المكتوب جنبه،
وأي نسبة لازم يبقى مقامها مكتوب.

(٢ يناير ٢٠٢٧، main) السبب: سطر «حسب تصنيف الجهة» كان بيجمع ١٢٠ وبعدين يقول
«من ٢٨ … من أصل ٨٩» — قاموسين في جملة واحدة، والزائر بيحسب نسبة تالتة.
البوابة دي بتقرا الصفحات المبنية وترفض أي تفصيل مش مطابق.
"""
import glob, os, re, sys

AR = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
ROOT = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else '.'
PAGES = ['index.html']
# «… ٥ · … ٢ · … ١ · … ٢٠ — المجموع ٢٨ سجلًا»
SUM_RE = re.compile(r'المجموع\s+([٠-٩\d]+)\s+سجل')
NUM_RE = re.compile(r'[٠-٩\d]+')
PCT_RE = re.compile(r'([٠-٩\d.]+)\s*٪')


def num(s):
    return int(s.translate(AR).replace(',', ''))


def check_page(path):
    bad = []
    s = open(path, encoding='utf-8', errors='replace').read()
    for m in re.finditer(r'حسب تصنيف الجهة:([^<]+)', s):
        seg = m.group(1)
        if 'المجموع' not in seg:
            bad.append('%s: تفصيل بلا مجموع مكتوب' % path)
            continue
        head, tail = seg.split('المجموع', 1)
        parts = [num(x) for x in NUM_RE.findall(head)]
        stated = SUM_RE.search(seg)
        if not stated:
            bad.append('%s: «المجموع» بلا رقم' % path)
            continue
        if sum(parts) != num(stated.group(1)):
            bad.append('%s: التفصيل بيجمع %d والمكتوب %s' % (path, sum(parts), stated.group(1)))
        if '٪' in seg and '(' not in seg and 'من' not in seg.split('٪')[1][:20]:
            bad.append('%s: نسبة بلا مقام' % path)
    # أي نسبة مئوية في سطر أرقام لازم يبان مقامها في نفس السطر
    for m in re.finditer(r'([٠-٩\d.]+)\s*٪([^<]{0,40})', s):
        after = m.group(2)
        # (٢ يناير ٢٠٢٧، main) «١٠٠٪ حسب قاعدة الإدخال» مش نسبة مقاسة — دي
        # قاعدة إدخال مكتوبة في صفحة السياسة، فمسموح تظهر بدون مقام بشرط
        # ذكر مصدرها في نفس السطر.
        if 'حسب قاعدة الإدخال' in after:
            continue
        # (٢ يناير ٢٠٢٧، محمد) «١٠٠٪ مجانية» شعار المكتبة المعتمد — مش نسبة مقاسة،
        # وقرر إنه يظهر على الرئيسية بلا مقام وبلا شرح. الاستثناء هنا **معلن**
        # ومسجّل، مش تجاوز صامت: أي نسبة تانية لسه محتاجة مقامها.
        if '١٠٠٪ مجانية' in m.group(0) + after:
            continue
        if 'من' not in after and '(' not in after:
            bad.append('%s: نسبة %s٪ بلا مقام مكتوب جنبها' % (path, m.group(1)))
    return bad


def main():
    bad = []
    for p in PAGES:
        fp = os.path.join(ROOT, p)
        if os.path.exists(fp):
            bad += check_page(fp)
    if bad:
        for b in bad[:12]:
            print('  ✗', b)
        print('FAIL: تفصيل أرقام مش مطابق لمجموعه')
        return 1
    print('OK: كل تفصيل في الصفحات بيجمع لمجموعه، وكل نسبة ليها مقام')
    return 0


if __name__ == '__main__':
    sys.exit(main())
