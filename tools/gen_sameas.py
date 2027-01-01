#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""`sameAs` في Organization = الروابط الرسمية من السجل، مش مكتوبة بالإيد.

قرار محمد (٢ يناير ٢٠٢٧): «الروابط القديمة غيّرها للروابط الجديدة». البلوك ده
كان مكتوب بالإيد في `index.html`، فتغيّر روابط فيسبوك/يوتيوب/إنستجرام ماوصلوش
ليه — نفس علة «التعديل في صفحة بدل المولّد». دلوقتي بيتولّد من
`data/channels.json` → `canonical_links` (مصدر واحد)، ومجموعة فيسبوك بتفضل
لأنها قناة رسمية زي الباقي.

    python3 tools/gen_sameas.py            # يكتب
    python3 tools/gen_sameas.py --check    # يخرج 1 لو مش مطابق
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHANNELS = os.path.join(ROOT, 'data', 'channels.json')
GROUP = 'https://www.facebook.com/groups/2669027500204753/'
LDJSON = re.compile(r'(<script type="application/ld\+json"[^>]*>)(.*?)(</script>)', re.S)


def links():
    d = json.load(open(CHANNELS, encoding='utf-8'))
    out = [l['url'] for l in d['canonical_links']['links']]
    out.append(GROUP)
    seen, uniq = set(), []
    for u in out:
        if u not in seen:
            seen.add(u)
            uniq.append(u)
    return uniq


def process(path, want):
    text = open(path, encoding='utf-8').read()
    changed = False

    def repl(m):
        nonlocal changed
        try:
            node = json.loads(m.group(2))
        except ValueError:
            return m.group(0)
        if not isinstance(node, dict) or node.get('@type') != 'Organization':
            return m.group(0)
        if node.get('sameAs') == want:
            return m.group(0)
        node['sameAs'] = want
        changed = True
        return m.group(1) + json.dumps(node, ensure_ascii=False, separators=(',', ':')) + m.group(3)

    out = LDJSON.sub(repl, text)
    if changed:
        open(path, 'w', encoding='utf-8').write(out)
    return changed


def main(argv):
    check = '--check' in argv
    want = links()
    bad = wrote = total = 0
    for p in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True):
        rel = os.path.relpath(p, ROOT).replace(os.sep, '/')
        if rel.split('/')[0] in {'.git', 'node_modules', '_public'}:
            continue
        try:
            t = open(p, encoding='utf-8').read()
        except (UnicodeDecodeError, OSError):
            continue
        if '"@type":"Organization"' not in t and '"@type": "Organization"' not in t:
            continue
        total += 1
        if check:
            # مقارنة بلا كتابة
            same = True
            for m in LDJSON.finditer(t):
                try:
                    node = json.loads(m.group(2))
                except ValueError:
                    continue
                if isinstance(node, dict) and node.get('@type') == 'Organization' and node.get('sameAs') != want:
                    same = False
            if not same:
                print('FAIL %s — sameAs مش مطابق' % rel)
                bad += 1
        elif process(p, want):
            wrote += 1
    if check:
        print('sameAs: %d صفحة · %d مش مطابقة' % (total, bad))
        return 1 if bad else 0
    print('sameAs: %d صفحة · %d اتكتب لها' % (total, wrote))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
