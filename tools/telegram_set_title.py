#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يوحّد عنوان قناة تليجرام على الاسم الكامل — ويتحقق من النداء.

قرار محمد (٢ يناير ٢٠٢٧): اسم المكتبة المعتمد «مكتبة عز للذكاء الاصطناعي»،
وعنوان القناة يتغير ليه. الـ@Ezz_library ما بيتغيّرش — العنوان بس.

الأداة idempotent: بتقرا العنوان الحالي (getChat)، ولو مش مطابق بتنادي
setChatTitle، وبعدها بتقرا تاني (getChat) — والنجاح من القراءة التانية مش من
كود الخروج.

    TELEGRAM_BOT_TOKEN=... TELEGRAM_CHAT_ID=@Ezz_library python3 tools/telegram_set_title.py
"""
import json
import os
import sys
import urllib.parse
import urllib.request

TITLE = 'مكتبة عز للذكاء الاصطناعي'
API = 'https://api.telegram.org/bot%s/%s'


def call(token, method, **params):
    data = urllib.parse.urlencode(params).encode()
    req = urllib.request.Request(API % (token, method), data=data)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def main():
    token = os.environ.get('TELEGRAM_BOT_TOKEN', '').strip()
    chat = os.environ.get('TELEGRAM_CHAT_ID', '').strip()
    if not token or not chat:
        print('SKIP: مفيش توكن أو chat id في البيئة')
        return 0
    cur = call(token, 'getChat', chat_id=chat)
    if not cur.get('ok'):
        print('FAIL: getChat — %s' % cur.get('description'))
        return 1
    before = (cur['result'].get('title') or '').strip()
    print('العنوان الحالي: %s' % before)
    if before == TITLE:
        print('OK: العنوان مطابق بالفعل — مفيش نداء')
        return 0
    res = call(token, 'setChatTitle', chat_id=chat, title=TITLE)
    if not res.get('ok'):
        print('FAIL: setChatTitle — %s' % res.get('description'))
        return 1
    after = call(token, 'getChat', chat_id=chat)
    now = (after.get('result', {}).get('title') or '').strip() if after.get('ok') else ''
    print('العنوان بعد النداء: %s' % now)
    if now != TITLE:
        print('FAIL: العنوان ما اتغيّرش فعلًا')
        return 1
    print('OK: العنوان اتغيّر واتأكد بالقراءة')
    return 0


if __name__ == '__main__':
    sys.exit(main())
