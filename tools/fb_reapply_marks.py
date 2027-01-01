#!/usr/bin/env python3
"""يركّب تعليمات فيسبوك من نسختنا على نسخة main بعد رفض الدفع.

ليه (١ يناير ٢٠٢٧): نفس سبب `telegram_reapply_marks.py`. لو تشغيل تاني دفع
`data/post_queue.json` قبلنا، الـrebase بيفشل والـabort بيرجّع الكوميت على قاعدة
قديمة فالدفع يترفض كل مرة. بناخد نسخة main ونعيد تركيب **حقول fb_* بس** من
نسختنا، عشان اللي بيسجّل «البوست ده اتنشر» ما يضيعش — ضياعه معناه بوست مكرر
على صفحة عامة.

الاستخدام:
    python3 tools/fb_reapply_marks.py /tmp/ours-queue.json data/post_queue.json
"""
import json
import sys

FIELDS = ('fb_state', 'fb_claim_at', 'fb_claim_run', 'fb_post_id', 'fb_permalink',
          'fb_published_at', 'fb_created_time', 'fb_kind', 'fb_error')


def main(argv):
    if len(argv) != 2:
        raise SystemExit('usage: fb_reapply_marks.py OURS THEIRS')
    ours_path, theirs_path = argv
    ours = json.load(open(ours_path, encoding='utf-8'))
    theirs = json.load(open(theirs_path, encoding='utf-8'))

    mine = {s.get('guid'): s for s in ours.get('slots', [])}
    touched = 0
    for slot in theirs.get('slots', []):
        src = mine.get(slot.get('guid'))
        if not src:
            continue
        for f in FIELDS:
            if f in src:
                if slot.get(f) != src[f]:
                    slot[f] = src[f]
                    touched += 1
    # إعدادات الطابور بتاعتنا كمان: من غيرها الناشر مش عارف fb_since
    for k in ('fb_since', 'fb_late_window_minutes', 'fb_note'):
        if k in ours and theirs.get(k) != ours[k]:
            theirs[k] = ours[k]
            touched += 1
    with open(theirs_path, 'w', encoding='utf-8') as fh:
        json.dump(theirs, fh, ensure_ascii=False, indent=1)
        fh.write('\n')
    print('reapplied %d facebook field(s)' % touched)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
