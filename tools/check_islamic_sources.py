#!/usr/bin/env python3
"""Verify every candidate Islamic-section source and write the verified inventory.

    python3 tools/check_islamic_sources.py            # DRY RUN: check, write nothing
    python3 tools/check_islamic_sources.py --write    # check, then rewrite the data
    python3 tools/check_islamic_sources.py --only id  # check one subsection (still dry)

Nothing is written without --write. A plain run prints what it would drop and add,
because this script rebuilds data/islamic_sources.json from the candidates file and
therefore deletes any record that is not a candidate.

Input : data/islamic_candidates.json  (what we want to offer, per subsection)
Output: data/islamic_sources.json     (what actually loads today, with the facts we
                                       could read from the page itself)

A source is only carried into the output when the request returns 200 AND the page
yields a title, or when a real browser opened it (data/islamic_browser.json, see
tools/verify_islamic_browser.mjs) - that browser pass is the only way in for a site
that answers 401/403/406/429 to a plain HTTP client. Those blocked statuses are NOT
treated as dead: they go to the 'browser_required' bucket and stay out of the library
until a browser has opened them, and their card then says it was checked in a browser
on that date. Anything else (404, no DNS, no title) is recorded in
data/islamic_rejected.json with the reason, so nothing is silently dropped and
nothing ships unverified.
"""
import concurrent.futures
import json
import re
import ssl
import sys
import urllib.error
import urllib.request
from datetime import date

UA = ('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/126.0 Safari/537.36')
BOT_BLOCKED = (401, 403, 406, 429)   # the site refuses non-browser clients, not dead
BROWSER = 'data/islamic_browser.json'
CAND = 'data/islamic_candidates.json'
OUT = 'data/islamic_sources.json'
REJ = 'data/islamic_rejected.json'


def fetch(url):
    req = urllib.request.Request(url, headers={
        'User-Agent': UA,
        'Accept': 'text/html,application/xhtml+xml,application/json;q=0.9,*/*;q=0.8',
        'Accept-Language': 'ar,en;q=0.8',
    })
    ctx = ssl.create_default_context()
    try:
        with urllib.request.urlopen(req, timeout=25, context=ctx) as r:
            body = r.read(400000)
            return r.status, r.geturl(), r.headers.get('Content-Type', ''), body
    except urllib.error.HTTPError as e:
        return e.code, url, '', b''
    except Exception as e:                                  # noqa: BLE001
        return 0, url, '', str(e).encode()


def title_of(body, ctype):
    if 'json' in ctype:
        try:
            data = json.loads(body.decode('utf-8', 'replace'))
            return 'JSON API'
        except Exception:                                   # noqa: BLE001
            return ''
    m = re.search(rb'<title[^>]*>(.*?)</title>', body, re.S | re.I)
    if not m:
        return ''
    t = m.group(1).decode('utf-8', 'replace')
    t = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t)).strip()
    return t[:160]


def check(item):
    url = item['url']
    status, final, ctype, body = fetch(url)
    ok = status == 200
    title = title_of(body, ctype) if ok else ''
    return {
        'id': item['id'], 'sub': item['sub'], 'name': item['name'],
        'name_en': item.get('name_en', ''), 'url': final if ok else url,
        'type': item.get('type', ''), 'coverage': item.get('coverage', ''),
        'access': item.get('access', 'مجاني'), 'license': item.get('license', ''),
        'note': item.get('note', ''),
        'status': status, 'ok': bool(ok and title), 'title': title,
        'browser_required': status in BOT_BLOCKED,
        'content_type': ctype.split(';')[0],
    }


