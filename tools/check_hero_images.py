#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة صور هيرو المكتبات — كل صفحة مكتبة لازم يكون لها صورة موجودة فعلًا.

  python3 tools/check_hero_images.py .          # يفشل لو مكتبة ناقصة صورة
  python3 tools/check_hero_images.py . --report # يسرد الحالة بلا فشل

القواعد:
  * كل مكتبة في data/lib_hero_images.json لازم صورة سطح مكتب + صورة موبايل موجودين.
  * كل صورة ≤ MAX_KB (٥٠٠ كيلو) — الصور تتحمّل على الموبايل.
  * صفحة المكتبة موجودة، وفيها /hero-images.css، والهيرو عليه كلاس lib-<slug>.
"""
import json
import os
import sys

MANIFEST = 'data/lib_hero_images.json'
CSS = '/hero-images.css'
MAX_KB = 500


def main(root, argv):
    report = '--report' in argv
    man = json.load(open(os.path.join(root, MANIFEST), encoding='utf-8'))
    libs = man.get('libraries') or []
    fails, oks = [], 0
    for lib in libs:
        slug = lib.get('slug')
        page = (lib.get('page') or '').lstrip('/')
        for key in ('desktop', 'mobile'):
            f = (lib.get(key) or {}).get('file')
            if not f:
                fails.append('%s: مفيش ملف %s في المانيفست' % (slug, key))
                continue
            p = os.path.join(root, 'img', f)
            if not os.path.exists(p):
                fails.append('%s: الصورة مش موجودة img/%s' % (slug, f))
                continue
            kb = os.path.getsize(p) // 1024
            if kb > MAX_KB:
                fails.append('%s: img/%s حجمها %d كيلو (الحد %d)' % (slug, f, kb, MAX_KB))
        pp = os.path.join(root, page) if page else None
        if not pp or not os.path.exists(pp):
            fails.append('%s: صفحة المكتبة مش موجودة (%s)' % (slug, page))
            continue
        html = open(pp, encoding='utf-8').read()
        if CSS not in html:
            fails.append('%s: %s مش رابط %s' % (slug, page, CSS))
        if 'lib-%s' % slug not in html:
            fails.append('%s: %s مفيهاش كلاس lib-%s على الهيرو' % (slug, page, slug))
        if not any(x.startswith('%s:' % slug) for x in fails):
            oks += 1
    if report or fails:
        print('صور الهيرو: %d مكتبة سليمة من %d' % (oks, len(libs)))
    for f in fails:
        print('  ✗ %s' % f)
    if fails:
        print('FAIL: %d مشكلة في صور هيرو المكتبات' % len(fails))
        return 1
    print('OK: كل مكتبة ليها صورتها (سطح مكتب + موبايل) ورابط الـCSS والكلاس')
    return 0


if __name__ == '__main__':
    root = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else '.'
    sys.exit(main(root, sys.argv[1:]))
