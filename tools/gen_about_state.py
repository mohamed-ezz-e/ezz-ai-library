#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Write the «حالة الأقسام» table in catalog/about.html from the catalog data.

The table was hand-written and drifted: it listed 25 sections, and its counts
were the counts of an older build (AI said 106 while the catalog held 207).
Every number a visitor reads has to come from the data, so this table is
generated here and checked in check_canonical.sh.

    python3 tools/gen_about_state.py           # write the table
    python3 tools/gen_about_state.py --check   # fail if it disagrees with the data
"""
import html
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'catalog', 'data', 'catalog.json')
PAGE = os.path.join(ROOT, 'catalog', 'about.html')
STATS = os.path.join(ROOT, 'data', 'stats.json')
MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو',
          'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
# «والعدد النهاردة ١٣٤٢ سجلًا (آخر تحديث ٢٨ ديسمبر ٢٠٢٦)» — كانت مكتوبة بإيد،
# فالعدد اتحدّث والتاريخ بات (اتكشف ٢٩ ديسمبر). الرقم من كتالوج البيانات والتاريخ
# من data/stats.json:as_of — نفس المصدر الواحد اللي /numbers بيقرا منه.
SENT = re.compile(r'<b>والعدد النهاردة ([٠-٩]+) سجلًا</b> \(آخر تحديث ([^)]+)\)')

AR_DIGITS = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
# «مكتمل» = ٢٠ مصدرًا فأكثر (هدف الطبقة أ)، وما دونه «قيد التعبئة». القرار من المالك
# ٢٤ ديسمبر، والرقم مولَّد من البيانات لا مكتوب.
TARGET = 20
STATE = {'live': 'مكتمل', 'partial': 'قيد التعبئة', 'empty': 'قيد التعبئة'}


def ar(n):
    return str(n).translate(AR_DIGITS)


def ar_date(iso):
    """2026-12-29 → «٢٩ ديسمبر ٢٠٢٦» — نفس صيغة الموقع."""
    y, m, d = iso.split('-')
    return '%s %s %s' % (ar(int(d)), MONTHS[int(m) - 1], ar(int(y)))


def rows(sections):
    out = []
    for s in sorted(sections, key=lambda x: x['n']):
        state = STATE.get(s.get('status'), 'قيد التعبئة') if s['count'] >= TARGET else 'قيد التعبئة'
        out.append(
            '<tr><td>%s</td><td><a href="s/%s.html">%s</a></td><td>%s</td><td>%s</td>'
            '<td>%s</td><td>%s</td><td>%s</td></tr>'
            % (ar(s['n']), s['slug'], html.escape(s['title']), ar(s['count']),
               ar(s.get('verified') or 0), ar(s.get('checked') or 0), ar(s.get('pending') or 0), state))
    return '<tbody>' + ''.join(out) + '</tbody>'


def main():
    check = '--check' in sys.argv
    data = json.load(io.open(DATA, encoding='utf-8'))
    page = io.open(PAGE, encoding='utf-8').read()
    start = page.find('<table class="tbl"><thead><tr><th>#</th><th>القسم</th>')
    if start < 0:
        print('about: table not found', file=sys.stderr)
        return 1
    end = page.find('</table>', start)
    table = page[start:end]
    tbody_start = table.find('<tbody>')
    if tbody_start < 0:
        print('about: tbody not found', file=sys.stderr)
        return 1
    new_table = table[:tbody_start] + rows(data['sections'])
    new_page = page[:start] + new_table + page[end:]
    # الجملة اللي جنب الجدول: العدد من البيانات والتاريخ من stats.json.
    total = sum(s['count'] for s in data['sections'])
    try:
        as_of = json.load(io.open(STATS, encoding='utf-8')).get('as_of')
    except Exception:
        as_of = None
    if as_of:
        new_page = SENT.sub(
            lambda m: '<b>والعدد النهاردة %s سجلًا</b> (آخر تحديث %s)' % (ar(total), ar_date(as_of)),
            new_page, count=1)
    if new_page == page:
        print('about: state table is current (%d sections)' % len(data['sections']))
        return 0
    if check:
        print('about: state table is STALE — run python3 tools/gen_about_state.py', file=sys.stderr)
        return 1
    io.open(PAGE, 'w', encoding='utf-8').write(new_page)
    print('about: state table written (%d sections)' % len(data['sections']))
    return 0


if __name__ == '__main__':
    sys.exit(main())
