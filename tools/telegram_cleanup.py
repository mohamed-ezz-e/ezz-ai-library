#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يمسح الرسايل المذكورة بالمعرّف في data/cleanup-messages.txt من قناة المكتبة.

بيتندّه من `.github/workflows/cleanup-messages.yml` — والسكربت ده موجود بدل
heredoc جوّه الـYAML، لأن الـheredoc كان بيبدأ من عمود صفر فبيكسر بلوك `run: |`
والـworkflow ما بيعملش jobs خالص (١٣:٣٤ و١٦:٢٢ — تشغيلين فشلوا من غير job).

    TELEGRAM_BOT_TOKEN=... TELEGRAM_CHAT_ID=@Ezz_library python3 tools/telegram_cleanup.py
"""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

LIST = 'data/cleanup-messages.txt'
API = 'https://api.telegram.org/bot%s/%s'


def call(token, method, payload):
    data = urllib.parse.urlencode(payload).encode()
    req = urllib.request.Request(API % (token, method), data=data)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try:
            return json.load(e)
        except Exception:
            return {'ok': False, 'description': 'HTTP %s' % e.code}
    except Exception as e:
        return {'ok': False, 'description': type(e).__name__}


def ids(path):
    out = []
    for line in open(path, encoding='utf-8'):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        if line.isdigit():
            out.append(int(line))
    return out


def main():
    token = os.environ.get('TELEGRAM_BOT_TOKEN', '').strip()
    chat = os.environ.get('TELEGRAM_CHAT_ID', '@Ezz_library').strip() or '@Ezz_library'
    if not token:
        print('::error::TELEGRAM_BOT_TOKEN مش موجود')
        return 1
    chat_info = call(token, 'getChat', {'chat_id': chat})
    r = chat_info.get('result') or {}
    print('chat_id=%s type=%s username=%s' % (r.get('id'), r.get('type'), r.get('username')))
    todo = ids(LIST)
    if not todo:
        print('مفيش معرّفات في %s' % LIST)
        return 0
    bad = 0
    for mid in todo:
        res = call(token, 'deleteMessage', {'chat_id': chat, 'message_id': mid})
        ok = res.get('ok')
        print('message %s -> ok=%s %s' % (mid, ok, res.get('description', '')))
        if ok is not True:
            bad += 1
            print('::error::مسح الرسالة %s فشل: %s' % (mid, res.get('description', '')))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
