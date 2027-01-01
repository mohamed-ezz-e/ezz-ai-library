#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""صورة قناة تليجرام = بانر المكتبة، مقصوصة مربعة عشان الدايرة.

قرار محمد (٢ يناير ٢٠٢٧): «غير البانر في الصفحة والقنوات للبانر دا». صورة
القناة بتظهر دايرة، فالبانر العريض (١٢٨٠×٤٧٦) لو اترفع زي ما هو بيتقص من
الجنبين ويضيع الاسم. الملف `img/telegram-channel-photo-512.png` (٥١٢×٥١٢) معمول
من نص البانر: الكتاب + «مكتبة عز للذكاء الاصطناعي» + اللينك كلهم جوه الدايرة.

idempotent: بعد كل نجاح بنسجّل `file_unique_id` في
`data/telegram_channel_photo.json`؛ لو القناة لسه على نفس الصورة مفيش نداء.
والنجاح من **القراءة بعد النداء** (getChat) مش من كود الخروج.

    TELEGRAM_BOT_TOKEN=... TELEGRAM_CHAT_ID=@Ezz_library python3 tools/telegram_set_photo.py
"""
import json
import os
import sys
import urllib.parse
import urllib.request
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PHOTO = os.path.join(ROOT, 'img', 'telegram-channel-photo-512.png')
STATE = os.path.join(ROOT, 'data', 'telegram_channel_photo.json')
API = 'https://api.telegram.org/bot%s/%s'


def call(token, method, files=None, **params):
    if not files:
        data = urllib.parse.urlencode(params).encode()
        req = urllib.request.Request(API % (token, method), data=data)
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    boundary = '----ezztg' + uuid.uuid4().hex
    parts = []
    for k, v in params.items():
        parts.append(('--%s\r\nContent-Disposition: form-data; name="%s"\r\n\r\n%s\r\n'
                      % (boundary, k, v)).encode('utf-8'))
    for name, (filename, payload, ctype) in files.items():
        parts.append(('--%s\r\nContent-Disposition: form-data; name="%s"; filename="%s"\r\n'
                      'Content-Type: %s\r\n\r\n' % (boundary, name, filename, ctype)).encode('utf-8'))
        parts.append(payload)
        parts.append(b'\r\n')
    parts.append(('--%s--\r\n' % boundary).encode('utf-8'))
    req = urllib.request.Request(API % (token, method), data=b''.join(parts),
                                 headers={'Content-Type':
                                          'multipart/form-data; boundary=%s' % boundary})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)


def current_photo_id(token, chat):
    out = call(token, 'getChat', chat_id=chat)
    if not out.get('ok'):
        return None, out.get('description') or 'getChat failed'
    photo = (out.get('result') or {}).get('photo') or {}
    return photo.get('file_unique_id'), ''


def saved():
    try:
        with open(STATE, encoding='utf-8') as fh:
            return (json.load(fh) or {}).get('file_unique_id')
    except (OSError, ValueError):
        return None


def main():
    token = os.environ.get('TELEGRAM_BOT_TOKEN', '').strip()
    chat = os.environ.get('TELEGRAM_CHAT_ID', '').strip()
    if not token or not chat:
        print('SKIP: مفيش توكن أو chat id في البيئة')
        return 0
    if not os.path.exists(PHOTO):
        print('FAIL: مفيش ملف الصورة %s' % PHOTO)
        return 1
    before, err = current_photo_id(token, chat)
    if err:
        print('FAIL: %s' % err)
        return 1
    print('صورة القناة الحالية: %s' % (before or '(بدون)'))
    if before and before == saved():
        print('OK: القناة على صورة البانر بالفعل — مفيش نداء')
        return 0
    with open(PHOTO, 'rb') as fh:
        payload = fh.read()
    res = call(token, 'setChatPhoto', files={'photo': ('channel.png', payload, 'image/png')},
               chat_id=chat)
    if not res.get('ok'):
        print('FAIL: setChatPhoto — %s' % res.get('description'))
        return 1
    after, err = current_photo_id(token, chat)
    if err or not after:
        print('FAIL: مقدرتش أقرا الصورة بعد النداء (%s)' % err)
        return 1
    print('صورة القناة بعد النداء: %s' % after)
    if after == before:
        print('FAIL: الصورة ما اتغيّرتش فعلًا')
        return 1
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    with open(STATE, 'w', encoding='utf-8') as fh:
        json.dump({'file_unique_id': after, 'source': 'img/telegram-channel-photo-512.png',
                   'set_at': __import__('time').strftime('%Y-%m-%dT%H:%M:%SZ',
                                                         __import__('time').gmtime())},
                  fh, ensure_ascii=False, indent=1)
        fh.write('\n')
    print('OK: الصورة اتغيّرت واتأكدت بالقراءة')
    return 0


if __name__ == '__main__':
    sys.exit(main())
