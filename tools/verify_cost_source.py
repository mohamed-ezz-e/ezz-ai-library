#!/usr/bin/env python3
"""Re-check records that carry a cost sentence but no source URL.

    python3 tools/verify_cost_source.py . --limit 40
    python3 tools/verify_cost_source.py . --report

A record with `cost_evidence` and no `cost_source` is not proof: nobody can tell
which page that sentence was read from. This pass opens the record's own `url`
and looks for the same sentence in the page text.

  · sentence found      -> cost_source = the URL that was actually read,
                           cost_checked = today
  · sentence not found  -> cost_evidence = null, cost_reason = the reason,
                           cost_checked = today (no source, no evidence)
  · page blocked/failed -> nothing written, retried later

Rules kept from the cost probe: one visit per host per day, a delay between
requests, robots.txt respected, and a blocked host is left alone for three days.
Nothing is ever inferred: a value without a sentence from its own page is null.
"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

STATE = 'data/verify_source_state.json'
UA = 'Mozilla/5.0 (compatible; ezz-library-source-check/1.0)'
DELAY = 1.2


def load(p, d):
    try:
        return json.load(open(p, encoding='utf-8'))
    except (OSError, ValueError):
        return d


def norm(t):
    t = re.sub(r'\s+', ' ', t or '').strip().lower()
    return t


def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'ar,en;q=0.8'})
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.geturl(), r.read().decode('utf-8', 'replace')


def visible(html):
    html = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', html, flags=re.S | re.I)
    txt = re.sub(r'<[^>]+>', ' ', html)
    txt = txt.replace('&nbsp;', ' ').replace('&amp;', '&').replace('&quot;', '"')
    return re.sub(r'\s+', ' ', txt).strip()


def robots_ok(url):
    p = urllib.parse.urlparse(url)
    rp = '%s://%s/robots.txt' % (p.scheme, p.netloc)
    try:
        req = urllib.request.Request(rp, headers={'User-Agent': UA})
        txt = urllib.request.urlopen(req, timeout=15).read().decode('utf-8', 'replace')
    except Exception:
        return None
    active, disallow = False, []
    for line in txt.splitlines():
        line = line.split('#')[0].strip()
        if not line or ':' not in line:
            continue
        k, v = line.split(':', 1)
        k, v = k.strip().lower(), v.strip()
        if k == 'user-agent':
            active = (v == '*')
        elif k == 'disallow' and active and v:
            disallow.append(v)
    path = p.path or '/'
    return not any(path.startswith(d) for d in disallow)


def source_only(can):
    """سجلات عندها cost_source وجملة مفقودة — الحالة المعاكسة."""
    out = []
    for e in can['entries']:
        c = (e.get('views') or {}).get('catalog')
        if not c or not c.get('cost_source'):
            continue
        ev = c.get('cost_evidence') or c.get('cost_class_evidence')
        if ev and len(str(ev)) >= 20 and ' ' in str(ev):
            continue
        out.append((e['eid'], c))
    return out


def main(argv):
    root = [a for a in argv[1:] if not a.startswith('--')]
    root = root[0] if root else '.'
    st_path = os.path.join(root, STATE)
    st = load(st_path, {'visits': {}, 'blocked': {}, 'done': {}})
    today = time.strftime('%Y-%m-%d')

    can_path = os.path.join(root, 'data/canonical.json')
    can = json.load(open(can_path, encoding='utf-8'))

    todo = []
    for e in can['entries']:
        c = (e.get('views') or {}).get('catalog')
        if not c:
            continue
        ev = c.get('cost_evidence') or c.get('cost_class_evidence')
        if not ev or c.get('cost_source'):
            continue
        url = (c.get('url') or '').strip()
        todo.append((e['eid'], c, url, ev))

    if '--from-source' in argv:
        from cost_probe import classify, visible as vis
        todo_s = source_only(can)
        lim = int(argv[argv.index('--limit') + 1]) if '--limit' in argv else 40
        got = drop = blk = skip = 0
        for eid, c in todo_s:
            if got + drop + blk >= lim:
                break
            url = (c.get('cost_source') or '').strip()
            host = urllib.parse.urlparse(url).netloc
            if st['visits'].get(host) == today or (st['blocked'].get(host) or '') > today:
                skip += 1
                continue
            st['visits'][host] = today
            if robots_ok(url) is False:
                c['cost_source'] = None
                c['cost_reason'] = 'robots-disallowed'
                st['done'][eid] = 'dropped'
                drop += 1
                continue
            try:
                final, html = fetch(url)
            except urllib.error.HTTPError as e:
                c['cost_reason'] = 'الصفحة ردت %d — غير متحقق' % e.code
                st['blocked'][host] = time.strftime('%Y-%m-%d', time.localtime(time.time() + 3 * 86400))
                blk += 1
                time.sleep(DELAY)
                continue
            except Exception:
                blk += 1
                time.sleep(DELAY)
                continue
            label, quote = classify(vis(html))
            if quote:
                c['cost_evidence'] = quote[:140]
                c['cost_class_evidence'] = None
                c['cost_source'] = final
                c['cost_checked'] = today
                c.pop('cost_reason', None)
                st['done'][eid] = 'confirmed'
                got += 1
            else:
                c['cost_source'] = None
                c['cost_reason'] = 'مفيش جملة تسعير في الصفحة — اتشال اللينك'
                c['cost_checked'] = today
                st['done'][eid] = 'dropped'
                drop += 1
            time.sleep(DELAY)
        json.dump(can, open(can_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        json.dump(st, open(st_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('مصدر فقط: جملة اتأكدت %d · اتشال اللينك %d · محجوب %d · اتخطى %d' % (got, drop, blk, skip))
        return 0

    if '--report' in argv:
        print('سجلات بدليل بلا مصدر: %d · اتحقق: %d · اترجّع: %d'
              % (len(todo), sum(1 for v in st['done'].values() if v == 'confirmed'),
                 sum(1 for v in st['done'].values() if v == 'dropped')))
        return 0

    limit = 40
    if '--limit' in argv:
        limit = int(argv[argv.index('--limit') + 1])

    # قيمة زي "terms/notes" أو "cost=paid" مش جملة من صفحة: دي توكن من تصنيف قديم.
    # مفيش صفحة تتفتح عشان تتأكد من توكن، فبتتشال فورًا بسببها الحقيقي.
    def is_sentence(t):
        return bool(t) and len(t) >= 20 and ' ' in t

    token_only = [(eid, c, ev) for eid, c, url, ev in todo if not is_sentence(ev)]
    todo = [t for t in todo if is_sentence(t[3])]

    confirmed = dropped = blocked = skipped = 0
    for eid, c, url, ev in todo:
        if confirmed + dropped + blocked >= limit:
            break
        if not url.startswith('http'):
            continue
        host = urllib.parse.urlparse(url).netloc
        if st['visits'].get(host) == today:
            skipped += 1
            continue
        if (st['blocked'].get(host) or '') > today:
            skipped += 1
            continue
        st['visits'][host] = today
        ok = robots_ok(url)
        if ok is False:
            st['blocked'][host] = time.strftime('%Y-%m-%d', time.localtime(time.time() + 3 * 86400))
            c['cost_reason'] = 'robots-disallowed'
            c['cost_evidence'] = None
            c['cost_class_evidence'] = None
            st['done'][eid] = 'dropped'
            dropped += 1
            continue
        try:
            final, html = fetch(url)
        except urllib.error.HTTPError as e:
            c['cost_reason'] = 'الصفحة ردت %d — غير متحقق' % e.code
            st['blocked'][host] = time.strftime('%Y-%m-%d', time.localtime(time.time() + 3 * 86400))
            blocked += 1
            time.sleep(DELAY)
            continue
        except Exception:
            blocked += 1
            time.sleep(DELAY)
            continue

        text = norm(visible(html))
        if norm(ev) in text:
            c['cost_source'] = final
            c['cost_checked'] = today
            c.pop('cost_reason', None)
            st['done'][eid] = 'confirmed'
            confirmed += 1
        else:
            c['cost_evidence'] = None
            c['cost_class_evidence'] = None
            c['cost_reason'] = 'الجملة مش موجودة في الصفحة — اتشال الدليل بلا مصدر'
            c['cost_checked'] = today
            st['done'][eid] = 'dropped'
            dropped += 1
        time.sleep(DELAY)

    for eid, c, ev in token_only:
        c['cost_evidence'] = None
        c['cost_class_evidence'] = None
        c['cost_reason'] = 'الحقل كان توكن تصنيف مش جملة من صفحة — اتشال'
        st['done'][eid] = 'dropped'
        dropped += 1

    json.dump(can, open(can_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(st, open(st_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('اتأكد %d · اترجّع %d · محجوب %d · اتخطى (هوست اتزار النهاردة أو محجوب) %d'
          % (confirmed, dropped, blocked, skipped))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
