#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة صيغة التاريخ: أي تاريخ ظاهر للزائر لازم يكون بصيغة الموقع.

  python3 tools/check_date_formats.py .           # فحص (FAIL لو فيه مخالفة)
  python3 tools/check_date_formats.py . --report  # سرد بلا فشل

الصيغة المعتمدة واحدة: **٢٨ ديسمبر ٢٠٢٦** (أرقام عربية + شهر عربي + سنة).

السبب (٢٨ ديسمبر ٢٠٢٦): صفحة «الكتب المجانية» الجديدة طلعت بتاريخ خام
«28-12-2026» — صيغة خامسة بعد ما نضّفنا الأربعة القديمة. المشكلة مش الشكل:
كل صفحة جديدة بتخترع صيغتها، والاتساق بيتكسر بصمت ومحدش بياخد باله.

الصيغ الممنوعة في **النص الظاهر**: 2026-12-28 · 28-12-2026 · 2026/12/28 ·
28/12/2026 · Dec 28, 2026.

مش بنلمس الـattributes: datetime="…" وcontent="…" وJSON-LD لازم يفضلوا ISO
عشان الماكينات — بنفحص النص الظاهر بس.
"""
import json
import os
import re
import sys

BASELINE = 'data/date_format_baseline.json'

SKIP_DIRS = {'.git', 'node_modules', 'pagefind', 'tools', 'img', 'fonts', 'data'}
RAW = [
    (re.compile(r'\b20\d{2}-\d{1,2}-\d{1,2}\b'), 'YYYY-MM-DD'),
    (re.compile(r'\b\d{1,2}-\d{1,2}-20\d{2}\b'), 'DD-MM-YYYY'),
    (re.compile(r'\b20\d{2}/\d{1,2}/\d{1,2}\b'), 'YYYY/MM/DD'),
    (re.compile(r'\b\d{1,2}/\d{1,2}/20\d{2}\b'), 'DD/MM/YYYY'),
    (re.compile(r'\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{1,2},\s*20\d{2}\b'),
     'Mon DD, YYYY'),
]
TAG = re.compile(r'<[^>]+>')
# محتوى مش ظاهر للزائر: سكربتات وأنماط
HIDDEN = re.compile(r'<(script|style)\b[^>]*>.*?</\1>', re.S | re.I)


def visible(html):
    html = HIDDEN.sub(' ', html)
    return TAG.sub(' ', html)


def load_baseline(root):
    try:
        d = json.load(open(os.path.join(root, BASELINE), encoding='utf-8'))
        return set(d.get('pages') or [])
    except (OSError, ValueError):
        return set()


def main(root, argv):
    report = '--report' in argv
    freeze = '--freeze' in argv
    baseline = load_baseline(root)
    fails, known = [], []
    scanned = 0
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            if not f.endswith('.html'):
                continue
            p = os.path.join(base, f)
            rel = os.path.relpath(p, root).replace(os.sep, '/')
            try:
                txt = visible(open(p, encoding='utf-8', errors='ignore').read())
            except OSError:
                continue
            scanned += 1
            for rx, name in RAW:
                m = rx.search(txt)
                if m:
                    line = '%s: تاريخ بصيغة %s — «%s»' % (rel, name, m.group(0))
                    (known if rel in baseline else fails).append(line)
                    break
    print('اتفحص %d صفحة HTML' % scanned)
    if freeze:
        pages = sorted(set(l.split(':')[0] for l in fails + known))
        json.dump({'note': 'صفحات فيها تاريخ بصيغة خام — قائمة مجمّدة، لازم تنزل. '
                           'أي صفحة جديدة بصيغة خام = FAIL.',
                   'frozen_at': '2026-12-28', 'count': len(pages), 'pages': pages},
                  open(os.path.join(root, BASELINE), 'w', encoding='utf-8'),
                  ensure_ascii=False, indent=1)
        print('اتجمّد %d صفحة في %s' % (len(pages), BASELINE))
        return 0
    if known:
        print('  (قائمة مجمّدة: %d صفحة قديمة — الرقم لازم ينزل)' % len(known))
    if fails:
        print('FAIL — %d صفحة **جديدة** فيها تاريخ بصيغة خام (المعتمد: ٢٨ ديسمبر ٢٠٢٦):' % len(fails))
        for f in fails[:30]:
            print('  ' + f)
        if len(fails) > 30:
            print('  ... و%d كمان' % (len(fails) - 30))
        return 1
    if not report:
        print('OK: كل تاريخ ظاهر بصيغة الموقع')
    return 0


if __name__ == '__main__':
    root = [a for a in sys.argv[1:] if not a.startswith('--')]
    sys.exit(main(root[0] if root else '.', sys.argv))
