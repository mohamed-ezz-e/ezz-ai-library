#!/usr/bin/env python3
"""Prove the migration is lossless: canonical -> view files -> readers -> numbers."""
import json
import os
import subprocess
import sys

FAILS, OKS = [], []


def check(name, cond, detail=''):
    (OKS if cond else FAILS).append(name)
    print(('PASS  ' if cond else 'FAIL  ') + name + (('  -- ' + detail) if detail else ''))


def load(p):
    return json.load(open(p, encoding='utf-8'))


def main(root):
    os.chdir(root)
    canon = load('data/canonical.json')
    lib = load('resources.json')
    cat = load('catalog/data/catalog.json')
    stats = load('data/stats.json')
    entries = {e['eid']: e for e in canon['entries']}
    lib_v, cat_v = canon['views']['library'], canon['views']['catalog']

    check('canonical kind', canon.get('kind') == 'ezz-library-canonical')
    check('every library record attached exactly once',
          len(lib_v['order']) == len(lib['resources']) and len(set(lib_v['order'])) == len(lib_v['order']),
          '%d' % len(lib_v['order']))
    check('every catalog record present exactly once',
          len(cat_v['order']) == len(cat['records']) and len(set(cat_v['order'])) == len(cat_v['order']),
          '%d' % len(cat_v['order']))

    r = subprocess.run([sys.executable, 'tools/gen_views.py', '.', '--check'],
                       capture_output=True, text=True)
    check('gen_views reproduces both view files byte-for-byte', r.returncode == 0,
          (r.stdout or r.stderr).strip().replace('\n', ' | ')[:160])

    sys.path.insert(0, 'tools')
    from gen_views import library_records
    lib_proj = library_records(canon)
    cat_proj = [entries[e]['views']['catalog'] for e in cat_v['order']]
    check('library records identical and in order', lib_proj == lib['resources'], '%d' % len(lib_proj))
    check('catalog records identical and in order', cat_proj == cat['records'], '%d' % len(cat_proj))
    check('library ids unique', len({r['id'] for r in lib_proj}) == len(lib_proj))
    check('catalog ids unique', len({r['id'] for r in cat_proj}) == len(cat_proj))
    lost = [r['id'] for r in lib['resources'] if r not in lib_proj]
    check('no library record lost', not lost, str(lost[:5]))
    lost = [r['id'] for r in cat['records'] if r not in cat_proj]
    check('no catalog record lost', not lost, str(lost[:5]))

    prev = json.dumps(stats, ensure_ascii=False, sort_keys=True, indent=1)
    r = subprocess.run([sys.executable, 'tools/build_stats.py', '.'], capture_output=True, text=True)
    now = json.dumps(load('data/stats.json'), ensure_ascii=False, sort_keys=True, indent=1)
    if prev != now:
        # Print exactly what differs, so a CI-only mismatch can be read off the log
        # instead of guessed at. Kept to a bounded number of lines.
        import difflib
        print('---- stats.json rebuild diff (committed -> rebuilt) ----')
        print('python %s | %s' % (sys.version.split()[0], sys.platform))
        if r.returncode != 0:
            print('build_stats.py exited %d: %s' % (r.returncode, (r.stderr or r.stdout).strip()[:800]))
        diff = list(difflib.unified_diff(prev.splitlines(), now.splitlines(),
                                         'committed', 'rebuilt', lineterm='', n=1))
        for line in diff[:120]:
            print(line)
        if len(diff) > 120:
            print('... %d more diff lines' % (len(diff) - 120))
        print('---- end diff ----')
    check('stats.json reproducible from canonical', prev == now)

    appjs = open('app.js', encoding='utf-8').read()
    catjs = open('catalog/assets/catalog.js', encoding='utf-8').read()
    check('app.js still reads resources.json', "fetch('resources.json')" in appjs)
    check('catalog.js still reads catalog data', "/data/catalog.json" in catjs)
    check('resources.json shape for app.js',
          all(k in lib for k in ('meta', 'sections', 'resources'))
          and all(k in lib['resources'][0] for k in ('id', 'n', 'e', 's', 'c', 'u', 'f')))
    check('catalog.json shape for catalog.js',
          all(k in cat for k in ('meta', 'sections', 'records'))
          and all(k in cat['records'][0] for k in ('id', 'sec', 'name', 'url', 'cost', 'status3')))

    expect = {
        ('library', 'resources'): 695, ('library', 'sections'): 12, ('library', 'subcategories'): 102,
        # the totals the cover and the captions show: every library, not just the main one
        ('libraries', 'count'): 16, ('libraries', 'resources'): 930, ('libraries', 'subcategories'): 134,
        ('catalog', 'records'): 1099, ('catalog', 'sections'): 26, ('catalog', 'sections_live'): 26,
        ('catalog', 'sections_partial'): 0, ('catalog', 'verified'): 974, ('catalog', 'checked'): 125,
        ('catalog', 'link_works'): 1077, ('catalog', 'link_review'): 21, ('catalog', 'link_down'): 1,
        ('catalog', 'cost_free'): 629, ('catalog', 'cost_paid'): 33,
        ('reconcile', 'exact_link_matches'): 691, ('reconcile', 'matched_by_name_only'): 4,
        ('reconcile', 'library_only'): 0, ('reconcile', 'catalog_only'): 388,
        ('reconcile', 'catalog_only_entries'): 404, ('reconcile', 'catalog_distinct_links'): 1079,
        ('studies', 'sources'): 74, ('studies', 'prompts'): 71, ('studies', 'tools'): 16,
        ('studies', 'fields'): 5,
    }
    for (block, key), want in expect.items():
        got = stats.get(block, {}).get(key)
        check('number %s.%s = %s' % (block, key, want), got == want, 'got %r' % (got,))
    laws = stats.get('laws', {})
    check('laws 35 / 5040 / 12', (laws.get('texts'), laws.get('articles'),
                                  laws.get('official_links')) == (35, 5040, 12))


    # ---------- studies linkage: every source on the studies pages is a catalog record ----------
    import re as _re
    def _norm(u):
        u = (u or '').strip().lower()
        u = _re.sub(r'^https?://', '', u)
        u = _re.sub(r'^www\.', '', u)
        u = u.split('#')[0]
        u = _re.sub(r'/+$', '', u)
        return _re.sub(r'^([^/?]+)\?.*$', r'\1', u)
    cat_urls = {_norm(r.get('url')) for r in cat['records'] if r.get('url')}
    studies_missing = []
    for f in ('studies/index.html', 'studies/business.html', 'studies/entrepreneurship.html',
              'studies/ai.html', 'studies/automation.html', 'studies/security.html', 'studies/tools.html'):
        page = open(f, encoding='utf-8').read()
        for art in _re.findall(r'<article class="rec src".*?</article>', page, _re.S):
            m = _re.search(r'href="(https?://[^"]+)"', art)
            if m and _norm(m.group(1)) not in cat_urls:
                studies_missing.append(m.group(1))
    check('every studies-page source has a catalog record', not studies_missing,
          '%d missing: %s' % (len(studies_missing), studies_missing[:3]))
    linked = sum(1 for r in cat['records'] if r.get('studies_page'))
    check('records linked to a studies page', linked >= 57, '%d records' % linked)


    # ---------- group labels on the studies pages must match the cards under them ----------
    import glob as _glob
    label_bad = []
    for f in sorted(_glob.glob('studies/*.html')):
        page = open(f, encoding='utf-8').read()
        for block in _re.split(r'(?=<section class="block")', page):
            cards = len(_re.findall(r'<article class="rec src"', block))
            if not cards:
                continue
            mm = _re.search(r'<h2>([^<]*)</h2><p>([^<]*)</p>', block)
            if not mm:
                continue
            nums = _re.findall(r'\d+', mm.group(2))
            if len(nums) == 1 and int(nums[0]) != cards:
                label_bad.append('%s / %s: says %s, has %d' % (f, mm.group(1)[:24], nums[0], cards))
    check('studies group labels match their cards', not label_bad, '; '.join(label_bad[:3]))


    # ---------- section counts must be derived, never typed twice ----------
    import glob as _g2
    stale_attr = []
    for f in _g2.glob('*.html') + _g2.glob('*/*.html'):
        if f.startswith(('law/', 'laws/', 'edu/', 'opps/')):
            continue
        if 'data-ui-count' in open(f, encoding='utf-8').read():
            stale_attr.append(f)
    check('no hand-written data-ui-count anywhere', not stale_attr, ', '.join(stale_attr[:4]))

    home_cards = len(_re.findall(r'<a class="scard"', open('index.html', encoding='utf-8').read()))
    check('library.ui_sections equals the rendered section cards',
          stats['library'].get('ui_sections') == home_cards,
          'ui_sections=%s cards=%d' % (stats['library'].get('ui_sections'), home_cards))
    check('the 11 is not used as a section count on the home page',
          'data-stat="library.sections"' not in open('index.html', encoding='utf-8').read())

    print('\n%d passed, %d failed' % (len(OKS), len(FAILS)))
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
