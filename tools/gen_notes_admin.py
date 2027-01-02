#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""صفحة ملاحظات الفريق: كل سجل عنده `notes` داخلية، في مكان واحد للفريق.

السبب (٢٩ ديسمبر): ملاحظات تحريرية («مالوش علاقة بالإنتاج»، «مضفناش نسخة
مكررة») كانت مكتوبة في `desc` اللي الزائر بيقراه. اتشالت لـ`notes`، والصفحة
دي بتعرضها للفريق — noindex ومش في التنقل، ومش بتوصل للزائر من أي لينك.

    python3 tools/gen_notes_admin.py [--check]
"""
import html
import io
import json
import os
import re
import sys

import hashlib as _hl, os as _os
A11Y_V = _hl.md5(open(_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), "a11y.js"), "rb").read()).hexdigest()[:8]

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'catalog', 'data', 'catalog.json')
OUT = os.path.join(ROOT, 'catalog', 'notes.html')
AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو',
          'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
# الأرقام ممكن تكون لاتينية أو هندية-عربية (بيانات اتكتبت في أوقات مختلفة).
ISO = re.compile(r'([0-9٠-٩]{4})-([0-9٠-٩]{2})-([0-9٠-٩]{2})')
TO_LAT = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
DMY = re.compile(r'([0-9٠-٩]{1,2})/([0-9٠-٩]{1,2})/([0-9٠-٩]{4})')


def ar_dates(t):
    """أي تاريخ ISO جوه ملاحظة يتحوّل لصيغة الموقع قبل العرض — الصفحة منشورة
    فعلاً (noindex بس متخدمة)، وبوابة النص الظاهر بتمنع ISO ظاهر فيها."""
    def rep(m):
        y = m.group(1).translate(TO_LAT)
        mo, d = int(m.group(2).translate(TO_LAT)), int(m.group(3).translate(TO_LAT))
        if not (1 <= mo <= 12 and 1 <= d <= 31):
            return m.group(0)
        return '%s %s %s' % (str(d).translate(AR), MONTHS[mo - 1], y.translate(AR))
    t = ISO.sub(rep, t)
    # وصيغة يوم/شهر/سنة كمان (10/10/2026) — بوابة صيغة التاريخ بتمنعها ظاهرة.
    def rep2(m):
        d, mo, y = (int(x.translate(TO_LAT)) for x in (m.group(1), m.group(2), m.group(3)))
        if not (1 <= mo <= 12 and 1 <= d <= 31):
            return m.group(0)
        return '%s %s %s' % (str(d).translate(AR), MONTHS[mo - 1], m.group(3).translate(TO_LAT).translate(AR))
    t = DMY.sub(rep2, t)
    return t
    # وصيغة يوم/شهر/سنة كمان (10/10/2026) — بوابة صيغة التاريخ بتمنعها ظاهرة.


def build(records):
    rows = []
    for r in sorted(records, key=lambda x: x.get('id') or ''):
        n = (r.get('notes') or '').strip()
        if not n:
            continue
        rows.append('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
            html.escape(r.get('id') or ''), html.escape(r.get('name') or ''),
            html.escape(r.get('sec') or ''), html.escape(r.get('sub') or ''), html.escape(ar_dates(n))))
    return """<!doctype html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://abacus.jasoncameron.dev; style-src 'self' 'unsafe-inline'; font-src 'self' data:; img-src 'self' data: https:; connect-src 'self' https://abacus.jasoncameron.dev https://api.quran.com https://dspace.id.com.eg https://cdn.jsdelivr.net; worker-src 'self' blob:; frame-src 'self'; base-uri 'self'; form-action 'self'; object-src 'none'">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>ملاحظات الفريق — مكتبة عز</title>
<style>body{font-family:system-ui,"Segoe UI",Tahoma,sans-serif;background:#0f1420;color:#e8eaf0;margin:0;padding:24px}
h1{font-size:1.3rem;margin:0 0 4px}p.muted{color:#9aa4b8;margin:0 0 18px;font-size:.9rem}
table{width:100%%;border-collapse:collapse;font-size:.9rem}th,td{border-bottom:1px solid #26304a;padding:8px;text-align:right;vertical-align:top}
th{color:#c8a45c;font-weight:600}code{color:#9aa4b8}</style></head><body>
<a class="skip" href="#main">تخطي إلى المحتوى</a>
<main id="main">
<h1>ملاحظات الفريق الداخلية</h1>
<p class="muted">%d سجل عنده ملاحظة. الصفحة دي مش للزوار (noindex) ومش مربوطة من أي مكان.</p>
<table><thead><tr><th>المعرّف</th><th>الاسم</th><th>القسم</th><th>القسم الفرعي</th><th>الملاحظة</th></tr></thead>
<tbody>%s</tbody></table></main>
<script src="/a11y.js?v=%s" defer></script></body></html>
""" % (len(rows), ''.join(rows), A11Y_V)


def main():
    check = '--check' in sys.argv
    data = json.load(io.open(DATA, encoding='utf-8'))
    new = build(data['records'])
    cur = io.open(OUT, encoding='utf-8').read() if os.path.exists(OUT) else ''
    if new == cur:
        print('notes: مطابقة (%d ملاحظة)' % new.count('<tr><td>'))
        return 0
    if check:
        print('notes: STALE — شغّل python3 tools/gen_notes_admin.py', file=sys.stderr)
        return 1
    io.open(OUT, 'w', encoding='utf-8').write(new)
    print('notes: اتكتبت %d ملاحظة في catalog/notes.html' % new.count('<tr><td>'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
