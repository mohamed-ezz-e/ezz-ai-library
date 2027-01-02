#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""حقل واحد لحدّ المجانية: `cost_cap`.

قاعدة ٢ يناير ٢٠٢٧ (مراجعة المحتوى): صفة «مجاني» لوحدها ادعاء ناقص — لازم
معاها حدّها (سقف/خطة/شرط)، واللي مفيش له حدّ منشور يتكتب «مجاني بسقف غير معلن».

الحقل:
    'unstated'  الصفحة اتقرت ومفيش سقف منشور → اللابل على الصفحة والكارت
                بيقول «مجاني بسقف غير معلن»
    نص عربي    الحدّ نفسه (سقف رقمي أو خطة أو شرط) → بيتعرض في سطر
                «حدّ المجانية» تحت سطر التكلفة

الأداة بتملا `unstated` للسجلات اللي `cost=free` ومفيش عندها حدّ مسجّل في
`cost_reason`/`cost_evidence`. السجل اللي عنده حدّ مسجّل مابتلمسوش — الحدّ
نفسه محتاج قراءة، مش تخمين.

الاستخدام: python3 tools/set_cost_cap.py [.] [--apply]
"""
import io
import json
import os
import re
import sys

CANON = 'data/canonical.json'
CAP_MARK = re.compile(r'(\d|\$|€|سقف|خطة|بحدود|حدّ|\bحد\b)')


def has_cap(v):
    s = ' '.join(str(v.get(k) or '') for k in ('cost_reason', 'cost_evidence'))
    return bool(CAP_MARK.search(s))


def main(argv):
    root = [a for a in argv[1:] if not a.startswith('--')]
    root = root[0] if root else '.'
    apply = '--apply' in argv
    path = os.path.join(root, CANON)
    try:
        d = json.load(io.open(path, encoding='utf-8'))
        entries = d['entries']
    except Exception as e:  # noqa: BLE001
        print('مش قادر أقرا %s — %s' % (CANON, e))
        return 3
    sync_label = '--sync-label' in argv
    if sync_label:
        # اللابل المخزّن لازم يطابق اللي بيتعرض. سجل cost=free وسقفه مش معلوم
        # ولابله لسه «مجاني» = تناقض بين الحقل والصفحة، والزائر بيشوف المؤهَّل.
        fixed = 0
        for e in entries:
            v = (e.get('views') or {}).get('catalog')
            if not v or (v.get('cost') or '') != 'free':
                continue
            if str(v.get('cost_cap') or '').strip() != 'unstated':
                continue
            if str(v.get('cost_ar') or '').strip() == 'مجاني بسقف غير معلن':
                continue
            v['cost_ar'] = 'مجاني بسقف غير معلن'
            fixed += 1
        print('cost_ar اتزامن مع اللابل المؤهَّل: %d' % fixed)
        if fixed and apply:
            io.open(path, 'w', encoding='utf-8').write(
                json.dumps(d, ensure_ascii=False, indent=1) + '\n')
            print('اتكتب في %s' % CANON)
        elif fixed:
            print('(تجربة — مفيش كتابة. زوّد --apply)')
        return 0
    set_unstated = 0
    left_with_cap = 0
    for e in entries:
        v = (e.get('views') or {}).get('catalog')
        if not v or (v.get('cost') or '') != 'free':
            continue
        cap = str(v.get('cost_cap') or '').strip()
        if cap:
            continue
        if has_cap(v):
            left_with_cap += 1
            continue
        v['cost_cap'] = 'unstated'
        set_unstated += 1
    print('cost=free بلا حدّ منشور → unstated: %d · عنده حدّ مسجّل (اتساب): %d'
          % (set_unstated, left_with_cap))
    if apply and set_unstated:
        io.open(path, 'w', encoding='utf-8').write(
            json.dumps(d, ensure_ascii=False, indent=1) + '\n')
        print('اتكتب في %s' % CANON)
    elif set_unstated:
        print('(تجربة — مفيش كتابة. زوّد --apply)')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
