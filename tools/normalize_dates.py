#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يوحّد أي تاريخ ظاهر في صفحة على صيغة الموقع: ٢٨ ديسمبر ٢٠٢٦.

  python3 tools/normalize_dates.py .            # يطبّق
  python3 tools/normalize_dates.py . --check    # يفحص بس (exit 1 لو فيه تاريخ خام)
  python3 tools/normalize_dates.py . --limit 5  # أول ٥ صفحات بس

المشكلة (٢٨ ديسمبر ٢٠٢٦): ٣٥٩ صفحة كانت بتعرض تواريخ خام
(2026-12-20 · 30/7/2007 · 28-12-2026). أغلبها صفحات جاية من مولّدات خارج الريبو
(حزم edu وlaws)، فإصلاحها بالإيد بيرجع مع أول استيراد.

الحل: خطوة في السلسلة بعد كل المولّدات، بتعيد كتابة **النص الظاهر** بس.
مش بتلمس attributes (datetime= · content=) ولا JSON-LD — الماكينات محتاجة ISO.
"""
import os
import re
import sys

MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو',
          'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
SKIP_DIRS = {'.git', 'node_modules', 'pagefind', 'tools', 'img', 'fonts', 'data'}
HIDDEN = re.compile(r'<(script|style)\b[^>]*>.*?</\1>', re.S | re.I)

ISO = re.compile(r'\b(20\d{2})-(\d{1,2})-(\d{1,2})\b')
DMY_SLASH = re.compile(r'\b(\d{1,2})/(\d{1,2})/(20\d{2})\b')
DMY_DASH = re.compile(r'\b(\d{1,2})-(\d{1,2})-(20\d{2})\b')
# YYYY/M/D متسابة عن قصد: اللي فاضل بيها ٥ صفحات نصها قرار وزاري مقتبس
# («تحريرا في 2026/6/21») — تغيير تاريخ جوه نص قانوني مقتبس تحريف للنص،
# مش توحيد صيغة. متصلحهاش.


def ar(n):
    return str(n).translate(AR)


def fmt(d, m, y):
    if not (1 <= m <= 12 and 1 <= d <= 31):
        return None
    return '%s %s %s' % (ar(d), MONTHS[m - 1], ar(y))


_M = r'(?:يناير|فبراير|مارس|أبريل|مايو|يونيو|يوليو|أغسطس|سبتمبر|أكتوبر|نوفمبر|ديسمبر)'
LAT_DAY = re.compile(r'\b(\d{1,2})(\s*' + _M + r')')
LAT_YEAR = re.compile(r'(' + _M + r')(\s*)(\d{4})\b')


def fix_text(t):
    def iso(m):
        r = fmt(int(m.group(3)), int(m.group(2)), m.group(1))
        return r or m.group(0)

    def dmy(m):
        r = fmt(int(m.group(1)), int(m.group(2)), m.group(3))
        return r or m.group(0)
    t = ISO.sub(iso, t)
    t = DMY_SLASH.sub(dmy, t)
    t = DMY_DASH.sub(dmy, t)
    # أرقام لاتينية جنب اسم شهر عربي بتقلب ترتيبها في الـbidi:
    # «27 ديسمبر 2026» كانت تظهر «27 2026 ديسمبر». الحل أرقام عربية.
    t = LAT_DAY.sub(lambda m: ar(m.group(1)) + m.group(2), t)
    t = LAT_YEAR.sub(lambda m: m.group(1) + m.group(2) + ar(m.group(3)), t)
    return t


QUOTED = re.compile(r'(\b20\d{2}/\d{1,2}/\d{1,2}\b)(?!\s*\(كما ورد في الأصل\))')
AS_IS = ' (كما ورد في الأصل)'


def annotate_quoted(h):
    """تاريخ جوه نص قانوني مقتبس (2026/6/21) مايتغيّرش — بيتحط جنبه
    «كما ورد في الأصل» عشان الزائر يعرف إن الصيغة من المصدر مش من المكتبة."""
    parts = re.split(r'(<(?:script|style)\b[^>]*>.*?</(?:script|style)>)', h, flags=re.S | re.I)
    n = 0
    for idx, seg in enumerate(parts):
        if re.match(r'<(?:script|style)\b', seg, re.I):
            continue
        sub = re.split(r'(<[^>]*>)', seg)
        for i, p2 in enumerate(sub):
            if p2.startswith('<'):
                continue
            new, k = QUOTED.subn(lambda m: m.group(1) + AS_IS, p2)
            if k:
                n += k
                sub[i] = new
        parts[idx] = ''.join(sub)
    return ''.join(parts), n


def fix_html(h):
    # السكربتات والستايل بتتقصّ خالص (JSON-LD وdatetime لازم يفضلوا ISO)،
    # وبعدين النص الظاهر بس هو اللي بيتحوّل.
    parts = re.split(r'(<(?:script|style)\b[^>]*>.*?</(?:script|style)>)', h, flags=re.S | re.I)
    changed = 0
    for idx, seg in enumerate(parts):
        if re.match(r'<(?:script|style)\b', seg, re.I):
            continue
        sub = re.split(r'(<[^>]*>)', seg)
        for i, p in enumerate(sub):
            if p.startswith('<'):
                continue
            new = fix_text(p)
            if new != p:
                changed += 1
                sub[i] = new
        parts[idx] = ''.join(sub)
    return ''.join(parts), changed


def _unused(h):
    parts = re.split(r'(<[^>]*>)', h)
    changed = 0
    for i, p in enumerate(parts):
        if p.startswith('<'):
            continue
        new = fix_text(p)
        if new != p:
            changed += 1
            parts[i] = new
    return ''.join(parts), changed


def main(argv):
    root = [a for a in argv[1:] if not a.startswith('--')]
    root = root[0] if root else '.'
    check = '--check' in argv
    limit = None
    if '--limit' in argv:
        limit = int(argv[argv.index('--limit') + 1])

    scanned = fixed_pages = 0
    names = []
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in sorted(files):
            if not f.endswith('.html'):
                continue
            p = os.path.join(base, f)
            rel = os.path.relpath(p, root).replace(os.sep, '/')
            h = open(p, encoding='utf-8', errors='ignore').read()
            scanned += 1
            new, n = fix_html(h)
            new, k = annotate_quoted(new)
            if k:
                n += k
            if not n:
                continue
            fixed_pages += 1
            names.append(rel)
            if not check:
                open(p, 'w', encoding='utf-8').write(new)
            if limit and fixed_pages >= limit:
                break
    print('اتفحص %d صفحة · %d فيها تاريخ خام' % (scanned, fixed_pages))
    for n in names[:15]:
        print('   · ' + n)
    if len(names) > 15:
        print('   ... و%d كمان' % (len(names) - 15))
    if check and fixed_pages:
        print('FAIL: %d صفحة لسه فيها تاريخ خام' % fixed_pages)
        return 1
    print('OK: كل تاريخ ظاهر بصيغة الموقع')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
