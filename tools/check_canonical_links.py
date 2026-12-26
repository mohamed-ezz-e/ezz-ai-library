#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""كل صفحة منشورة لازم يكون فيها <link rel="canonical"> يطابق عنوانها هي.

صفحات الفرص (opps/*) كانت من غير canonical خالص — ١١ صفحة — وده بيخلّي
Google يعتبرها نسخ مكررة وبيضر الفهرسة. البوابة دي بتمنع رجوع المشكلة.

  python3 tools/check_canonical_links.py
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_sitemap import collect, page_url  # نفس تعريف «الصفحة المنشورة»


def main(root='.'):
    os.chdir(root)
    missing, wrong = [], []
    for rel in collect('.'):
        relposix = rel.replace(os.sep, '/')
        path = os.path.join('.', rel)
        try:
            head = open(path, encoding='utf-8', errors='ignore').read(8000)
        except OSError:
            continue
        m = re.search(r'<link rel="canonical" href="([^"]+)"', head)
        if not m:
            missing.append(relposix)
            continue
        got = m.group(1).rstrip('/')
        want = page_url(rel).rstrip('/')
        if got != want:
            wrong.append((relposix, m.group(1), page_url(rel)))
    if missing or wrong:
        print('FAIL: canonical ناقص أو غلط')
        for p in missing[:15]:
            print('  ناقص: %s' % p)
        for p, got, want in wrong[:15]:
            print('  غلط: %s — عنده %s والمفروض %s' % (p, got, want))
        print('%d ناقص · %d غلط' % (len(missing), len(wrong)))
        return 1
    print('PASS: كل صفحة منشورة عندها canonical مطابق لعنوانها')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
