#!/usr/bin/env python3
"""Add a batch of new resources to the canonical database, safely and idempotently.

  python3 tools/add_batch.py data/taaft_batch_2026-12-22.json   # apply the batch
  python3 tools/add_batch.py --sync-expect                      # after build_stats.py

The batch file holds items shaped as {url, lib, cat}:
  lib  - the library-view record (short keys) or null for a catalog-only resource
  cat  - the catalog-view record (long keys, without id/secn/tags)

Applying a batch
  * skips any item whose link is already in the database (nothing is duplicated),
  * assigns the next free eid inside the item's catalog section,
  * appends the eid at the end of that section's block in both view orders,
  * writes data/canonical.json back in its own byte-identical formatting.

Full chain after a batch (run from the repo root, in this order):
  python3 tools/add_batch.py data/<batch>.json
  python3 tools/gen_views.py .
  python3 tools/build_stats.py .
  python3 tools/apply_stats.py .
  python3 tools/sync_numbers.py .
  python3 tools/sync_notes.py
  python3 tools/add_batch.py --sync-expect        # verify_roundtrip expected numbers
  python3 tools/gen_feed_xml.py .
  python3 tools/gen_feed.py .
  python3 tools/gen_posters.py .
  python3 tools/sync_queue_numbers.py .
  bash tools/check_canonical.sh                   # must print OK: no drift
"""
import collections
import datetime
import json
import os
import re
import sys

CANON = 'data/canonical.json'

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_dupes import norm_name as dup_name  # noqa: E402  (library-wide duplicate guard)
import pending_review  # noqa: E402  (human review gate for sensitive sections)
import check_provenance  # noqa: E402  (source_url + license gate)


def norm(u):
    u = (u or '').strip().lower()
    u = re.sub(r'^https?://', '', u)
    u = re.sub(r'^www\.', '', u)
    u = u.split('#')[0]
    u = re.sub(r'/+$', '', u)
    u = re.sub(r'^([^/?]+)\?.*$', r'\1', u)
    return u


def slug(u):
    return re.sub(r'[^a-z0-9]+', '-', norm(u)).strip('-')


def host(u):
    return norm(u).split('/')[0]


def sync_expect():
    """Keep the numbers verify_roundtrip.py expects equal to data/stats.json."""
    stats = json.load(open('data/stats.json', encoding='utf-8'))
    path = 'tools/verify_roundtrip.py'
    h = open(path, encoding='utf-8').read()
    changed = []
    for m in list(re.finditer(r"\('([a-z]+)', '([a-z_]+)'\): (\d+)", h)):
        block, key, old = m.group(1), m.group(2), int(m.group(3))
        new = stats.get(block, {}).get(key)
        if isinstance(new, int) and new != old:
            h = h.replace(m.group(0), "('%s', '%s'): %d" % (block, key, new), 1)
            changed.append((block + '.' + key, old, new))
    if changed:
        open(path, 'w', encoding='utf-8').write(h)
    for name, old, new in changed:
        print('  expect %s: %d -> %d' % (name, old, new))
    print('verify_roundtrip.py: %d expected number(s) synced' % len(changed))
    return 0


