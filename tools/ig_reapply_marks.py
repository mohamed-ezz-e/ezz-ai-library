#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يركّب تعليمات إنستجرام من نسختنا على نسخة main بعد رفض الدفع.

نفس سبب `fb_reapply_marks.py`: لو تشغيل تاني دفع `data/post_queue.json` قبلنا،
ضياع `ig_state=published` معناه بوست مكرر على حساب عام.

    python3 tools/ig_reapply_marks.py /tmp/ours-queue.json data/post_queue.json
"""
import json
import sys

FIELDS = ('ig_state', 'ig_claim_at', 'ig_claim_run', 'ig_media_id', 'ig_permalink',
          'ig_published_at', 'ig_error')


def main(argv):
    if len(argv) != 2:
        raise SystemExit('usage: ig_reapply_marks.py OURS THEIRS')
    ours = json.load(open(argv[0], encoding='utf-8'))
    theirs = json.load(open(argv[1], encoding='utf-8'))
    mine = {s.get('guid'): s for s in ours.get('slots', [])}
    touched = 0
    for slot in theirs.get('slots', []):
        src = mine.get(slot.get('guid'))
        if not src:
            continue
        for f in FIELDS:
            if f in src and slot.get(f) != src[f]:
                slot[f] = src[f]
                touched += 1
    for k in ('ig_since', 'ig_late_window_minutes'):
        if k in ours and theirs.get(k) != ours[k]:
            theirs[k] = ours[k]
            touched += 1
    with open(argv[1], 'w', encoding='utf-8') as fh:
        json.dump(theirs, fh, ensure_ascii=False, indent=1)
        fh.write('\n')
    print('reapplied %d instagram field(s)' % touched)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
