#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Write every section page's stat tiles from the catalog data.

The tiles were hand-written once and never moved: the AI section page said ١٠٦
sources while the catalog held ٢٠٧ and the page listed ٢٠٧ cards. Every number a
visitor reads has to be the number the data holds, so it is generated here.

The hero state pill («مكتمل» / «قيد التعبئة») was removed ٢٩ Dec ٢٠٢٦: a hero that
reads «مكتمل» above cards marked «قيد المراجعة» tells the visitor two different
things on one page. The per-card badges are the real state and stay as they are.
This script now strips that pill so it cannot come back on the next build.

    python3 tools/gen_sec_stats.py           # write the tiles, strip any state pill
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
AR_DIGITS = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')

STATS_RE = re.compile(r'(<div class="stats" id="secStats">)(.*?)(\n\s*</div>)', re.S)
STATE_RE = re.compile(r'[ \t]*<span class="pill pill-[a-z]+" id="secState">[^<]*</span>\n')


def ar(n):
    return str(n).translate(AR_DIGITS)


def tiles(s):
    # (٣١ ديسمبر، main) الأرقام مفصولة: موثّق بالدليل / دليل شكلي / بانتظار
    # التوثيق. ممنوع رقم واحد مدموج، وممنوع «متحقق» يعني التير.
    return ('\n      <div class="stat"><b>%s</b><span>مصدرًا منشورًا</span></div>'
            '\n      <div class="stat"><b>%s</b><span>موثّق بالدليل</span></div>'
            '\n      <div class="stat"><b>%s</b><span>بانتظار التوثيق</span></div>'
            '\n      <div class="stat"><b>%s</b><span>دليل شكلي</span></div>'
            '\n      <div class="stat"><b>%s</b><span>رابط لم يُنشر بعد</span></div>'
            % (ar(s['count']), ar(s['verified']), ar(s.get('no_evidence') or 0),
               ar(s.get('shallow') or 0), ar(s.get('pending') or 0)))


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
        new = STATE_RE.sub('', new, count=1)
        # (١ يناير ٢٠٢٧) «القسم N من 27» كان مكتوب في كل صفحة قسم من أيام ما كانوا
        # ٢٧. الأقسام بقت ٣٤، فالكيكر وdata-total بيتكتبوا من عدد الأقسام الفعلي.
        total = len(data['sections'])
        new = re.sub(r'(<span class="kicker" id="secNum" data-total=")[^"]*(">)القسم [^<]*<',
                     lambda m: m.group(1) + str(total) + m.group(2) + 'القسم %s من %s<' % (ar(s.get('n') or 0), ar(total)),
                     new, count=1)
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
