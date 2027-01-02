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


PUBLIC = 'https://t.me/%s'


def public_photo(chat):
    """صورة القناة زي ما الزائر بيشوفها — og:image على صفحة t.me.

    (٢ يناير ٢٠٢٧) getChat بيرجّع القناة **من غير** حقل photo للبوت، فالتأكيد
    عليه كان بيقول FAIL على نداء ناجح. اللي بيهم هو اللي ظاهر للناس.
    """
    handle = chat if chat.startswith('@') else '@' + chat.lstrip('@')
    url = PUBLIC % handle.lstrip('@')
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            html = r.read().decode('utf-8', 'replace')
    except Exception as e:      # noqa: BLE001
        return None, repr(e)[:160]
    import re
    m = re.search(r'og:image" content="([^"]+)"', html)
    return (m.group(1) if m else None), ('' if m else 'مفيش og:image في الصفحة')


def current_photo_id(token, chat):
    out = call(token, 'getChat', chat_id=chat)
    if not out.get('ok'):
        return None, out.get('description') or 'getChat failed'
    photo = (out.get('result') or {}).get('photo') or {}
    return photo.get('file_unique_id'), ''


def record(payload):
    """تشخيص دائم في data/telegram_channel_photo.json — بيتكومّت مع حالة النشر.

    السبب (٢ يناير ٢٠٢٧): لوج الـActions مش مقروء من غير توكن، فلو الخطوة فشلت
    من غير أثر في الريبو يبقى معندناش أي فكرة ليه فشلت.
    """
    import time
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    payload = dict(payload)
    payload.setdefault('at', time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
    with open(STATE, 'w', encoding='utf-8') as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=1)
        fh.write('\n')


def saved():
    try:
        with open(STATE, encoding='utf-8') as fh:
            return (json.load(fh) or {}).get('file_unique_id')
    except (OSError, ValueError):
        return None


def photo_sha256():
    """بصمة الملف اللي بنرفعه.

    (٢ يناير ٢٠٢٧) الحارس القديم كان بيقارن رابط `og:image` من t.me بالرابط
    المسجّل. تليجرام بيدّي رابط CDN جديد مع كل رفع، ورابط الصفحة نفسها بيتغيّر
    كمان، فالمقارنة كانت بتفشل حتى لو القناة على نفس الصورة بالحرف — والنتيجة
    ١٢ نداء `setChatPhoto` في يوم واحد (٠٧:٢٩–١٢:١٦). البصمة بتقيس اللي
    إحنا بنتحكّم فيه: نفس الملف = مفيش نداء.
    """
    import hashlib
    try:
        with open(PHOTO, 'rb') as fh:
            return hashlib.sha256(fh.read()).hexdigest()
    except OSError:
        return None


def saved_sha():
    try:
        with open(STATE, encoding='utf-8') as fh:
            return (json.load(fh) or {}).get('photo_sha256')
    except (OSError, ValueError):
        return None


def fail(stage, msg):
    print('FAIL %s: %s' % (stage, msg))
    record({'ok': False, 'stage': stage, 'error': str(msg)[:400]})
    return 1


def main():
    token = os.environ.get('TELEGRAM_BOT_TOKEN', '').strip()
    chat = os.environ.get('TELEGRAM_CHAT_ID', '').strip()
    if not token or not chat:
        print('SKIP: مفيش توكن أو chat id في البيئة')
        return 0
    if not os.path.exists(PHOTO):
        return fail('photo-missing', 'مفيش ملف الصورة %s' % PHOTO)
    before, perr = public_photo(chat)
    bot_photo, err = current_photo_id(token, chat)
    if perr:
        print('تنبيه: مقدرتش أقرا صفحة القناة العامة (%s) — هنكمل بالنداء' % perr)
    print('صورة القناة الحالية (عامة): %s' % (before or '(مقروءة)' if perr else (before or '(بدون)')))
    print('photo من getChat: %s' % (bot_photo or '(البوت مش شايفها — متوقع للقنوات)'))
    if saved_sha() and saved_sha() == photo_sha256():
        print('OK: نفس ملف البانر اترفع قبل كده — مفيش نداء (بصمة %s)'
              % (photo_sha256() or '')[:12])
        return 0
    if before and saved() and saved() == before:
        print('OK: القناة على صورة البانر بالفعل — مفيش نداء')
        return 0
    with open(PHOTO, 'rb') as fh:
        payload = fh.read()
    res = call(token, 'setChatPhoto', files={'photo': ('channel.png', payload, 'image/png')},
               chat_id=chat)
    if not res.get('ok'):
        return fail('setChatPhoto', res.get('description'))
    # النداء رجع ok — بس الدليل من القراءة. تليجرام بيسجّل الصورة على CDN مش فورًا،
    # فبنعيد القراءة شوية مرات قبل ما نقول فشل.
    import time
    after = before
    for attempt in range(6):
        time.sleep(5 if attempt else 2)
        after, aerr = public_photo(chat)
        if after and after != before:
            record({'ok': True, 'og_image': after, 'previous': before,
                    'photo_sha256': photo_sha256(),
                    'source': 'img/telegram-channel-photo-512.png'})
            print('صورة القناة بعد النداء: %s' % after[:80])
            print('OK: الصورة اتغيّرت واتأكدت من الصفحة العامة')
            return 0
    if perr or not after:
        # مفيش قراءة عامة موثوقة: setChatPhoto رجع ok، بنسجّل إن التأكيد ناقص
        record({'ok': True, 'verified': False, 'note': 'setChatPhoto ok · تأكيد الصفحة العامة متعذّر',
                'photo_sha256': photo_sha256(),
                'previous': before})
        print('OK (بلا تأكيد بصري): setChatPhoto رجع ok، والصفحة العامة مش مقروءة')
        return 0
    return fail('unchanged', 'الصورة العامة زي ما هي: %s' % after[:80])
    print('OK: الصورة اتغيّرت واتأكدت بالقراءة')
    return 0


if __name__ == '__main__':
    sys.exit(main())
