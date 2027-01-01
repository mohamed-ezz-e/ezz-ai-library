#!/usr/bin/env python3
"""بوابة: كل `wrangler pages deploy` في الـworkflows لازم يكون من _public.

(١ يناير ٢٠٢٧) السبب حقيقي ومقاس: post-queue.yml كان بينشر '.' (جذر الريبو)
فبعد ما deploy.yml بقى ينشر _public المجهّز، التشغيل الساعي رجّع
/tools/chain.py و/data/channels.json لـ٢٠٠. القاعدة دي بتخلي المسار الغلط
مستحيل يتضاف من غير ما البناء يوقف.

القاعدة: كل سطر فيه `pages deploy` لازم يسمّي `_public` كمجرد أصول (النشر من
جذر الريبو، عشان wrangler يلاقي functions/ جنب الـcwd ويبنيها).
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
        # القاعدة: أمر النشر بيسمّي _public كأصول. من غيرها معناه إنه بينشر
        # جذر الريبو (اللي رجّع tools/ وdata/ مكشوفين)، أو بينشر من جوه المجلد
        # (اللي خلّى الـFunctions ماتتبنيش).
        if '_public' not in line:
            fails.append('%s:%d  %s' % (path, i + 1, line.strip()))

if checked == 0:
    print('FAIL: مفيش أي أمر نشر اتفحص — البوابة بقت بتقيس صفر')
    sys.exit(1)

for f in fails:
    print('FAIL: بينشر جذر الريبو بدل _public →', f)
if fails:
    print('النشر لازم: bash tools/stage_public.sh ثم wrangler pages deploy _public (من جذر الريبو)')
    sys.exit(1)

print('PASS: %d أمر نشر، كلهم بياخدوا _public كأصول' % checked)
