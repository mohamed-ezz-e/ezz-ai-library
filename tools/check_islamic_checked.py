#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة: حقل `checked` في قسم islamic_sources العلوي لازم يطابق أقدم مصدر متحقق.

السبب (٢٩ ديسمبر): الحقل كان مكتوب بإيد ومفيش أداة بتكتبه، ففضل على ٢٥ ديسمبر
بينما أقدم مصدر متحقق ١٨ — وgen_feed_xml بيقرا منه تاريخ العنصر في الفيد.
القاعدة: `checked` = min(checked) بين المصادر، بفارق يوم واحد مسموح (توقيت).

    python3 tools/check_islamic_checked.py [--json]
"""
import json
import os
import sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'data', 'islamic_sources.json')


def main():
    d = json.load(open(SRC, encoding='utf-8'))
    dates = [x.get('checked') for sub in d.get('subsections', []) for x in sub.get('sources', [])
             if isinstance(x.get('checked'), str) and x['checked'].startswith('20')]
    if not dates:
        print('FAIL — مفيش تواريخ فحص في المصادر')
        return 1
    want = min(dates)
    got = d.get('checked')
    if not isinstance(got, str) or not got.startswith('20'):
        print('FAIL — حقل checked العلوي ناقص أو مش تاريخ (%r). لازم %s' % (got, want))
        return 1
    delta = (date.fromisoformat(want) - date.fromisoformat(got)).days
    if delta > 1:
        print('FAIL — checked العلوي (%s) أقدم من أقدم مصدر متحقق (%s) بـ%d يوم'
              % (got, want, delta))
        return 1
    print('OK — checked العلوي = %s وأقدم مصدر متحقق = %s' % (got, want))
    return 0


if __name__ == '__main__':
    sys.exit(main())