def apply_batch(batch_path):
    canon = json.load(open(CANON, encoding='utf-8'))
    batch = json.load(open(batch_path, encoding='utf-8'))

    # optional: whole new sections (a library view section the batch creates)
    for sec in batch.get('new_sections', []):
        view = sec.get('view', 'library')
        ids = [x.get('id') for x in canon['views'][view]['sections']]
        if sec['id'] in ids:
            print('  = section already there: %s' % sec['id'])
            continue
        canon['views'][view]['sections'].append({k: v for k, v in sec.items() if k != 'view'})
        print('  + new section %s/%s' % (view, sec['id']))

    entries = {e['eid']: e for e in canon['entries']}
    taken = set()
    taken_names = set()
    for e in canon['entries']:
        for rec in e['views'].values():
            if rec.get('url'):
                taken.add(norm(rec['url']))
            if rec.get('u'):
                taken.add(norm(rec['u']))
            nm = rec.get('name') or rec.get('n') or rec.get('en')
            if nm:
                taken_names.add(dup_name(nm))

    # optional: new subcategories declared by the batch (library view only)
    for sub in batch.get('new_subs', []):
        for sec in canon['views']['library']['sections']:
            if sec.get('id') == sub['section']:
                ids = [x.get('id') for x in sec.get('subs', [])]
                if sub['id'] not in ids:
                    sec.setdefault('subs', []).append({'id': sub['id'], 'title': sub['title']})
                    print('  + new sub %s/%s' % (sub['section'], sub['id']))

    secn = {s['key']: s['n'] for s in canon['views']['catalog']['sections']}
    lib_ids = {entries[e]['views']['library']['id'] for e in canon['views']['library']['order']}
    maxnum = collections.Counter()
    for eid in entries:
        m = re.match(r'^([A-Z]+)-(\d+)$', eid)
        if m:
            maxnum[m.group(1)] = max(maxnum[m.group(1)], int(m.group(2)))

    def insert_after_block(order, eid, sec, view):
        last = None
        for i, other in enumerate(order):
            rec = entries[other]['views'].get(view)
            if rec and (rec.get('sec') == sec if view == 'catalog' else rec.get('s') == sec):
                last = i
        if last is None:
            order.append(eid)
        else:
            order.insert(last + 1, eid)

    added, skipped, skipped_names, queued = [], [], [], []
    skipped_prov = []
    skipped_review = []
    for item in batch['items']:
        url = item['url']
        if norm(url) in taken:
            skipped.append(url)
            continue
        if item['cat'].get('sec') in pending_review.SENSITIVE and '--approve-review' not in sys.argv:
            rid = pending_review.queue_item(item)
            queued.append((rid, item['cat'].get('name') or item['cat'].get('en') or '', url))
            continue
        names = [item['cat'].get('name'), item['cat'].get('en')]
        if item.get('lib'):
            names += [item['lib'].get('n'), item['lib'].get('name'), item['lib'].get('e')]
        hit_name = next((dup_name(n) for n in names if n and dup_name(n) in taken_names), None)
        if hit_name:
            skipped_names.append((url, item['cat'].get('en') or item['cat'].get('name')))
            continue

        prov_errors = check_provenance.validate_item(item)
        if prov_errors:
            skipped_prov.append((url, prov_errors))
            continue

        # (٣١ ديسمبر) بوابة المراجعة **قبل** الكتابة، مش بعدها: main قاس إن
        # الإدخال كان بيكبّر الدين (٣٤→٥٦ بلا مراجعة، ٢٦ منهم بلا reviewed_by
        # خالص). السجل اللي مش متحقق إنه اتراجع ميدخلش الفهرس أصلًا.
        # (٣١ ديسمبر، قرار main) البوابة تسأل عن **مستوى** مش اسم شخص:
        # link_checked (الرابط اتفتح) · source_opened (المصدر اتأكد) ·
        # human_reviewed (شخص راجعه). الاسم اختياري، والمستوى إلزامي.
        _lvl = (item['cat'].get('review_level') or '').strip()
        _ok_lvl = {'link_checked', 'source_opened', 'human_reviewed'}
        if _lvl:
            if _lvl not in _ok_lvl:
                skipped_review.append((url, ['review_level مش معروف: %s' % _lvl]))
                continue
            if _lvl == 'human_reviewed':
                import daily_cap
                if daily_cap.fake_reviewer((item['cat'].get('reviewed_by') or '').strip()):
                    skipped_review.append((url, ['human_reviewed بلا اسم مراجع حقيقي']))
                    continue
        else:
            import daily_cap
            _miss = daily_cap.check_record(item['cat'])
            if _miss:
                skipped_review.append((url, _miss))
                continue
        sec = item['cat']['sec']
        maxnum[sec] += 1
        eid = '%s-%d' % (sec, maxnum[sec])

        cat = dict(item['cat'])
        if not cat.get('url'):
            cat['url'] = url
        cat['id'] = eid
        cat['secn'] = secn[sec]
        cat['tags'] = [cat['sub'], cat['type'], cat['cost_ar']]
        cat.setdefault('added', item.get('added') or datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=2))).strftime('%Y-%m-%d'))

        views = {'catalog': cat}
        lib = item.get('lib')
        if lib:
            lib = dict(lib)
            base = slug(url)
            lid, n = base, 2
            while lid in lib_ids:
                lid = '%s-%d' % (base, n)
                n += 1
            lib_ids.add(lid)
            lib['id'] = lid
            views['library'] = lib

        entry = {'eid': eid, 'origin': 'catalog',
                 'match': 'exact' if lib else None,
                 'views': views, 'links': [host(url)],
                 'order': {'catalog': None}}
        entries[eid] = entry
        canon['entries'].append(entry)
        taken.add(norm(url))
        for n in (cat.get('name'), cat.get('en'), (lib or {}).get('n'), (lib or {}).get('e')):
            if n:
                taken_names.add(dup_name(n))

        insert_after_block(canon['views']['catalog']['order'], eid, sec, 'catalog')
        if lib:
            insert_after_block(canon['views']['library']['order'], eid, lib['s'], 'library')
        added.append((eid, item['cat']['en']))

    # (٣١ ديسمبر ٢٠٢٦) السجل اللي في الفهرس بس (lib: null) مابيكونش عنده مفتاح
    # 'library' في order، فالسطر ده كان بيوقع بـKeyError قبل أي كتابة — يعني
    # إضافة سجل فهرسي كانت مستحيلة من الأداة. setdefault بيحل الحالتين.
    for view in ('catalog', 'library'):
        for i, eid in enumerate(canon['views'][view]['order']):
            e = entries.get(eid)
            if not e:
                continue
            e.setdefault('order', {})[view] = i

    open(CANON, 'w', encoding='utf-8').write(json.dumps(canon, ensure_ascii=False, indent=1))

    if skipped_review:
        print('\nمرفوض: %d سجل بلا إثبات مراجعة (ميدخلش الفهرس):' % len(skipped_review))
        for url, miss in skipped_review[:10]:
            print('  - %s → %s' % (url, ' · '.join(miss)))
        print('  (كل سجل جديد لازم review_level: link_checked · source_opened · human_reviewed — والاسم مطلوب لمستوى human_reviewed بس)')
    print('added %d, skipped %d (already present), blocked %d (duplicate name), '
          'blocked %d (no source/license), queued for review %d'
          % (len(added), len(skipped), len(skipped_names), len(skipped_prov), len(queued)))
    for u, errs in skipped_prov:
        print('  ! بلا مصدر/ترخيص (%s): %s' % ('; '.join(errs), u))
    for eid, en in added:
        print('  +', eid, en)
    for u in skipped:
        print('  = already there:', u)
    for u, nm in skipped_names:
        print('  x duplicate name (%s): %s' % (nm, u))
    for rid, nm, u in queued:
        print('  ? %s waiting for approval (%s): %s' % (rid, nm, u))
    return 0


def main(root, argv):
    os.chdir(root)
    if '--sync-expect' in argv:
        return sync_expect()
    paths = [a for a in argv if not a.startswith('-')]
    if not paths:
        raise SystemExit('usage: add_batch.py <batch.json> | add_batch.py --sync-expect')
    return apply_batch(paths[0])


if __name__ == '__main__':
    sys.exit(main('.', sys.argv[1:]))
