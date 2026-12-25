#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Write schema.org JSON-LD into the head of every list page.

Google needs to be told that a page is a list of sources, not an article. This
writes, at build time and from the cards that are already on the page:

  home                WebSite + SearchAction + Organization
  catalog/s/<sec>     CollectionPage + ItemList + BreadcrumbList
  <library>.html      CollectionPage + ItemList + BreadcrumbList

The counts come from the rendered cards themselves, so numberOfItems can never
disagree with what a visitor sees. Re-running is a no-op: the previous block is
removed first.

    python3 tools/gen_jsonld.py            # write
    python3 tools/gen_jsonld.py --check    # fail if a page is out of date
"""
import glob
import html
import io
import json
import os
import re
import sys

MARK = 'data-ezz-jsonld="1"'
BLOCK_RE = re.compile(r'\n?<script type="application/ld\+json" ' + re.escape(MARK) + r'>.*?</script>', re.S)
SITE = 'https://ezz-library.pages.dev'


def clean(s):
    s = re.sub(r'<[^>]+>', ' ', s or '')
    return re.sub(r'\s+', ' ', html.unescape(s)).strip()


def catalog_cards(page):
    out = []
    for art in re.findall(r'<article class="rec"[^>]*>.*?</article>', page, re.S):
        name = re.search(r'<h3>(.*?)</h3>', art, re.S)
        desc = re.search(r'class="rec-desc">(.*?)</p>', art, re.S)
        url = re.search(r'class="rec-foot"><a href="([^"]+)"', art)
        if name:
            out.append({'name': clean(name.group(1)),
                        'description': clean(desc.group(1)) if desc else '',
                        'url': html.unescape(url.group(1)) if url else ''})
    return out


def library_cards(page):
    out = []
    for art in re.findall(r'<article class="rcard"[^>]*>.*?</article>', page, re.S):
        name = re.search(r'<h3>(.*?)</h3>', art, re.S)
        desc = re.search(r'<p>(.*?)</p>', art, re.S)
        url = re.search(r'class="rcard-foot"><a[^>]*href="([^"]+)"', art)
        if name:
            out.append({'name': clean(name.group(1)),
                        'description': clean(desc.group(1)) if desc else '',
                        'url': html.unescape(url.group(1)) if url else ''})
    return out


def blocks_for(rel, title, cards):
    url = '%s/%s' % (SITE, rel)
    coll = {'@context': 'https://schema.org', '@type': 'CollectionPage',
            'name': title, 'url': url, 'inLanguage': 'ar',
            'isPartOf': {'@type': 'WebSite', 'name': 'مكتبة عز للذكاء الاصطناعي', 'url': SITE + '/'},
            'about': 'قائمة مصادر مجانية متحققة'}
    items = {'@context': 'https://schema.org', '@type': 'ItemList',
             'name': title, 'url': url,
             'numberOfItems': len(cards),
             'itemListOrder': 'https://schema.org/ItemListUnordered',
             'itemListElement': [
                 {'@type': 'ListItem', 'position': i + 1, 'name': c['name'],
                  'description': c['description'][:300], 'url': c['url']}
                 for i, c in enumerate(cards)]}
    crumbs = {'@context': 'https://schema.org', '@type': 'BreadcrumbList',
              'itemListElement': [
                  {'@type': 'ListItem', 'position': 1, 'name': 'الرئيسية', 'item': SITE + '/'},
                  {'@type': 'ListItem', 'position': 2, 'name': title, 'item': url}]}
    return [coll, items, crumbs]


def home_blocks():
    return [
        {'@context': 'https://schema.org', '@type': 'WebSite',
         'name': 'مكتبة عز للذكاء الاصطناعي', 'alternateName': 'Ezz Digital Library with AI',
         'url': SITE + '/', 'inLanguage': 'ar',
         'potentialAction': {'@type': 'SearchAction',
                             'target': {'@type': 'EntryPoint',
                                        'urlTemplate': SITE + '/search-all?q={query}'},
                             'query-input': 'required name=query'}},
        {'@context': 'https://schema.org', '@type': 'Organization',
         'name': 'مكتبة عز للذكاء الاصطناعي', 'url': SITE + '/',
         'logo': SITE + '/logo.svg',
         'description': 'مكتبة رقمية عربية لمصادر ومراجع وأدوات مجانية متحققة'},
    ]


def emit(rel, title, cards, home=False):
    path = rel
    if not os.path.exists(path):
        return None
    page = io.open(path, encoding='utf-8').read()
    data = home_blocks() if home else blocks_for(rel, title, cards)
    if not home and not cards:
        return None
    body = ''.join('\n<script type="application/ld+json" %s>%s</script>'
                   % (MARK, json.dumps(b, ensure_ascii=False, separators=(',', ':'))) for b in data)
    stripped = BLOCK_RE.sub('', page)
    if '</head>' not in stripped:
        return None
    new = stripped.replace('</head>', body + '</head>', 1)
    return path, new, page


def section_title(page):
    m = re.search(r'<h1[^>]*>(.*?)</h1>', page, re.S) or re.search(r'<title>(.*?)</title>', page, re.S)
    return clean(m.group(1)) if m else 'قائمة مصادر'


def ld_block(page):
    """The JSON-LD block only.

    The check compares this, not the whole page: another step in the chain (the
    PWA wiring, the «تابعنا» block, the font preload) may legitimately add a tag
    after this generator ran, and a whole-page comparison called that "stale
    JSON-LD" when the JSON-LD itself was correct.
    """
    i = page.find('data-ezz-jsonld')
    if i == -1:
        return ''
    start = page.rfind('<script', 0, i)
    end = page.find('</script>', i)
    if start == -1 or end == -1:
        return ''
    return page[start:end]


def main(argv):
    check = '--check' in argv
    stale, written = [], 0
    targets = []
    for f in sorted(glob.glob('catalog/s/*.html')):
        targets.append((f, False))
    for f in sorted(glob.glob('*.html')):
        if f in ('index.html',):
            continue
        page = io.open(f, encoding='utf-8').read()
        if 'class="rcard"' in page:
            targets.append((f, False))
    targets.append(('index.html', True))
    for rel, home in targets:
        page = io.open(rel, encoding='utf-8').read()
        if home:
            res = emit(rel, '', [], home=True)
        else:
            cards = catalog_cards(page) if 'class="rec"' in page else library_cards(page)
            res = emit(rel, section_title(page), cards)
        if not res:
            continue
        path, new, old = res
        if ld_block(new) != ld_block(old):
            if check:
                stale.append(path)
            else:
                io.open(path, 'w', encoding='utf-8').write(new)
                written += 1
    if check:
        if stale:
            print('FAIL %d page(s) carry stale or missing JSON-LD: %s' % (len(stale), ', '.join(stale[:5])))
            return 1
        print('PASS every list page carries JSON-LD built from its own cards')
        return 0
    print('jsonld: %d page(s) updated' % written)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
