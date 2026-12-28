#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يفشل النشر لو ملف مشتق ما اتولّدش تانى بعد ما الداتا اتغيّرت.

الحالة اللي خلت السلسلة تقف أكتر من مرة (٢٨ ديسمبر ٢٠٢٦): البيانات اتغيّرت،
وملف مشتق (stats.json · record_pages_priority.json · sitemap.xml · numbers.html)
فضل على حالته القديمة. الأرقام على الموقع بقت متناقضة والصفحات ناقصة، ومحدش
لاحظ لحد ما الفحص وقف.

الفحوص هنا بتقارن كل ملف مشتق بالداتا اللي بيتولّد منها، وبتفشل قبل النشر:

    python3 tools/check_derived.py        # exit 1 لو فيه انحراف
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

fails = []
oks = []


def ok(msg):
    oks.append(msg)


def fail(msg):
    fails.append(msg)


def load(p):
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def main():
    canon = load('data/canonical.json')
    lib = canon['views']['library']['order']
    cat = canon['views']['catalog']['order']
    lib_set, cat_set = set(lib), set(cat)

    # ---- 1. كل سجل مكتبة ليه صفحة /r/، وكل صفحة في قائمة الأولويات ----
    pri = load('data/record_pages_priority.json')['records']
    pids = [r['id'] for r in pri]
    pset = set(pids)
    if len(pset) != len(pids):
        fail('record_pages_priority.json فيه %d مدخل مكرر' % (len(pids) - len(pset)))
    missing_pri = sorted(lib_set - pset)
    if missing_pri:
        fail('record_pages_priority.json ناقص %d سجل من المكتبة (أول ٥: %s)'
             % (len(missing_pri), ', '.join(missing_pri[:5])))
    else:
        ok('قائمة أولويات صفحات السجلات فيها كل سجلات المكتبة (%d)' % len(lib_set))

    pages = {f[:-5] for f in os.listdir('r') if f.endswith('.html')} if os.path.isdir('r') else set()
    no_page = sorted(pset - pages)
    if no_page:
        fail('%d سجل في قائمة الأولويات بلا صفحة /r/ (أول ٥: %s)'
             % (len(no_page), ', '.join(no_page[:5])))
    orphan = sorted(pages - pset)
    if orphan:
        fail('%d صفحة /r/ مش في قائمة الأولويات (أول ٥: %s)'
             % (len(orphan), ', '.join(orphan[:5])))
    if not no_page and not orphan:
        ok('صفحات /r/ = قائمة الأولويات بالحرف (%d صفحة)' % len(pages))

    # ---- 2. resources.json = عرض المكتبة في الـcanonical ----
    res = load('resources.json')['resources']
    if len(res) != len(lib_set):
        fail('resources.json فيه %d سجل وعرض المكتبة %d' % (len(res), len(lib_set)))
    else:
        ok('resources.json = عرض المكتبة (%d)' % len(res))

    # ---- 3. stats.json بيوصف نفس الداتا ----
    st = load('data/stats.json')
    if st['library']['resources'] != len(lib_set):
        fail('stats.json: library.resources=%s والمكتبة %d'
             % (st['library']['resources'], len(lib_set)))
    if st['catalog']['records'] != len(cat_set):
        fail('stats.json: catalog.records=%s والفهرس %d'
             % (st['catalog']['records'], len(cat_set)))
    if st['libraries']['resources'] != sum(g['resources'] for g in st['libraries']['breakdown']):
        fail('stats.json: libraries.resources مش مجموع مجموعاته (%s ≠ %s)'
                 % (st['libraries']['resources'], sum(g['resources'] for g in st['libraries']['breakdown'])))
    if not fails:
        ok('stats.json مطابق للـcanonical (مكتبة %d · فهرس %d)' % (len(lib_set), len(cat_set)))

    # ---- 4. sitemap: كل لينك بيوصل لصفحة موجودة، وsearch-advanced موجود ----
    sm = 'sitemap.xml'
    if os.path.exists(sm):
        txt = open(sm, encoding='utf-8').read()
        locs = re.findall(r'<loc>https://ezz-library\.pages\.dev(/[^<]*)</loc>', txt)
        dead = []
        for loc in locs:
            p = loc.strip('/')
            cand = [p, p + '.html', os.path.join(p, 'index.html')]
            if not any(os.path.exists(c) for c in cand if c):
                dead.append(loc)
        if dead:
            fail('sitemap.xml فيه %d لينك لصفحة مش موجودة (أول ٥: %s)'
                 % (len(dead), ', '.join(dead[:5])))
        if '/search-advanced' not in locs:
            fail('sitemap.xml ناقص /search-advanced')
        if not dead and '/search-advanced' in locs:
            ok('sitemap.xml: %d لينك، كلهم لصفحات موجودة، وفيه search-advanced' % len(locs))
    else:
        fail('sitemap.xml مش موجود')

    # ---- 5. مفيش canonical بينتهي بـ.html ----
    bad_canon = []
    for base, dirs, files in os.walk('.'):
        dirs[:] = [d for d in dirs if d not in ('.git', 'node_modules', 'pagefind', 'data', 'r')]
        for f in files:
            if not f.endswith('.html'):
                continue
            path = os.path.join(base, f)
            try:
                h = open(path, encoding='utf-8', errors='ignore').read(4000)
            except OSError:
                continue
            m = re.search(r'<link rel="canonical" href="([^"]+)"', h)
            if m and m.group(1).endswith('.html'):
                bad_canon.append(path)
    if bad_canon:
        fail('%d صفحة canonical بتاعها بينتهي بـ.html (أول ٥: %s)'
             % (len(bad_canon), ', '.join(bad_canon[:5])))
    else:
        ok('كل صفحة canonical بلا .html')

    # ---- النتيجة ----
    for m in oks:
        print('OK: ' + m)
    if fails:
        for m in fails:
            print('FAIL: ' + m)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
