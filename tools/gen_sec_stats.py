#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Write every section page's stat tiles and state pill from the catalog data.

The tiles were hand-written once and never moved: the AI section page said ١٠٦
sources while the catalog held ٢٠٧ and the page listed ٢٠٧ cards. Every number a
visitor reads has to be the number the data holds, so it is generated here.

State (owner's decision, ٢٤ Dec): «مكتمل» = ٢٠ مصدرًا فأكثر, «قيد التعبئة» = less.

    python3 tools/gen_sec_stats.py           # write the tiles and pills
    python3 tools/gen_sec_stats.py --check   # fail if any page disagrees
"""
import html
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'catalog', 'data', 'catalog.json')
TARGET = 20
AR_DIGITS = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')

STATS_RE = re.compile(r'(<div class="stats" id="secStats">)(.*?)(\n\s*</div>)', re.S)
STATE_RE = re.compile(r'<span class="pill pill-[a-z]+" id="secState">[^<]*</span>\n?\s*')


def ar(n):
    return str(n).translate(AR_DIGITS)


def tiles(s):
    return ('\n      <div class="stat"><b>%s</b><span>مصدرًا منشورًا</span></div>'
            '\n      <div class="stat"><b>%s</b><span>متحقق في المكتبة</span></div>'
            '\n      <div class="stat"><b>%s</b><span>رابط مفحوص اليوم</span></div>'
            '\n      <div class="stat"><b>%s</b><span>رابط لم يُنشر بعد</span></div>'
            % (ar(s['count']), ar(s['verified']), ar(s['checked']), ar(s['pending'])))


def pill(s):
    if s['count'] >= TARGET:
        return '<span class="pill pill-live" id="secState">مكتمل</span>'
    return '<span class="pill pill-partial" id="secState">قيد التعبئة</span>'


def main():
    check = '--check' in sys.argv
    data = json.load(io.open(DATA, encoding='utf-8'))
    stale, missing = [], []
    for s in data['sections']:
        path = os.path.join(ROOT, 'catalog', 's', s['slug'] + '.html')
        if not os.path.exists(path):
            missing.append(s['slug'])
            continue
        page = io.open(path, encoding='utf-8').read()
        if not STATS_RE.search(page):
            missing.append(s['slug'])
            continue
        new = STATS_RE.sub(lambda m: m.group(1) + tiles(s) + m.group(3), page, count=1)
        if STATE_RE.search(new):
            new = STATE_RE.sub(pill(s) + '\n    ', new, count=1)
        else:
            m = re.search(r'(<p class="sub" id="secDesc">.*?</p>)\n', new, re.S)
            if m:
                new = new[:m.end()] + '    ' + pill(s) + '\n' + new[m.end():]
        if new != page:
            stale.append(s['slug'])
            if not check:
                io.open(path, 'w', encoding='utf-8').write(new)
    if missing:
        print('sec stats: %d section page(s) without a stats block: %s' % (len(missing), missing[:4]),
              file=sys.stderr)
    if check and stale:
        print('sec stats: %d page(s) STALE — run python3 tools/gen_sec_stats.py: %s'
              % (len(stale), stale[:5]), file=sys.stderr)
        return 1
    print('sec stats: %d page(s) written, %d already current'
          % (0 if check else len(stale), len(data['sections']) - len(stale)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
