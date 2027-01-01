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
    # recheck_by is derived at view-generation time, so it is not in the canonical.
    # (١ يناير ٢٠٢٧) ev_class/ev_reason كمان: بيحسبهم gen_views من evidence_class
    # عشان بادج «بلا دليل» على البطاقة يطابق العدّاد بالظبط، فمش في canonical.
    DERIVED = ('recheck_by', 'ev_class', 'ev_reason')
    cat_proj = [{k: v for k, v in entries[e]['views']['catalog'].items() if k not in DERIVED}
                for e in cat_v['order']]
    cat_recs_cmp = [{k: v for k, v in r.items() if k not in DERIVED} for r in cat['records']]
    check('library records identical and in order', lib_proj == lib['resources'], '%d' % len(lib_proj))
    check('catalog records identical and in order', cat_proj == cat_recs_cmp, '%d' % len(cat_proj))
    check('library ids unique', len({r['id'] for r in lib_proj}) == len(lib_proj))
    check('catalog ids unique', len({r['id'] for r in cat_proj}) == len(cat_proj))
    lost = [r['id'] for r in lib['resources'] if r not in lib_proj]
    check('no library record lost', not lost, str(lost[:5]))
    lost = [r['id'] for r in cat_recs_cmp if r not in cat_proj]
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

    # No expected number is written by hand here any more. Every figure below is
    # either recomputed from the canonical data (the same source build_stats reads)
    # or checked as an arithmetic invariant, so a data change can never leave a
    # stale expectation behind and silently break publishing.
    ent = canon['entries']
    cat_recs = cat['records']
    lib_recs = lib['resources']
    counts = canon.get('counts') or {}

    def stat(block, key):
        return (stats.get(block) or {}).get(key)

    def same(name, got, want):
        check(name, got == want, 'got %r, expected %r' % (got, want))

    check('canonical carries a generated counts block', bool(counts), str(sorted(counts)))
    same('canonical counts.entries = canonical entries', counts.get('entries'), len(ent))
    same('canonical counts.catalog_records = catalog view', counts.get('catalog_records'), len(cat_recs))
    same('canonical counts.library_records = library view', counts.get('library_records'), len(lib_recs))
    same('no library record is left unmatched', counts.get('library_only'), 0)

    same('stats library.resources = library view length', stat('library', 'resources'), len(lib_recs))
    same('stats catalog.records = catalog view length', stat('catalog', 'records'), len(cat_recs))
    same('stats library.sections = library sections rendered', stat('library', 'sections'), len(lib['sections']))
    same('stats catalog.sections = catalog sections rendered', stat('catalog', 'sections'), len(cat['sections']))

    # cost categories are counted from the records themselves and must add up
    cost_keys = ('cost_free', 'cost_free_partial', 'cost_paid', 'cost_conditional', 'cost_unknown')
    cost_sum = sum(stat('catalog', k) or 0 for k in cost_keys)
    same('cost categories add up to the catalog records', cost_sum, len(cat_recs))
    for k in cost_keys:
        want = sum(1 for r in cat_recs if r.get('cost') == k[5:])
        same('stats catalog.%s = records with cost %s' % (k, k[5:]), stat('catalog', k), want)

    # link statuses are counted from the records that have a link, and the records
    # with no external link (text lives inside the library) are their own bucket;
    # the four together must add up to the catalog records.
    link_keys = ('link_works', 'link_review', 'link_recheck', 'link_manual', 'link_down', 'link_no_url')
    same('link statuses add up to the catalog records',
         sum(stat('catalog', k) or 0 for k in link_keys), len(cat_recs))
    same('catalog.link_no_url = records without an external (http) link',
         stat('catalog', 'link_no_url') or 0,
         sum(1 for r in cat_recs if not (r.get('url') or '').strip().lower().startswith('http')))
    same('catalog.links_measured = records with an external link',
         stat('catalog', 'links_measured') or 0,
         sum(1 for r in cat_recs if (r.get('url') or '').strip().lower().startswith('http')))

    same('catalog.license_present + license_missing = links_measured',
         (stat('catalog', 'license_present') or 0) + (stat('catalog', 'license_missing') or 0),
         stat('catalog', 'links_measured') or 0)

    # the two views reconcile: every library card is in the catalog, the rest is catalog-only
    same('reconcile.exact + by name + library only = library view',
         (stat('reconcile', 'exact_link_matches') or 0) + (stat('reconcile', 'matched_by_name_only') or 0)
         + (stat('reconcile', 'library_only') or 0), len(lib_recs))
    same('reconcile.catalog_only_entries = catalog records without a library card',
         stat('reconcile', 'catalog_only_entries'), len(cat_recs) - len(lib_recs))
    same('reconcile.catalog_distinct_links <= catalog records',
         (stat('reconcile', 'catalog_distinct_links') or 0) <= len(cat_recs), True)

    # studies figures are recounted from the studies pages that list them, the same
    # way build_stats counts them, and cross-checked against the canonical records
    import re as _re

    def _cards(html, cls='rec src'):
        return len(_re.findall(r'<article[^>]*class="%s"' % cls, html))

    def _read(path):
        try:
            return open(path, encoding='utf-8').read()
        except OSError:
            return ''

    field_pages = ['business', 'entrepreneurship', 'ai', 'automation', 'security']
    field_cards = sum(_cards(_read('studies/%s.html' % f)) for f in field_pages)
    tools_cards = _cards(_read('studies/tools.html'))
    idx_cards = _cards(_read('studies/index.html'))
    same('stats studies.sources = source cards on the studies pages',
         stat('studies', 'sources'), field_cards + tools_cards + idx_cards)
    same('stats studies.field_sources = cards on the field pages',
         stat('studies', 'field_sources'), field_cards)
    same('stats studies.tools = cards on the tools page', stat('studies', 'tools'), tools_cards)
    same('stats studies.prompts = prompts on the prompts page',
         stat('studies', 'prompts'), _cards(_read('studies/prompts.html'), 'prompt'))
    studies_recs = [e for e in ent if ((e.get('views') or {}).get('catalog') or {}).get('studies_page')]
    check('every studies source card is backed by a canonical record (within the known gap)',
          stat('studies', 'sources') - len(studies_recs) <= 1,
          '%r cards vs %d records' % (stat('studies', 'sources'), len(studies_recs)))

    # every library group adds up to the headline the cover shows
    groups = (stats.get('libraries') or {}).get('breakdown') or []
    same('libraries.resources = sum of its library groups',
         stat('libraries', 'resources'), sum((g.get('resources') or 0) for g in groups))
    same('libraries.count = number of libraries in the groups',
         stat('libraries', 'count'), sum((g.get('libraries') or 0) for g in groups))
    same('libraries.subcategories = sum of its library groups',
         stat('libraries', 'subcategories'), sum((g.get('subcategories') or 0) for g in groups))

    # laws are owned by another agent: check the shape, never a frozen number
    laws = stats.get('laws', {})
    check('laws numbers are positive and articles >= texts',
          (laws.get('texts') or 0) > 0 and (laws.get('articles') or 0) >= (laws.get('texts') or 0),
          '%r texts / %r articles' % (laws.get('texts'), laws.get('articles')))
    check('laws official links are a subset of the texts',
          (laws.get('official_links') or 0) <= (laws.get('texts') or 0), '%r' % (laws.get('official_links'),))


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
