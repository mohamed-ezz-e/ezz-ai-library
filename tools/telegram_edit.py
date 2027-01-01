#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تعديل بوست منشور على قناة تيليجرام — من غير ما التوكن يبان في أي مكان.

ليه (١ يناير ٢٠٢٧، main): بوست ١٦٤ فيه سطر أرقام مكرر، وبوست ١٦٢ مكتوب فيه
«تاريخ آخر تحقق» بدل «آخر فحص للرابط». التعديل لازم يحصل على القناة نفسها،
والتوكن موجود في GitHub secrets بس — فالتعديل بيتنفّذ من الـworkflow،
والسكربت بياخد التوكن من البيئة.

    python3 tools/telegram_edit.py --message-id 164 --text-file /tmp/new.txt
    python3 tools/telegram_edit.py --message-id 162 --text-file /tmp/new.txt --caption

`--caption` للبوستات اللي فيها ميديا (فيديو/صورة) — تيليجرام بيرفض
editMessageText عليها وبيطلب editMessageCaption.
"""
import json
import os
import sys
import urllib.parse
import urllib.request

API = 'https://api.telegram.org/bot'


def main(argv):
    token = os.environ.get('TELEGRAM_BOT_TOKEN') or ''
    chat = os.environ.get('TELEGRAM_CHAT_ID') or '@Ezz_library'
    if not token:
        print('FAIL: TELEGRAM_BOT_TOKEN مش موجود في البيئة')
        return 2
    mid = text = None
    caption = '--caption' in argv
    for i, a in enumerate(argv):
        if a == '--message-id':
            mid = argv[i + 1]
        if a == '--text-file':
            text = open(argv[i + 1], encoding='utf-8').read()
    if not mid or not text:
        print('FAIL: لازم --message-id و--text-file')
        return 2
    method = 'editMessageCaption' if caption else 'editMessageText'
    payload = {'chat_id': chat, 'message_id': mid}
    payload['caption' if caption else 'text'] = text
    data = urllib.parse.urlencode(payload).encode('utf-8')
    req = urllib.request.Request(API + token + '/' + method, data=data)
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            body = json.loads(r.read().decode('utf-8'))
    except Exception as e:  # noqa: BLE001
        print('FAIL: %s' % e)
        return 1
    if not body.get('ok'):
        print('FAIL: %s' % json.dumps(body, ensure_ascii=False)[:300])
        return 1
    print('OK: %s عدّل الرسالة %s' % (method, mid))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
