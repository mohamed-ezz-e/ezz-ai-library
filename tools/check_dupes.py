#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Library-wide duplicate guard.

One resource lives in one place: an entry may show in both the library view and
the catalog view (that is the same entry), but two *different* entries must never
point at the same resource, whether they sit in the same section or in another
one. This guard compares every entry by

  * its official URL, normalised (scheme, www., trailing slash, tracking params,
    fragment, mobile subdomain), and
  * its name, normalised (Arabic alef/ya/ta-marbuta forms, tashkeel, tatweel,
    punctuation, spacing, a leading "ال").

Usage
  python3 tools/check_dupes.py .                 # report only
  python3 tools/check_dupes.py . --strict        # exit 1 when a duplicate exists
  python3 tools/check_dupes.py . --batch FILE    # pre-flight a batch before adding
  python3 tools/check_dupes.py . --fix           # remove exact URL duplicates (keeps the first eid)

--fix only removes an entry whose normalised URL is already used by an entry
that comes earlier in the order; it never touches an entry that is the last
copy of a URL. Name-only matches are always reported, never removed.
"""
import json
import os
import re
import sys
import unicodedata

CANON = 'data/canonical.json'

TRACK = re.compile(
    r'^(utm_[a-z_]+|fbclid|gclid|dclid|msclkid|yclid|igshid|mc_cid|mc_eid|_hsenc|_hsmi|'
    r'ref|ref_src|referrer|source|src|si|spm|cmpid|s_cid|trk|trk_contact|oly_enc_id|'
    r'campaign|aff|affiliate|aff_id|partner|coupon|promo|share|share_id)$', re.I)


def norm_url(u):
    """Official-URL key: same resource => same key."""
    u = unicodedata.normalize('NFKC', (u or '')).strip()
    if not u:
        return ''
    u = re.sub(r'^[a-z]+://', '', u, flags=re.I)     # scheme
    base, _, frag = u.partition('#')
    u = base
    head, _, tail = u.partition('?')
    path, _, _ = tail.partition('#')
    q = []
    for part in re.split(r'[&;]', path):
        if not part or '=' not in part:
            continue
        k = part.split('=', 1)[0]
        if TRACK.match(k):
            continue
        q.append(part)
    host_path = head.lower()
    host_path = re.sub(r'^(www|m|mobile|amp)\.', '', host_path)
    host, _, p = host_path.partition('/')
    p = re.sub(r'/+$', '', p)
    p = re.sub(r'/index\.(html?|php|aspx?)$', '', p)
    key = host + ('/' + p if p else '')
    if q:
        key += '?' + '&'.join(sorted(q))
    if re.match(r'^s-?\d+$', frag.strip()):
        key += '#' + frag.strip()
    return key


TRACKING = re.compile(r'^(utm_|fbclid|gclid|ref|source|src|si|igshid|campaign|mc_)', re.I)


def loose_url(u):
    """Same page linked with tracking params only: drops the noise, keeps identity.

    A query is not always noise: play.google.com/store/apps/details?id=<package>
    is a different app for every id, so dropping the whole query flagged five
    different apps as one duplicate.
    """
    k = norm_url(u)
    base, _, q = k.partition('?')
    if not q:
        return base
    kept = [p for p in q.split('&') if p and not TRACKING.match(p.split('=', 1)[0])]
    return base + ('?' + '&'.join(sorted(kept)) if kept else '')


def norm_name(s):
    s = unicodedata.normalize('NFKC', (s or '')).strip().lower()
    s = re.sub(r'[\u064B-\u0652\u0670\u0640]', '', s)          # tashkeel, tatweel
    s = re.sub(r'[أإآٱ]', 'ا', s)
    s = s.replace('ى', 'ي').replace('ة', 'ه').replace('ؤ', 'و').replace('ئ', 'ي')
    s = re.sub(r'[^\w\u0600-\u06FF]+', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    words = [w[2:] if w.startswith('ال') and len(w) > 3 else w for w in s.split(' ')]
    return ' '.join(words)


def entries_of(canon):
    out = []
    for e in canon['entries']:
        url = name = en = ''
        where = []
        for view, rec in (e.get('views') or {}).items():
            url = url or rec.get('url') or rec.get('u') or ''
            name = name or rec.get('name') or ''
            en = en or rec.get('en') or ''
            where.append('%s:%s/%s' % (view, rec.get('sec') or rec.get('s') or '-',
                                       rec.get('sub') or '-'))
        out.append({'eid': e['eid'], 'url': url, 'name': name, 'en': en,
                    'where': ', '.join(where), 'entry': e})
    return out


def find_dupes(items):
    by_url, by_loose, by_name = {}, {}, {}
    for it in items:
        for table, key in ((by_url, norm_url(it['url'])),
                           (by_loose, loose_url(it['url'])),
                           (by_name, norm_name(it['name'] or it['en']))):
            if key:
                table.setdefault(key, []).append(it)
    groups = []
    seen = set()
    for label, table in (('url', by_url), ('url-no-query', by_loose), ('name', by_name)):
        for key, hits in table.items():
            if len(hits) < 2:
                continue
            sig = tuple(sorted(h['eid'] for h in hits))
            if sig in seen:
                continue
            seen.add(sig)
            groups.append({'kind': label, 'key': key, 'items': hits})
    return groups


def report(groups, items):
    if not groups:
        print('OK: no duplicates across the library and the catalog (%d entries)' % len(items))
        return 0
    print('DUPLICATES: %d group(s)' % len(groups))
    for g in groups:
        print('  [%s] %s' % (g['kind'], g['key']))
        for h in g['items']:
            print('     %-9s %-28s %s  | %s' % (h['eid'], (h['name'] or h['en'])[:28],
                                                h['url'][:60], h['where']))
    return len(groups)


def fix(items, canon):
    """Drop later entries that repeat an official URL already used by an earlier one."""
    keep = {}
    drop = []
    for it in items:
        k = norm_url(it['url'])
        if not k:
            continue
        if k in keep:
            drop.append((it, keep[k]))
        else:
            keep[k] = it
    if not drop:
        print('fix: nothing to remove')
        return 0
    gone = {d['eid'] for d, _ in drop}
    for it, first in drop:
        print('  - removed %s (%s) — same URL as %s' % (it['eid'], it['name'] or it['en'], first['eid']))
    canon['entries'] = [e for e in canon['entries'] if e['eid'] not in gone]
    for view in canon['views'].values():
        if isinstance(view.get('order'), list):
            view['order'] = [x for x in view['order'] if x not in gone]
    with open(CANON, 'w', encoding='utf-8') as f:
        json.dump(canon, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print('fix: removed %d duplicate entr(ies); rerun the chain' % len(gone))
    return 0


def check_batch(path, items):
    batch = json.load(open(path, encoding='utf-8'))
    raw = batch.get('items') or batch.get('records') or []
    by_url = {norm_url(i['url']): i for i in items if i['url']}
    by_loose = {loose_url(i['url']): i for i in items if i['url']}
    by_name = {norm_name(i['name'] or i['en']): i for i in items if (i['name'] or i['en'])}
    blocked = []
    for rec in raw:
        url = rec.get('url') or rec.get('u') or rec.get('link') or ''
        name = rec.get('name') or rec.get('n') or rec.get('title') or ''
        hit = by_url.get(norm_url(url)) or by_loose.get(loose_url(url)) or by_name.get(norm_name(name))
        if hit:
            blocked.append((name, url, hit))
    print('batch %s: %d item(s), %d would be blocked as duplicates' % (os.path.basename(path), len(raw), len(blocked)))
    for name, url, hit in blocked:
        print('  x %-30s %-50s already as %s (%s)' % (name[:30], url[:50], hit['eid'], hit['where']))
    return 1 if blocked else 0


def main(root, argv):
    global CANON
    os.chdir(root)
    CANON = 'data/canonical.json'
    canon = json.load(open(CANON, encoding='utf-8'))
    items = entries_of(canon)
    if '--batch' in argv:
        return check_batch(argv[argv.index('--batch') + 1], items)
    if '--fix' in argv:
        return fix(items, canon)
    groups = find_dupes(items)
    report(groups, items)
    if '--strict' in argv and groups:
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.', sys.argv[2:]))
