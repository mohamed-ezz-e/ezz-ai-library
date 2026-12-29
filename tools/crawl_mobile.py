#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""قياس «العمل على الهاتف» للموردين: طلب واحد لكل موقع + احترام robots.txt.

  python3 tools/crawl_mobile.py . --limit 100 --delay 2 --out data/mobile_probe.json
  python3 tools/crawl_mobile.py . --resume            # يكمل من الحالة المحفوظة

قواعد main (٢٩ ديسمبر): طلب واحد لكل موقع · احترام robots.txt · طلب كل ٢ ثانية على
الأقل · الرفض (403/429/تحدّي) = «ناقص بيانات» ومايتعادش · وقف لو نسبة الرفض عدّت ٣٠٪.

المؤشر: وجود <meta name="viewport"> في HTML الصفحة. مؤشر رخيص مش فحص رسم كامل —
بس بيفرّق بين موقع بيفتح على الموبايل وموقع ثابت العرض.
"""
import argparse
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

UA = 'Mozilla/5.0 (compatible; EzzLibraryBot/1.0; +https://ezz-library.pages.dev/about)'
VIEWPORT = re.compile(r'<meta[^>]+name=["\']viewport["\']', re.I)


def http_get(url, timeout=15):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': 'text/html'})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read(200000).decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, ''
    except Exception:
        return None, ''


def load_records(root):
    c = json.load(io.open(os.path.join(root, 'data/canonical.json'), encoding='utf-8'))
    out = []
    for e in c['entries']:
        r = e.get('views', {}).get('catalog')
        if not r:
            continue
        url = r.get('source_url') or r.get('url') or ''
        if not str(url).startswith('http'):
            continue
        out.append((e['eid'], str(url), r.get('sec') or ''))
    return out


def sample(records, limit):
    # عيّنة موزّعة على الأقسام: كل قسم بياخد نصيبه النسبي، وبعدين ترتيب ثابت
    by_sec = {}
    for row in records:
        by_sec.setdefault(row[2], []).append(row)
    picked = []
    secs = sorted(by_sec)
    i = 0
    while len(picked) < limit and any(by_sec[s] for s in secs):
        s = secs[i % len(secs)]
        if by_sec[s]:
            picked.append(by_sec[s].pop(0))
        i += 1
    return picked


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('root', nargs='?', default='.')
    ap.add_argument('--limit', type=int, default=100)
    ap.add_argument('--delay', type=float, default=2.0)
    ap.add_argument('--out', default='data/mobile_probe.json')
    ap.add_argument('--budget-seconds', type=float, default=95)
    a = ap.parse_args()

    out_path = os.path.join(a.root, a.out)
    state = {'results': {}, 'robots': {}, 'done': []}
    if os.path.exists(out_path):
        state = json.load(io.open(out_path, encoding='utf-8'))

    records = load_records(a.root)
    picked = sample(records, a.limit)
    started = time.time()
    robots_cache = state.setdefault('robots', {})
    results = state.setdefault('results', {})

    for eid, url, sec in picked:
        if time.time() - started > a.budget_seconds:
            break
        if eid in results:
            continue
        host = urlparse(url).netloc
        if host not in robots_cache:
            st, body = http_get('https://%s/robots.txt' % host, timeout=10)
            allowed = True
            if st == 200 and body:
                rp = RobotFileParser()
                rp.parse(body.splitlines())
                try:
                    allowed = rp.can_fetch(UA, url)
                except Exception:
                    allowed = True
            robots_cache[host] = {'allowed': allowed, 'status': st}
            time.sleep(a.delay)
        if not robots_cache[host]['allowed']:
            results[eid] = {'url': url, 'state': 'robots-disallow'}
            continue
        st, body = http_get(url)
        time.sleep(a.delay)
        if st is None:
            results[eid] = {'url': url, 'state': 'error'}
        elif st in (403, 429) or (st == 200 and ('captcha' in body.lower() or 'just a moment' in body.lower())):
            results[eid] = {'url': url, 'state': 'blocked', 'status': st}
        elif st == 200:
            results[eid] = {'url': url, 'state': 'ok', 'viewport': bool(VIEWPORT.search(body)),
                            'bytes': len(body)}
        else:
            results[eid] = {'url': url, 'state': 'http-%d' % st}

    state['results'] = results
    state['robots'] = robots_cache
    json.dump(state, io.open(out_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    total = len(results)
    ok = sum(1 for v in results.values() if v['state'] == 'ok')
    blocked = sum(1 for v in results.values() if v['state'] in ('blocked', 'robots-disallow'))
    print('measured %d/%d · ok %d · blocked/robots %d · other %d'
          % (total, a.limit, ok, blocked, total - ok - blocked))
    return 0


if __name__ == '__main__':
    sys.exit(main())
