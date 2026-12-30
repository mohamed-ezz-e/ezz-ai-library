#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""إعادة تركيب «السلوت اتنشر» على نسخة main من الكيو — من غير ما نضيّع أي حاجة تانية.

بيتستخدم في `.github/workflows/telegram-post.yml` لما الرفع يترفض: بدل ما ناخد
نسختنا من `data/post_queue.json` بالكامل (فتضيع تغييرات حد تاني)، أو ناخد نسخة
main (فيضيع سجل إننا بعتنا — والتشغيل اللي بعده يبعت تاني)، بناخد نسخة main
ونعيد لزق **التغيير الوحيد** اللي عملناه: تعليم السلوت المنشور.

    python3 tools/telegram_reapply_marks.py /tmp/ours-queue.json data/post_queue.json

بيرجّع 0 لو ركّب علامة واحدة على الأقل، و1 لو ملقاش ولا علامة يركّبها —
وساعتها الـworkflow بيفشل بصوت عالي بدل ما ينشر تاني.

السبب (main · ٣٠ ديسمبر ٢٠٢٦): ٧ بوستات مكررة على قناة @Ezz_library في ٢٩
ديسمبر، لأن البوست طلع والحالة مااتحفظتش. الملف ده سجل، مش ملف مشتق.
"""
import json
import sys

MARKS = ('telegram_sent_at', 'telegram_message_id', 'telegram_chat')


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 2
    ours_path, main_path = argv[1], argv[2]
    with open(ours_path, encoding='utf-8') as f:
        ours = json.load(f)
    with open(main_path, encoding='utf-8') as f:
        target = json.load(f)

    by_guid = {s.get('guid'): s for s in target.get('slots') or []}
    applied = 0
    for slot in ours.get('slots') or []:
        if slot.get('telegram_state') != 'published':
            continue
        t = by_guid.get(slot.get('guid'))
        if t is None or t.get('telegram_state') == 'published':
            continue
        t['telegram_state'] = 'published'
        for k in MARKS:
            if slot.get(k):
                t[k] = slot[k]
        applied += 1
        print('ركّبت علامة النشر على: %s' % slot.get('guid'))

    with open(main_path, 'w', encoding='utf-8') as f:
        json.dump(target, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print('علامات اتركّبت: %d' % applied)
    return 0 if applied else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
