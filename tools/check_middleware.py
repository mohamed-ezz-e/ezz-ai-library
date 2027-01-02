#!/usr/bin/env python3
"""بوابة: الـmiddleware موجود وفعّال قبل النشر.

ليه (١ يناير ٢٠٢٧): نشرة طلعت من غير `functions/_middleware.js` فالموقع خدم
`/tools/chain.py` و`/data/*` بـ٢٠٠ لكل حد. الملف موجود في الشجرة أو مش موجود —
والبوابة اللي بعد النشر بتلقطها متأخر (بعد ما الموقع يبقى منشور). البوابة دي
بتفشل **قبل** النشر، فالنشرة ما بتحصلش أصلاً.
"""
import os
import re
import sys

P = 'functions/_middleware.js'
REQ = ("'/data/'", "DATA_ALLOWED", "BLOCKED_PREFIX", "'/tools/'", "notFound")


def main():
    if not os.path.isfile(P):
        print('FAIL: %s مش موجود — الموقع هينشر من غير حجب /data/ و/tools/' % P)
        return 1
    src = open(P, encoding='utf-8').read()
    missing = [r for r in REQ if r not in src]
    if missing:
        print('FAIL: %s ناقصه: %s' % (P, ' · '.join(missing)))
        return 1
    allow = re.search(r'const\s+DATA_ALLOWED\s*=\s*new\s+Set\(\[(.*?)\]\)', src, re.S)
    n = len(re.findall(r"['\"]/data/[^'\"]+['\"]", allow.group(1))) if allow else 0
    if n < 10:
        print('FAIL: DATA_ALLOWED فيه %d مسار بس — مش متوقع' % n)
        return 1
    print('OK: middleware موجود وفيه %d مسار مسموح' % n)
    return 0


if __name__ == '__main__':
    sys.exit(main())
