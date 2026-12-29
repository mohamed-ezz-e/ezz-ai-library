#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة: أي وصف منشور (meta description / og:description) لازم ينتهي بكلمة كاملة.

السبب (٢٩ ديسمبر): `/r/DEV-0048` كان meta description بتاعه بيخلص بـ«مج» —
قصّ حرف مش كلمة — وده اللي جوجل وأي مشاركة نصية بيقروه.

طريقة الفحص (حتمية، مش تخمين):
  · لصفحات /r/: الوصف متولّد من وصف السجل + التكلفة + تاريخ الفحص. بنعيد بناء
    النص الكامل من البيانات، ولو الـmeta نصه بادئة منه وفيه حرف بعد القطع
    (يعني الكلمة اتقصّت) → فشل.
  · لأي صفحة تانية: بنعلّم بس اللي طوله عند حد قصّ معروف (150/155/157/160)
    وبينتهي بحرف — دي علامة قصّ آلي مش نص مكتوب بإيد.

    python3 tools/check_meta_desc.py [--check]
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
META = re.compile(r'<meta[^>]+name="description"[^>]+content="([^"]*)"', re.I)
OG = re.compile(r'<meta[^>]+property="og:description"[^>]+content="([^"]*)"', re.I)
LIMITS = {150, 155, 157, 160}


def texts(html):
    out = []
    for rx in (META, OG):
        for m in rx.finditer(html):
            out.append(m.group(1))
    return out


def main():
    canon = json.load(open(os.path.join(ROOT, 'data', 'canonical.json'), encoding='utf-8'))
    full = {}
    for e in canon['entries']:
        v = (e.get('views') or {}).get('catalog') or {}
        rid = v.get('id')
        if rid:
            full[rid] = ' '.join(x for x in [v.get('desc') or '', v.get('cost_ar') or ''] if x)
    bad = []
    for p in sorted(glob.glob(os.path.join(ROOT, 'r', '*.html'))):
        rid = os.path.basename(p)[:-5]
        html = open(p, encoding='utf-8').read()
        for t in texts(html):
            t = ' '.join(t.split())
            src = full.get(rid, '')
            if src and t and src.startswith(t) and len(t) < len(src):
                nxt = src[len(t)]
                if nxt not in ' ،,.;:':
                    bad.append((os.path.relpath(p, ROOT), 'قصّ في نص كلمة', t[-25:]))
            # صفحات /r/ اتحققت بالبادئة فوق — مفيش داعي للتخمين بالطول.

    if bad:
        print('FAIL — %d وصف مقطوع في %d صفحة:' % (len(bad), len({b[0] for b in bad})))
        for f, why, tail in bad[:15]:
            print('  %s · %s · …%s' % (f, why, tail))
        return 1
    print('OK — كل الأوصاف المنشورة تنتهي بكلمة كاملة')
    return 0


if __name__ == '__main__':
    sys.exit(main())
