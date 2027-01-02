#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""نشر كاردة قسم على قناة تليجرام: بوست واحد — الصورة مع كابشن قصير فيه رابط القسم.

الكاردة والكابشن في الريبو (media/)، والبوت هو نفس بوت القناة، فمفيش نسخة تانية
من الروابط أو النصوص. البوست ده مش جزء من video/schedule.json ولا من طابور
المنشورات، فمابيستهلكش سلوت.

    python3 tools/telegram_card.py --card languages
    python3 tools/telegram_card.py --card ai --dry-run
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from telegram_publish import CAPTION_LIMIT, send_photo  # noqa: E402

CARDS = {
    'languages': ('media/section-languages.png', 'media/section-languages.caption.txt'),
    'ai': ('media/section-ai.png', 'media/section-ai.caption.txt'),
}


def main(argv):
    dry = '--dry-run' in argv
    card = argv[argv.index('--card') + 1].strip() if '--card' in argv else ''
    if card not in CARDS:
        raise SystemExit('--card لازم يكون واحد من: %s' % ', '.join(sorted(CARDS)))
    photo, cap_file = CARDS[card]
    with open(cap_file, encoding='utf-8') as f:
        caption = f.read().strip()
    if len(caption) > CAPTION_LIMIT:
        raise SystemExit('caption %d حرف > %d' % (len(caption), CAPTION_LIMIT))
    # (٢ يناير ٢٠٢٧) قائمة «ممنوع النشر»: الكارتين اليدويين بقوا ممنوعين، والبديل
    # يتولّد من canonical — مش صورة متجمّدة في media/.
    ban_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                            'data', 'no_publish.json')
    if os.path.exists(ban_path):
        import json as _json
        with open(ban_path, encoding='utf-8') as f:
            banned = {a['path']: a for a in _json.load(f).get('assets', [])}
        if photo in banned:
            a = banned[photo]
            raise SystemExit('ممنوع النشر: %s — %s\nالبديل: %s'
                             % (photo, a.get('reason', ''), a.get('replacement', '')))
    token = os.environ.get('TELEGRAM_BOT_TOKEN', '').strip()
    if not dry and not token:
        raise SystemExit('TELEGRAM_BOT_TOKEN مش موجود')
    chat = os.environ.get('TELEGRAM_CHAT_ID', '').strip() or '@Ezz_library'
    res = send_photo(token, chat, photo, caption, dry)
    print('card=%s message_id=%s date=%s' % (card, res.get('message_id'), res.get('date')))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