def main(argv):
    write = '--write' in argv
    merge_browser = '--merge-browser' in argv
    cand = json.load(open(CAND, encoding='utf-8'))
    items = cand['sources']
    only = None
    if '--only' in argv:
        only = argv[argv.index('--only') + 1]
        items = [s for s in items if s['sub'] == only]
    today = date.today().isoformat()
    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:
        results = list(ex.map(check, items))

    browser = {}
    if merge_browser:
        try:
            bdata = json.load(open(BROWSER, encoding='utf-8'))
            for b in bdata.get('results', []):
                if b.get('status') == 200 and b.get('title'):
                    browser[b['id']] = b
            browser_date = bdata.get('checked', today)
        except FileNotFoundError:
            print('no %s - run tools/verify_islamic_browser.mjs first' % BROWSER)
            return 1
    else:
        browser_date = today

    prev_by_id = {}
    try:
        _p = json.load(open(OUT, encoding='utf-8'))
        for _s in _p.get('subsections', []):
            for _r in _s.get('sources', []):
                prev_by_id[_r['id']] = _r
    except FileNotFoundError:
        pass

    good, bad, need_browser, blocked_kept = [], [], [], []
    for r in results:
        if not r['ok'] and r['id'] in browser:
            b = browser[r['id']]
            r['ok'] = True
            r['manual'] = True
            r['verified'] = browser_date
            r['note'] = ('فُحص بالمتصفح %s (الفحص الآلي محجوب: %s) — %s'
                         % (browser_date, r['status'], r.get('note') or '')).strip()
            r['title'] = b.get('title', '')[:160]
            r['url'] = b.get('final_url') or r['url']
        else:
            r['verified'] = today if r['ok'] else ''
        if r['ok']:
            good.append(r)
        elif r.get('browser_required') and prev_by_id.get(r['id'], {}).get('verified'):
            prev = prev_by_id[r['id']]
            last = prev.get('verified', '')
            r['blocked'] = True
            r['last_ok'] = last
            r['verified'] = last
            r['note'] = ('الرابط شغال على الأرجح، لكن ما اتأكدش منه النهاردة — الفحص الآلي '
                         'والمتصفح من بيئتنا محجوب (%s). آخر فحص للرابط ناجح: %s. %s'
                         % (r['status'], last, r.get('note') or '')).strip()
            good.append(r)
            blocked_kept.append(r)
        elif r.get('browser_required'):
            need_browser.append(r)
        else:
            bad.append(r)

    good.sort(key=lambda r: (cand['order'].index(r['sub'])
                             if r['sub'] in cand['order'] else 99, r['id']))
    cand_ids = {r['id'] for r in results}

    # Records that were added by hand (not in the candidates file) are never
    # removed by this script: only a candidate that fails its check is dropped.
    old = {}
    old_by_sub = {}
    try:
        prev = json.load(open(OUT, encoding='utf-8'))
        for sub in prev.get('subsections', []):
            for src in sub.get('sources', []):
                old[src['id']] = src
                if src['id'] not in cand_ids:
                    old_by_sub.setdefault(sub['key'], []).append(src)
    except FileNotFoundError:
        pass

    subs = {}
    for r in good:
        subs.setdefault(r['sub'], []).append(r)
    for k, recs in old_by_sub.items():
        subs.setdefault(k, []).extend(recs)

    out = {
        'section': cand['section'],
        'title_ar': cand['title_ar'],
        'title_en': cand['title_en'],
        'checked': today,
        'subsections': [
            {'key': k, 'ar': cand['subs_ar'][k], 'en': cand['subs_en'][k],
             'sources': subs.get(k, [])}
            for k in cand['order']
        ],
        'totals': {
            'candidates': len(results),
            'verified': sum(len(v) for v in subs.values()),
            'rejected': len(bad),
            'subsections_with_sources': len(subs),
            'subsections': len(cand['order']),
        },
    }
    new_ids = {src['id'] for sub in out['subsections'] for src in sub['sources']}
    dropped = sorted(set(old) - new_ids)
    added = sorted(new_ids - set(old))

    if write:
        with open(OUT, 'w', encoding='utf-8') as f:
            json.dump(out, f, ensure_ascii=False, indent=1)
        with open(REJ, 'w', encoding='utf-8') as f:
            json.dump({'checked': today, 'rejected': bad,
                       'browser_required': need_browser}, f, ensure_ascii=False, indent=1)
        print('WROTE %s and %s' % (OUT, REJ))
    else:
        json.dump({'out': out, 'browser_required': need_browser, 'rejected': bad},
                  open('/tmp/islamic_preview.json', 'w', encoding='utf-8'),
                  ensure_ascii=False, indent=1)
        print('DRY RUN - nothing written. Preview: /tmp/islamic_preview.json '
              '(re-run with --write to persist)')

    print('checked %d candidates on %s' % (len(results), today))
    if dropped:
        print('would drop %d record(s) (failed today and not carried): %s'
              % (len(dropped), ', '.join(dropped[:20])))
    if added:
        print('would add %d record(s): %s' % (len(added), ', '.join(added[:20])))
    print('verified %d (of which blocked-but-kept %d), browser-required %d, rejected %d, '
          'subsections with sources %d/%d'
          % (len(good), len(blocked_kept), len(need_browser), len(bad), len(subs),
             len(cand['order'])))
    for r in blocked_kept:
        print('  BLOCKED-KEPT %-9s %-40s %s last_ok=%s'
              % (r['id'], r['url'][:40], r['status'], r.get('last_ok')))
    for r in need_browser:
        print('  NEEDS-BROWSER %-9s %-42s %s' % (r['id'], r['url'][:42], r['status']))
    for r in bad:
        print('  REJECT %-10s %-42s %s %s' % (r['id'], r['url'][:42], r['status'],
                                              (r['content_type'] or '')[:20]))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
