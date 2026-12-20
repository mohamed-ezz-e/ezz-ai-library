#!/usr/bin/env python3
"""Print the one canonical sentence for announcements, posts and the Telegram report.

Every number comes from data/stats.json, so an announcement can never quote a
number the site does not show.

Usage (repo root): python3 tools/stats_line.py
"""
import json
import os
import sys

AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')


def main(root):
    os.chdir(root)
    s = json.load(open('data/stats.json', encoding='utf-8'))
    L, C, S, W = s['library'], s['catalog'], s['studies'], s.get('laws', {})
    parts = [
        'مكتبة عز: %s موردًا في %s مكتبة متخصصة و%s بطاقة قسم' % (
            str(L['resources']).translate(AR), str(L['sections']).translate(AR),
            str(L['ui_sections']).translate(AR)),
        'الفهرس الشامل %s سجلًا في %s قسمًا' % (
            str(C['records']).translate(AR), str(C['sections']).translate(AR)),
        'مكتبة الدراسات %s مصدرًا و%s برومبتًا' % (
            str(S['sources']).translate(AR), str(S['prompts']).translate(AR)),
    ]
    if W:
        parts.append('مكتبة القوانين %s نصًا بإجمالي %s مادة' % (
            str(W['texts']).translate(AR), str(W['articles']).translate(AR)))
    parts.append('آخر فحص للروابط: %s' % C.get('last_check_ar', ''))
    print('، '.join(parts) + '.')
    return 0


if __name__ == '__main__':
    sys.exit(main('.'))
