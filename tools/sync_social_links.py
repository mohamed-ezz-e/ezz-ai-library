#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""قنوات المكتبة الرسمية تبقى في كل نص بينزل عن المكتبة.

القنوات: الموقع · صفحة فيسبوك · قناة تليجرام · مجموعة فيسبوك · إنستجرام ·
يوتيوب · تيك توك. الأول خمسة كانوا في نصوص الطابور، والاتنين الجداد (يوتيوب
وتيك توك) بيتضافوا هنا لكل نص فيه بلوك «روابط مكتبة عز الرسمية».

Idempotent: النص اللي فيه الرابطين ما بيتغيّرش.

    python3 tools/sync_social_links.py          # يصلّح النصوص
    python3 tools/sync_social_links.py --check  # يخرج 1 لو فيه نص ناقص
"""
import json
import sys

QUEUE = 'data/post_queue.json'
FEED = 'data/feed_manual.json'
INSTA = 'https://www.instagram.com/ezz.ailibrary'
YOUTUBE = 'https://www.youtube.com/@ezzlibraryai'
TIKTOK = 'https://www.tiktok.com/@ezzlibrary'

ADD = (
    '\n\n▶️ سادسًا: قناة المكتبة على يوتيوب\n' + YOUTUBE +
    '\n\n🎵 سابعًا: المكتبة على تيك توك\n' + TIKTOK
)


def fix(text):
    if not text or YOUTUBE in text:
        return text
    if INSTA not in text:
        return text
    i = text.find(INSTA)
    j = text.find('\n', i)
    if j == -1:
        return text + ADD
    return text[:j] + ADD + text[j:]


def main(argv):
    check = '--check' in argv
    changed = 0
    q = json.load(open(QUEUE, encoding='utf-8'))
    for s in q.get('slots', []):
        for key in ('description', 'note'):
            if key in s:
                new = fix(s[key])
                if new != s[key]:
                    changed += 1
                    if not check:
                        s[key] = new
    if not check:
        json.dump(q, open(QUEUE, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        open(QUEUE, 'a', encoding='utf-8').write('\n')
    try:
        items = json.load(open(FEED, encoding='utf-8'))
    except FileNotFoundError:
        items = []
    fch = 0
    for it in items:
        for key in ('description', 'desc', 'body'):
            if key in it:
                new = fix(it[key])
                if new != it[key]:
                    fch += 1
                    if not check:
                        it[key] = new
    if fch and not check:
        json.dump(items, open(FEED, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        open(FEED, 'a', encoding='utf-8').write('\n')
    print('%s: %d نص في الطابور · %d في الفيد' % ('ناقص' if check else 'اتصلح', changed, fch))
    if check and (changed or fch):
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
