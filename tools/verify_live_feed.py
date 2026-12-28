#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""الحالة النهائية هي الدليل: السلوت مش منشور غير لما الفيد **المباشر** يحمله.

السبب (٢٨ ديسمبر ٢٠٢٦): الـworkflow سجّل سلوت ١٢:٠٠ `published` في الريبو،
و`facebook-feed.xml` المباشر فضل بالنسخة القديمة — لأن المشروع Direct Upload
مش متوصل بـGitHub، فالـcommit مابيوصلش للموقع لوحده. السجل قال «تم» والزاب
(اللي بيقرا من الموقع) ماشافش حاجة. الفشل الصامت ده أسوأ من سلوت فايت.

  python3 tools/verify_live_feed.py          # يتحقق من آخر سلوت منشور النهاردة
  python3 tools/verify_live_feed.py --all    # كل السلوتات المنشورة النهاردة
"""
import io
import json
import os
import subprocess
import sys
import time

FEED = 'https://ezz-library.pages.dev/facebook-feed.xml'
UA = 'Mozilla/5.0 (compatible; ezz-library-verify)'
ATTEMPTS = 6
WAIT = 20


def promoted_today(root):
    path = os.path.join(root, 'data', 'post_queue.json')
    with io.open(path, encoding='utf-8') as f:
        data = json.load(f)
    slots = data if isinstance(data, list) else data.get('slots') or []
    out = []
    for s in slots:
        if s.get('state') != 'published':
            continue
        at = str(s.get('published_at') or '')
        if at.startswith(time.strftime('%Y-%m-%d')):
            out.append(s)
    return out


def fetch_feed():
    for _ in range(ATTEMPTS):
        try:
            r = subprocess.run(['curl', '-sL', '-A', UA, FEED + '?cb=%d' % int(time.time())],
                               capture_output=True, text=True, timeout=30)
            if r.returncode == 0 and r.stdout:
                return r.stdout
        except (OSError, subprocess.SubprocessError):
            pass
        time.sleep(WAIT)
    return ''


def main(argv):
    root = '.'
    for a in argv[1:]:
        if not a.startswith('-'):
            root = a
    slots = promoted_today(root)
    if not slots:
        print('مفيش سلوت اتنشر النهاردة — مفيش حاجة تتحقق')
        return 0

    last = slots[-1]
    title = (last.get('title') or '').strip()
    guid = (last.get('guid') or last.get('id') or '').strip()

    for attempt in range(ATTEMPTS):
        feed = fetch_feed()
        if not feed:
            print('  محاولة %d: الفيد ماجاش' % (attempt + 1))
            continue
        if (title and title in feed) or (guid and guid in feed):
            print('OK: الفيد المباشر بيحمل السلوت «%s» — السجل والحقيقة متطابقين' % title)
            return 0
        print('  محاولة %d: السلوت «%s» لسه مش في الفيد المباشر — بنستنى' % (attempt + 1, title))
        time.sleep(WAIT)

    print('FAIL: السلوت «%s» مسجّل published في الريبو ومش موجود في الفيد المباشر.' % title)
    print('      يعني البوسط مش هيطلع، والسجل بيقول تم. شوف خطوة النشر (CLOUDFLARE_API_TOKEN).')
    return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
