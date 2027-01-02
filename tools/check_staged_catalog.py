#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة: catalog.json المنشور لازم يطابق عدد سجلات الكانونيكال.

ليه (١ يناير ٢٠٢٧): `stage_public.sh` كان بيستثني `data/` كنمط غير مثبّت على
الجذر، فمسح معاه `catalog/data/` كمان. الملف عمره ما اتنشر، والكاش فضل يخدم
نسخة قديمة (٢٧ قسم/١٤٣٠ سجل) والبحث في الموقع كان ناقص ٨٨ سجل — والصفحات
كلها كانت ٢٠٠، فمفيش حاجة صرخت.
"""
import json
import sys


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else '_public'
    staged = json.load(open(out + '/catalog/data/catalog.json', encoding='utf-8'))
    canon = json.load(open('data/canonical.json', encoding='utf-8'))
    n_cat, n_can = len(staged['records']), len(canon['entries'])
    if n_cat != n_can:
        print('FAIL: catalog.json المنشور فيه %d سجل والكانونيكال %d' % (n_cat, n_can))
        return 1
    print('PASS: catalog.json المنشور %d سجل · %d قسم' % (n_cat, len(staged['sections'])))
    return 0


if __name__ == '__main__':
    sys.exit(main())
