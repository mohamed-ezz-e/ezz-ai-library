#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""الـguid معرّف ثابت — مش وقت. والوقت الوحيد هو `slot`.

قرار main ٢ يناير ٢٠٢٧ (اختيار «أ»): مفيش إعادة تسمية للـguids — الهجرة
بتمس ملفات الميديا وسجلات يوتيوب/تيك توك والمخاطرة أكبر من الفايدة. بدلها
البوابة دي بتنوّه لما الساعة/التاريخ المكتوبين في الاسم يختلفوا عن `slot`،
عشان محدش يقرا الاسم كأنه موعد (اللي حصل في مراجعة الميديا: «0800» ووقته
١٠:٠٠).

مش بوابة فشل: بتطبع تحذيرات وبترجع ٠. الفشل الحقيقي (وقت بلا offset أو وقت
مش مقروء) مكانه `tools/queue_promote.py` — اللي بيمنع النشر أصلًا.
"""
import json
import re
import sys

QUEUE = 'data/post_queue.json'
GUID_TIME = re.compile(r'-(\d{4})-(\d{4})-(\d{2})-(\d{2})$')


def main(argv):
    root = [a for a in argv[1:] if not a.startswith('--')]
    root = root[0] if root else '.'
    try:
        data = json.load(open(root + '/' + QUEUE, encoding='utf-8'))
    except Exception as e:  # noqa: BLE001
        print('مش قادر أقرا %s — %s' % (QUEUE, e))
        return 3
    slots = data.get('slots') or []
    same = 0
    diff = []
    for s in slots:
        guid = (s.get('guid') or '').strip()
        raw = (s.get('slot') or '').strip()
        m = GUID_TIME.search(guid)
        if not m or len(raw) < 16:
            continue
        gh, gd = m.group(1), m.group(2) + '-' + m.group(3) + '-' + m.group(4)
        sh, sd = raw[11:16].replace(':', ''), raw[:10]
        if (gh, gd) == (sh, sd):
            same += 1
            continue
        diff.append((guid, raw, s.get('state') or s.get('telegram_state') or ''))
    print('guid مطابق للـslot: %d · مختلف: %d (الاسم معرّف ثابت — الوقت من slot)'
          % (same, len(diff)))
    for guid, raw, st in diff[:20]:
        print('::warning::guid %s اسمه بيقول وقت غير slot=%s (state=%s) — '
              'الوقت المعتمد هو slot' % (guid, raw, st or '؟'))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
