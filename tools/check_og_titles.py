#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة عناوين المشاركة: og:title / og:description / twitter:* لازم تخص الصفحة نفسها.

السبب (٣١ ديسمبر ٢٠٢٦): صفحات /paths و/numbers و/adawat و/search-all اتولّدت من
قالب about.html، فحملت معاها **عنوان ووصف «عن المكتبة»**. الصفحة نفسها كانت
صح، لكن أي حد يشارك اللينك على واتساب أو تليجرام كان بيشوف عنوان صفحة تانية.

القاعدة: وسم المشاركة ممنوع يكون مطابقًا لعنوان أو وصف **صفحة أخرى** وهو مختلف
عن عنوان الصفحة نفسها. ده بيمسك النسخ من قالب، ومش بيتدخل في العناوين القصيرة
المقصودة (صفحات السجلات بتستخدم اسم المورد).

    python3 tools/check_og_titles.py .          # يفحص
    python3 tools/check_og_titles.py . --json   # للقراءة الآلية
"""
import json
import os
import re
import sys

SKIP_DIRS = {'.git', 'node_modules', 'data'}

TITLE = re.compile(r'<title>(.*?)</title>', re.S)
DESC = re.compile(r'<meta\s+name="description"\s+content="([^"]*)"', re.S)
OG_TITLE = re.compile(r'<meta\s+property="og:title"\s+content="([^"]*)"', re.S)
OG_DESC = re.compile(r'<meta\s+property="og:description"\s+content="([^"]*)"', re.S)
TW_TITLE = re.compile(r'<meta\s+name="twitter:title"\s+content="([^"]*)"', re.S)
TW_DESC = re.compile(r'<meta\s+name="twitter:description"\s+content="([^"]*)"', re.S)


def pages(root):
    out = []
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            if not f.endswith('.html'):
                continue
            p = os.path.join(base, f)
            rel = os.path.relpath(p, root).replace(os.sep, '/')
            try:
                html = open(p, encoding='utf-8').read()
            except (UnicodeDecodeError, OSError):
                continue
            def one(rx):
                m = rx.search(html)
                return m.group(1).strip() if m else None
            out.append({'page': rel, 'title': one(TITLE), 'desc': one(DESC),
                        'og_title': one(OG_TITLE), 'og_desc': one(OG_DESC),
                        'tw_title': one(TW_TITLE), 'tw_desc': one(TW_DESC)})
    return out


def index_by(rows, key):
    idx = {}
    for r in rows:
        v = r.get(key)
        if v:
            idx.setdefault(v, []).append(r['page'])
    return idx


def run(root):
    rows = pages(root)
    by_title = index_by(rows, 'title')
    by_desc = index_by(rows, 'desc')
    bad = []
    for r in rows:
        p = r['page']
        for tag, key, idx, own in (
                ('og:title', 'og_title', by_title, 'title'),
                ('twitter:title', 'tw_title', by_title, 'title'),
                ('og:description', 'og_desc', by_desc, 'desc'),
                ('twitter:description', 'tw_desc', by_desc, 'desc')):
            v = r.get(key)
            if not v:
                continue
            if v == r.get(own):
                continue
            others = [x for x in idx.get(v, []) if x != p]
            if others:
                bad.append({'page': p, 'tag': tag, 'value': v,
                            'belongs_to': others[0]})
    return rows, bad


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    root = args[0] if args else '.'
    rows, bad = run(root)
    if '--json' in sys.argv:
        print(json.dumps({'pages': len(rows), 'bad': bad}, ensure_ascii=False, indent=1))
    else:
        print('فحص عناوين المشاركة: %d صفحة · %d مخالفة' % (len(rows), len(bad)))
        for b in bad[:40]:
            print('  %s | %s = «%s» — العنوان ده بتاع %s' %
                  (b['page'], b['tag'], b['value'][:70], b['belongs_to']))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
