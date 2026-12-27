#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""أرشفة فعلية (Save Page Now) للسجلات اللي مالهاش دليل.

بيختلف عن archive_evidence.py اللي بيقرا فقط (wayback/available).
ده بيكتب: بيبعت الطلب لـ https://web.archive.org/save/<url> ويسجّل رابط اللقطة.

قواعد التشغيل (قرار main ٢٧ ديسمبر):
  • ٥٠ سجل في اليوم بالكتير.
  • فاصل ٤–٦ ثواني بين الطلبات.
  • وقف فورًا على 429 أو 503 — متحاولش تعيد بسرعة.
  • التقدّم في data/archive_saves.json (مفيش لمس لـ canonical).
  • المصادر بس: روابط خارجية http(s)، مش صفحات أقسام ولا روابط داخلية.
"""
import json, os, random, sys, time, urllib.error, urllib.parse, urllib.request

API = 'https://web.archive.org/save/%s'
UA = 'Mozilla/5.0 (compatible; ezz-library-archive/1.0; +https://ezz-library.pages.dev)'
STATE = 'data/archive_saves.json'
DAILY_CAP = 50


def load_state(root):
    p = os.path.join(root, STATE)
    if os.path.exists(p):
        return json.load(open(p, encoding='utf-8'))
    return {'days': {}, 'snapshots': {}, 'total': 0}


def save_state(root, st):
    p = os.path.join(root, STATE)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(st, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def candidates(root):
    d = json.load(open(os.path.join(root, 'data/canonical.json'), encoding='utf-8'))
    out = []
    for e in d['entries']:
        c = e['views'].get('catalog') or {}
        u = (c.get('url') or '').strip()
        if not u.startswith('http'):
            continue
        if u.startswith('https://ezz-library.pages.dev'):
            continue
        if any(v.get('evidence_url') for v in (e.get('views') or {}).values()):
            continue
        out.append((c.get('id'), u))
    return out


def save_one(url, timeout=60):
    req = urllib.request.Request(API % urllib.parse.quote(url, safe=':/?&=%#'), headers={'User-Agent': UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            final = r.geturl()
            return ('ok', final, r.status)
    except urllib.error.HTTPError as e:
        return ('http', str(e.code), e.code)
    except Exception as e:
        return ('err', str(e)[:80], 0)


def main(root, argv):
    limit = int(argv[argv.index('--limit') + 1]) if '--limit' in argv else 5
    today = time.strftime('%Y-%m-%d')
    st = load_state(root)
    done_today = st['days'].get(today, 0)
    if done_today >= DAILY_CAP:
        print(f'وصلنا سقف اليوم ({DAILY_CAP}) — نكمل بكرة')
        return 0
    budget = min(limit, DAILY_CAP - done_today)
    todo = [(i, u) for i, u in candidates(root) if u not in st['snapshots']][:budget]
    print(f'مرشحين للدورة: {len(todo)} · اتعمل النهاردة: {done_today} · إجمالي: {st["total"]}')
    ok = 0
    for n, (eid, url) in enumerate(todo, 1):
        kind, info, code = save_one(url)
        if kind == 'ok':
            st['snapshots'][url] = {'eid': eid, 'snapshot': info, 'at': time.strftime('%Y-%m-%dT%H:%M:%S')}
            st['total'] += 1
            st['days'][today] = st['days'].get(today, 0) + 1
            ok += 1
            print(f'  ✓ {eid} {url[:60]} → {info[:70]}')
        elif code in (429, 503):
            save_state(root, st)
            print(f'  ✗ توقف: {code} على {eid} — محاولة تانية بكرة')
            return 2
        else:
            print(f'  · {eid} {code} {info[:60]}')
        save_state(root, st)
        time.sleep(random.uniform(4, 6))
    save_state(root, st)
    left = len(candidates(root)) - len(st['snapshots'])
    print(f'اتأرشف في الدورة: {ok} · النهاردة: {st["days"].get(today,0)} · إجمالي: {st["total"]} · فاضل: {left}')
    return 0


if __name__ == '__main__':
    sys.exit(main('.', sys.argv[1:]))
