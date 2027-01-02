#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة: قواعد التباين في الوضع الليلي اللي اتعملت ما تختفيش.

السبب (٣١ ديسمبر ٢٠٢٦): باتش التباين الليلي دخل في `b8d5894`، وبعدين كوميت
تاني اتبنى على شجرة أقدم فشال السطور من HEAD — واللايف نشر HEAD صح، فالصفحتين
رجعوا لنص مش مقروء (1.04:1 و1.19:1). مفيش بوابة كانت بتمسك «قاعدة اتحذفت».

    python3 tools/check_dark_rules.py          # يفشل لو قاعدة ناقصة
    python3 tools/check_dark_rules.py --list   # يطبع القواعد المطلوبة
"""
import io
import os
import sys

RULES = [
    ('lit/lit.css', 'html[data-theme="dark"] .clist li a{color:var(--text-on-dark-soft)}'),
    ('tasks.html', 'html[data-theme="dark"] .tool a.arch{color:var(--text-on-dark-muted-2)}'),
    ('sections.html', 'html[data-theme="dark"] .secx-desc{color:var(--text-on-dark-muted-2)}'),
]


def main():
    if '--list' in sys.argv:
        for f, r in RULES:
            print('%s :: %s' % (f, r))
        return 0
    missing = []
    for f, rule in RULES:
        if not os.path.exists(f):
            missing.append('%s: الملف مش موجود' % f)
            continue
        h = io.open(f, encoding='utf-8').read()
        if rule not in h:
            missing.append('%s: القاعدة ناقصة → %s' % (f, rule))
    if missing:
        print('FAIL: %d قاعدة تباين ليلي ناقصة:' % len(missing))
        for m in missing:
            print('  -', m)
        return 1
    print('OK: %d قاعدة تباين ليلي موجودة' % len(RULES))
    return 0


if __name__ == '__main__':
    sys.exit(main())
