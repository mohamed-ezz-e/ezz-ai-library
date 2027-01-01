#!/usr/bin/env python3
"""بوابة: كل `wrangler pages deploy` في الـworkflows لازم يكون من _public.

(١ يناير ٢٠٢٧) السبب حقيقي ومقاس: post-queue.yml كان بينشر '.' (جذر الريبو)
فبعد ما deploy.yml بقى ينشر _public المجهّز، التشغيل الساعي رجّع
/tools/chain.py و/data/channels.json لـ٢٠٠. القاعدة دي بتخلي المسار الغلط
مستحيل يتضاف من غير ما البناء يوقف.

القاعدة: كل سطر فيه `pages deploy` لازم يكون قبله في نفس الـstep `cd _public`.
"""
import glob
import os
import re
import sys

DEPLOY = re.compile(r'pages\s+deploy')
fails = []
checked = 0

for path in sorted(glob.glob('.github/workflows/*.yml')):
    lines = open(path, encoding='utf-8').read().split('\n')
    for i, line in enumerate(lines):
        if not DEPLOY.search(line) or line.lstrip().startswith('#'):
            continue
        checked += 1
        # الـstep = لحد آخر "- name:" أو "- uses:" فوق
        start = 0
        for j in range(i - 1, -1, -1):
            if re.match(r'^\s{6,}-\s', lines[j]):
                start = j
                break
        block = '\n'.join(lines[start:i + 1])
        if 'cd _public' not in block:
            fails.append('%s:%d  %s' % (path, i + 1, line.strip()))

if checked == 0:
    print('FAIL: مفيش أي أمر نشر اتفحص — البوابة بقت بتقيس صفر')
    sys.exit(1)

for f in fails:
    print('FAIL: بينشر جذر الريبو بدل _public →', f)
if fails:
    print('النشر لازم: bash tools/stage_public.sh ثم cd _public ثم wrangler pages deploy .')
    sys.exit(1)

print('PASS: %d أمر نشر، كلهم من _public' % checked)
