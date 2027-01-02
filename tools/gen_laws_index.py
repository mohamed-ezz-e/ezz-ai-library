#!/usr/bin/env python3
"""Build the laws full-text search: stable anchors, a copy button, and an index.

The 35 law pages hold 5,040 articles as `<div class="art"><div class="art-h">…`
blocks. This script

  1. gives every article a stable id (`#m17`) and adds the copy/link buttons,
  2. writes laws/search-index.json — the text of every article, normalised for
     Arabic search — so the search page filters a prebuilt index instead of
     scanning the pages in the browser,
  3. writes laws/search.html, which loads that index on demand.

Run from the repo root:  python3 tools/gen_laws_index.py
Idempotent: a second run changes nothing.
"""
import glob
import json
import os
import re
import sys

LAWS = 'laws'
INDEX = LAWS + '/search-index.json'
PAGE = LAWS + '/search.html'
# (٣١ ديسمبر ٢٠٢٦) كان فيه هنا وسم لـ`laws/assets/law-actions.js` — والملف ده
# **مش موجود في الريبو ولا في تاريخه** (كل الكوميتات اللي فيها الاسم بتشيله
# ومابتحطّوش). يعني ٧١ صفحة قوانين كانت بتحمّل ٤٠٤ على كل زيارة. الوسم اتشال؛
# لو فيه سلوك مطلوب للسكربت ده، يتكتب الأول وبعدين يتربط.
SCRIPT_TAG = ''
CAP = 4000          # characters of each article kept in the index


def norm(s):
    """Arabic-normalised text: no tashkeel, unified alef/ya/ta-marbuta."""
    s = re.sub('[\u064B-\u0652\u0670\u0640]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا')
    s = s.replace('ى', 'ي').replace('ة', 'ه')
    return re.sub(r'\s+', ' ', s).strip()


def text_of(html):
    s = re.sub(r'<[^>]+>', ' ', html)
    s = s.replace('&nbsp;', ' ').replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>')
    return re.sub(r'\s+', ' ', s).strip()


def law_pages():
    return sorted(glob.glob(LAWS + '/*/index.html'))


def title_of(html, slug):
    m = re.search(r'<h1[^>]*>(.*?)</h1>', html, re.S)
    if m:
        t = text_of(m.group(1))
        if t:
            return t.split(' — ')[0].strip()
    m = re.search(r'<title>(.*?)</title>', html, re.S)
    if m:
        return text_of(m.group(1)).split('|')[0].split('—')[0].strip()
    return slug


def add_ids(html):
    """Give each `<div class="art">` an id, in document order."""
    out = []
    i = 0
    n = 0
    for m in re.finditer(r'<div class="art">', html):
        n += 1
        out.append(html[i:m.start()])
        out.append('<div class="art" id="m%d">' % n)
        i = m.end()
    out.append(html[i:])
    return ''.join(out)


def blocks(html):
    """(header, body) for every article, in document order.

    Each article starts at `<div class="art"` and runs to the next one, so the
    block is the text between two markers with its tags stripped.
    """
    items = []
    parts = html.split('<div class="art"')[1:]
    for part in parts:
        head = re.search(r'<div class="art-h">(.*?)</div>', part, re.S)
        if not head:
            continue
        items.append((text_of(head.group(1)), text_of(part[head.end():])))
    return items


def build(write=True):
    laws = []
    items = []
    changed = 0
    for path in law_pages():
        slug = path.split('/')[1]
        html = open(path, encoding='utf-8').read()
        new = add_ids(html)
        if SCRIPT_TAG and SCRIPT_TAG not in new:
            new = new.replace('</body>', SCRIPT_TAG + '\n</body>')
        if new != html:
            changed += 1
            if write:
                open(path, 'w', encoding='utf-8').write(new)
        idx = len(laws)
        laws.append({'s': slug, 't': title_of(new, slug)})
        for n, (head, body) in enumerate(blocks(new), 1):
            items.append({'l': idx, 'i': n, 'h': head, 't': body[:CAP]})
    data = {'laws': laws, 'items': items}
    if write:
        with open(INDEX, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, separators=(',', ':'))
        open(PAGE, 'w', encoding='utf-8').write(
            open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'laws_search.html'),
                 encoding='utf-8').read()
            .replace('__COUNT__', '{:,}'.format(len(items)).replace(',', '٬'))
            .replace('__LAWS__', str(len(laws))))
    return data, changed


def main():
    data, changed = build(write='--check' not in sys.argv)
    print('laws: %d, articles: %d, pages rewritten: %d'
          % (len(data['laws']), len(data['items']), changed))
    if os.path.exists(INDEX):
        print('index: %s (%.1f KB)' % (INDEX, os.path.getsize(INDEX) / 1024))
    return 0


if __name__ == '__main__':
    sys.exit(main())
