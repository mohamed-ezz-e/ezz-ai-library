#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""إرسال كل روابط الموقع لمحركات البحث عبر IndexNow — بلا حساب ولا صلاحية.

ليه: الموقع مالوش Search Console، و`site:` بيرجّع صفر. IndexNow مسار مفتوح
(Bing · Yandex · Seznam) بيقبل قائمة روابط طول ما فيه ملف مفتاح على الموقع
نفسه. بياخد الروابط من خرائط الموقع المنشورة، مش من قائمة مكتوبة بالإيد.

  python3 tools/indexnow.py            # يبعت
  python3 tools/indexnow.py --dry-run  # يطبع العدد وبس
"""
import glob
import json
import os
import re
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOST = 'ezz-library.pages.dev'
ENDPOINT = 'https://api.indexnow.org/indexnow'


def key():
    for path in glob.glob(os.path.join(ROOT, '[0-9a-f]' * 32 + '.txt')):
        return os.path.basename(path)[:-4]
    return None


def urls():
    out = []
    for path in sorted(glob.glob(os.path.join(ROOT, 'sitemap-*.xml'))):
        with open(path, encoding='utf-8') as fh:
            out.extend(re.findall(r'<loc>\s*(https://[^<\s]+)\s*</loc>', fh.read()))
    seen, uniq = set(), []
    for u in out:
        if u not in seen:
            seen.add(u)
            uniq.append(u)
    return uniq


def main(argv):
    k = key()
    if not k:
        print('FAIL: مفيش ملف مفتاح IndexNow في جذر الموقع')
        return 1
    all_urls = urls()
    if '--dry-run' in argv:
        print('مفتاح: %s · روابط: %d' % (k, len(all_urls)))
        return 0
    # IndexNow بيقبل ١٠٠٠٠ رابط في الطلب الواحد
    body = json.dumps({'host': HOST, 'key': k, 'keyLocation': 'https://%s/%s.txt' % (HOST, k),
                       'urlList': all_urls[:10000]}).encode()
    req = urllib.request.Request(ENDPOINT, data=body,
                                 headers={'Content-Type': 'application/json; charset=utf-8'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            print('IndexNow: HTTP %d · %d رابط' % (r.status, len(all_urls[:10000])))
            return 0 if r.status in (200, 202) else 1
    except Exception as e:
        print('FAIL: IndexNow — %s' % e)
        return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
