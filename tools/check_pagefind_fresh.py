#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة: فهرس البحث (pagefind) لازم يكون مبنيًا على الصفحات اللي عندنا دلوقتي.

العيب اللي البوابة دي بتمنعه (٣١ ديسمبر ٢٠٢٦): `/search-all` كان بيعلّق على
«ببحث…» للأبد ومبيرجّعش ولا نتيجة. السبب مكانش الجافاسكريبت — كان الفهرس
مبنيًا على **٣٦٦ صفحة** والموقع بقى **١٨٤٦**. الفهرس مش بيتولّد في الـchain،
فبيفضل قديم من غير ما حد ياخد باله، والبحث بيسكت بدل ما يقول «مفيش نتائج».

    python3 tools/check_pagefind_fresh.py .
"""
import glob
import io
import json
import os
import sys

ENTRY = 'pagefind/pagefind-entry.json'


def main(root='.'):
    entry = os.path.join(root, ENTRY)
    if not os.path.exists(entry):
        print('FAIL: %s مش موجود — البحث مش هيشتغل خالص' % ENTRY)
        return 1
    data = json.load(io.open(entry, encoding='utf-8'))
    langs = data.get('languages') or {}
    indexed = sum(int((v or {}).get('page_count') or 0) for v in langs.values())
    pages = 0
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in ('.git', 'node_modules', 'pagefind', 'tools', '.github')]
        pages += sum(1 for f in files if f.endswith('.html'))
    if not pages:
        print('FAIL: مفيش صفحات HTML نقيسها')
        return 1
    ratio = indexed / float(pages)
    if ratio < 0.9:
        print('FAIL فهرس البحث قديم: مبني على %d صفحة والموقع فيه %d (%.0f%%)'
              % (indexed, pages, ratio * 100))
        print('  الإصلاح: npx --yes pagefind@1.3.0 --site . --output-subdir pagefind')
        return 1
    print('OK فهرس البحث محدّث: %d صفحة من %d' % (indexed, pages))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
