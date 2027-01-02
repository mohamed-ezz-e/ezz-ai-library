#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة الأرقام: كل رقم معلن لازم يطابق data/stats.json.

المصدر الواحد للأرقام هو data/stats.json (اللي بيتولّد من data/canonical.json
وباقي ملفات المكتبات). الصفحات بتكتب الرقم داخل الوسم كقيمة افتراضية:

    <b data-stat="libraries.count">17</b>

والـJS بيحدّثها وقت التحميل من stats.json. لو القيمة المكتوبة اتأخرت عن
المصدر، الزائر اللي بيمنع الجافاسكربت (أو محرك بحث) بيشوف رقم غلط — وده اللي
خلّى تقرير المقارنة الأسبوعي يقرأ رقمين متضادين.

الفحص بيفشل كمان لو الأرقام الداخلية في stats.json مش متسقة (مجموع تفصيل
المكتبات ≠ الإجمالي).

    python3 tools/check_numbers.py [root]
"""
import glob
import io
import json
import os
import re
import sys

AR_DIGITS = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
STAT_ATTR = re.compile(r'data-stat="([a-zA-Z0-9_.]+)"[^>]*>\s*([^<]{1,40})')
TAG_STRIP = re.compile(r'<[^>]+>')


def load_stats(root):
    path = os.path.join(root, 'data', 'stats.json')
    with io.open(path, encoding='utf-8') as f:
        return json.load(f)


def flatten(d, prefix=''):
    out = {}
    for k, v in d.items():
        key = prefix + k
        if isinstance(v, dict):
            out.update(flatten(v, key + '.'))
        elif isinstance(v, (int, float)):
            out[key] = v
    return out


def norm(text):
    """يقرأ رقم من النص: أرقام عربية/هندية، فواصل، ومسافات."""
    t = TAG_STRIP.sub('', text).translate(AR_DIGITS)
    m = re.search(r'-?\d[\d,٬\s]*', t)
    if not m:
        return None
    return int(re.sub(r'[^\d-]', '', m.group(0)))


def check_internal(stats, problems):
    libs = stats.get('libraries', {})
    breakdown = libs.get('breakdown') or []
    if breakdown:
        n = sum(int(x.get('libraries', 0)) for x in breakdown)
        r = sum(int(x.get('resources', 0)) for x in breakdown)
        if n != libs.get('count'):
            problems.append('stats.json: مجموع تفصيل المكتبات %d ≠ libraries.count %s' % (n, libs.get('count')))
        if r != libs.get('resources'):
            problems.append('stats.json: مجموع موارد التفصيل %d ≠ libraries.resources %s' % (r, libs.get('resources')))
    cat = stats.get('catalog') or {}
    if cat.get('records'):
        s2 = (cat.get('link_works', 0) + cat.get('link_review', 0) + cat.get('link_recheck', 0)
              + cat.get('link_manual', 0)
              + cat.get('link_down', 0) + cat.get('link_no_url', 0))
        if s2 != cat['records']:
            problems.append('stats.json: مساحات الروابط مش مقفولة: %d ≠ records %d'
                            % (s2, cat['records']))
    for key in ('libraries.count', 'libraries.resources', 'catalog.records'):
        if '.' not in key:
            continue
        a, b = key.split('.', 1)
        if not isinstance(stats.get(a, {}).get(b), int):
            problems.append('stats.json: المفتاح %s مش موجود كرقم' % key)


def main(argv):
    root = argv[1] if len(argv) > 1 else '.'
    stats = load_stats(root)
    flat = flatten(stats)
    problems = []
    check_internal(stats, problems)

    pages = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in ('.git', 'node_modules', '__pycache__')]
        for name in filenames:
            if name.endswith('.html'):
                pages.append(os.path.join(dirpath, name))
    pages.sort()
    checked = 0
    for path in pages:
        with io.open(path, encoding='utf-8') as f:
            html = f.read()
        if 'data-stat=' not in html:
            continue
        rel = os.path.relpath(path, root)
        for key, raw in STAT_ATTR.findall(html):
            if key not in flat:
                continue  # مفاتيح نصية (_ar) مش أرقام — الـJS بيتصرف فيها
            if key.endswith('_ar'):
                continue
            shown = norm(raw)
            if shown is None:
                continue
            want = int(flat[key])
            checked += 1
            if shown != want:
                problems.append('%s: data-stat="%s" مكتوب %d والمصدر %d' % (rel, key, shown, want))

    if problems:
        print('FAIL: %d مشكلة في الأرقام المعلنة' % len(problems))
        for p in problems[:40]:
            print('  -', p)
        return 1
    print('PASS: %d رقم معلن مطابق لـ data/stats.json (as_of %s)' % (checked, stats.get('as_of')))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
