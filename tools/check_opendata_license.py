#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة ترخيص البيانات المفتوحة.

كل سجل بيانات مفتوحة لازم يكون فيه حقل `license_reuse` — إما ترخيص مقروء من
صفحة الترخيص نفسها، أو «غير محقق». الحقل الفاضي معناه إن البطاقة بتقول
«مجاني» من غير ما تقول مسموح بإيه، وده ادعاء ناقص (main ٣١ ديسمبر ٢٠٢٦).

«مجاني للاطلاع» ≠ «مسموح بإعادة الاستخدام».
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    data = json.load(open(os.path.join(ROOT, 'data', 'canonical.json'), encoding='utf-8'))
    bad, ok = [], 0
    for e in data.get('entries', []):
        v = (e.get('views') or {}).get('catalog') or {}
        if v.get('sec') != 'DATA':
            continue
        val = (v.get('license_reuse') or '').strip()
        if not val:
            bad.append(e['eid'])
        else:
            ok += 1
    if bad:
        print('FAIL: %d سجل بيانات مفتوحة بلا حقل ترخيص: %s'
              % (len(bad), ' · '.join(bad[:8])))
        return 1
    print('OK: %d سجل بيانات مفتوحة كلهم بحقل ترخيص (مقروء أو «غير محقق»)' % ok)
    return 0


if __name__ == '__main__':
    sys.exit(main())
