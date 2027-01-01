#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""إرسال روابط الموقع لمحركات البحث عبر IndexNow — بلا حساب ولا صلاحية.

IndexNow بيبلّغ **Bing وYandex وSeznam** — **مش جوجل**. جوجل محتاجة Search
Console، وده محتاج صاحب الموقع. السكربت ده بيغطي اللي نقدر نغطيه لوحدنا.

بياخد الروابط من خرائط الموقع المنشورة (مش قائمة مكتوبة بالإيد)، وبيبعت على
دفعات (٥٠٠ رابط) ويسجّل كود كل دفعة في data/indexnow_log.json — عشان «اتبعت»
تبقى رقم مش وعد.

قاعدة محمد (٢ يناير ٢٠٢٧): ممنوع يتبعت نفس الرابط أكتر من مرة في اليوم — السكربت
بيقرا data/indexnow_sent.json (رابط → يوم آخر إرسال) وبيتخطّى اللي اتبعت النهاردة.

  python3 tools/indexnow.py              # يبعت على دفعات ويسجّل
  python3 tools/indexnow.py --dry-run    # يطبع العدد وبس
  python3 tools/indexnow.py --limit 50   # دفعة صغيرة للاختبار
"""
import glob
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOST = 'ezz-library.pages.dev'
ENDPOINT = 'https://api.indexnow.org/indexnow'
BATCH = 500
LOG = os.path.join(ROOT, 'data', 'indexnow_log.json')
SENT = os.path.join(ROOT, 'data', 'indexnow_sent.json')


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


def today():
    return time.strftime('%Y-%m-%d', time.gmtime())


def already_sent():
    """الروابط اللي اتبعتت النهاردة — عشان مفيش رابط يتكرر في نفس اليوم."""
    try:
        with open(SENT, encoding='utf-8') as fh:
            d = json.load(fh)
    except (OSError, ValueError):
        return {}
    return d.get('urls') or {} if d.get('day') == today() else {}


def remember(urls, sent_map):
    for u in urls:
        sent_map[u] = today()
    os.makedirs(os.path.dirname(SENT), exist_ok=True)
    with open(SENT, 'w', encoding='utf-8') as fh:
        json.dump({'day': today(), 'urls': sent_map}, fh, ensure_ascii=False, separators=(',', ':'))


def post(k, batch):
    body = json.dumps({'host': HOST, 'key': k,
                       'keyLocation': 'https://%s/%s.txt' % (HOST, k),
                       'urlList': batch}).encode()
    req = urllib.request.Request(ENDPOINT, data=body, headers={
        'Content-Type': 'application/json; charset=utf-8',
        'User-Agent': 'ezz-library-indexnow/1.0'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, ''
    except urllib.error.HTTPError as e:
        try:
            return e.code, e.read().decode('utf-8', 'ignore')[:200]
        except Exception:
            return e.code, ''
    except Exception as e:
        return 0, str(e)[:200]


def main(argv):
    k = key()
    if not k:
        print('FAIL: مفيش ملف مفتاح IndexNow في جذر الموقع')
        return 1
    all_urls = urls()
    limit = None
    if '--limit' in argv:
        limit = int(argv[argv.index('--limit') + 1])
        all_urls = all_urls[:limit]
    if '--dry-run' in argv:
        sent_map = already_sent()
        todo = [u for u in all_urls if u not in sent_map]
        print('مفتاح: %s · روابط في الخريطة: %d · هتتبعت: %d · اتخطّى النهاردة: %d · دفعات: %d'
              % (k, len(all_urls), len(todo), len(all_urls) - len(todo),
                 (len(todo) + BATCH - 1) // BATCH))
        return 0
    sent_map = already_sent()
    skipped = [u for u in all_urls if u in sent_map]
    all_urls = [u for u in all_urls if u not in sent_map]
    if skipped:
        print('اتخطّى %d رابط اتبعت النهاردة خلاص' % len(skipped))
    sent = accepted = rejected = 0
    details = []
    for i in range(0, len(all_urls), BATCH):
        batch = all_urls[i:i + BATCH]
        code, err = post(k, batch)
        sent += len(batch)
        if code in (200, 202):
            accepted += len(batch)
        else:
            rejected += len(batch)
        if code in (200, 202):
            remember(batch, sent_map)
        details.append({'batch': i // BATCH + 1, 'urls': len(batch), 'http': code, 'error': err})
        print('دفعة %d: %d رابط → HTTP %s%s'
              % (i // BATCH + 1, len(batch), code, (' — ' + err) if err else ''))
        time.sleep(1)
    log = {'at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'key': k,
           'sent': sent, 'accepted': accepted, 'rejected': rejected,
           'skipped_already_today': len(skipped),
           'note': 'IndexNow بيبلّغ Bing وYandex وSeznam — مش جوجل',
           'batches': details}
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, 'w', encoding='utf-8') as fh:
        json.dump(log, fh, ensure_ascii=False, indent=1)
    print('الإجمالي: %d رابط · اتقبل %d · اترفض %d · اتخطّى (اتبعت النهاردة) %d'
          % (sent, accepted, rejected, len(skipped)))
    return 0 if rejected == 0 else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
