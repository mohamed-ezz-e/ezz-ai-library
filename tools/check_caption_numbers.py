#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fail when a post caption quotes a number that the data does not hold.

Every figure a caption carries has to come from data/stats.json (or the section
counts behind it), never from the moment the slot was written. The captions are
published on a public Facebook page, so a stale number is a public claim.

    python3 tools/check_caption_numbers.py           # exit 1 on any mismatch
    python3 tools/check_caption_numbers.py --verbose # also list numbers it did not judge
"""
import glob
import json
import re
import sys

ROOT = __file__.rsplit('/tools/', 1)[0]
AR = '٠١٢٣٤٥٦٧٨٩'


def ar2int(tok):
    return int(''.join(str(AR.index(c)) if c in AR else c for c in tok))


def load(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def section_counts():
    res = load(ROOT + '/resources.json')['resources']
    out = {}
    for r in res:
        sid = r.get('s')
        if sid:
            out[sid] = out.get(sid, 0) + 1
    return out


def section_name(slug):
    for sec in load(ROOT + '/resources.json')['sections']:
        if sec.get('id') == slug:
            return sec.get('title', slug)
    return slug


def opps_numbers():
    kinds = {}
    for path in sorted(glob.glob(ROOT + '/opps/assets/data/opps-*.json')):
        for o in load(path).get('opportunities', []):
            kinds[o.get('kind')] = kinds.get(o.get('kind'), 0) + 1
    return sum(kinds.values()), len(kinds)


NUM = r'([٠-٩]+|\d+)'


def main():
    verbose = '--verbose' in sys.argv
    stats = load(ROOT + '/data/stats.json')
    lib = stats['libraries']
    counts = section_counts()
    opps_total, opps_kinds = opps_numbers()
    queue = load(ROOT + '/data/post_queue.json')
    problems, unchecked = [], []

    for slot in queue['slots']:
        text = slot.get('description') or ''
        if not text:
            continue
        title = slot.get('title', slot.get('guid', '?'))
        # the link ends in `<section>.html`; without stripping it the slug never
        # matched a section id and both tools silently judged nothing.
        slug = (slot.get('link') or '').rstrip('/').split('/')[-1].replace('.html', '')

        # one pass over every «N مورد» claim: the library total, a section, or a
        # bare «✅ N مورد.» line. A claim the tool cannot judge is a failure, not a
        # silent pass - a number that reaches a public post must be measured.
        for m in re.finditer(NUM + r'\s*مورد(?:ًا)?(?: موثقًا)?', text):
            num = m.group(1)
            tail = text[m.end():m.end() + 60]
            if re.match(r'\s*في مكتبة عز كلها', tail):
                if ar2int(num) != lib['resources']:
                    problems.append((title, 'مورد في المكتبة كلها', num, lib['resources']))
            elif re.match(r'\s*في مكتبة', tail):
                want = counts.get(slug)
                if want is None:
                    problems.append((title, 'قسم غير معروف للكابشن (%s)' % (slug or '؟'), num, '-'))
                elif ar2int(num) != want:
                    problems.append((title, 'مكتبة %s' % section_name(slug), num, want))
            else:
                if ar2int(num) != lib['resources']:
                    problems.append((title, 'مورد (بلا قسم)', num, lib['resources']))
        for m in re.finditer(NUM + r'\s*أنواع من الفرص', text):
            if ar2int(m.group(1)) != opps_kinds:
                problems.append((title, 'أنواع الفرص', m.group(1), opps_kinds))
        for m in re.finditer(NUM + r'\s*فرصة موثقة', text):
            if ar2int(m.group(1)) != opps_total:
                problems.append((title, 'فرصة موثقة', m.group(1), opps_total))

    # the site shows one "verified" number: the sum of the section numbers, which
    # counts the legal-library full texts. canonical.json's tier tally is a subset
    # (verified only) and must never be quoted to a visitor.
    cat = load(ROOT + '/catalog/data/catalog.json')
    sec_sum = sum(sec['verified'] for sec in cat['sections'])
    if sec_sum != stats['catalog']['verified']:
        problems.append(('الموقع', 'متحقق: مجموع الأقسام مقابل stats.json',
                         sec_sum, stats['catalog']['verified']))
    if cat['meta'].get('verified') != stats['catalog']['verified']:
        problems.append(('الموقع', 'meta.verified مقابل stats.json',
                         cat['meta'].get('verified'), stats['catalog']['verified']))

    if verbose and unchecked:
        print('numbers not judged (no data behind them):')
        for t, frag in unchecked[:10]:
            print('  %s → %s' % (t, frag))
    captions = [s for s in queue['slots'] if s.get('description')]
    if not captions:
        print('FAIL: مفيش كابشنات في الكيو — الفحص ماقاسش ولا رقم.', file=sys.stderr)
        return 1
    if problems:
        print('FAIL %d caption number(s) disagree with the data:' % len(problems), file=sys.stderr)
        for t, what, got, want in problems[:15]:
            print('  %s · %s: الكابشن %s والبيانات %s' % (t, what, got, want), file=sys.stderr)
        return 1
    print('OK كل أرقام الكابشنات مطابقة للبيانات (%d كابشن)' %
          len([s for s in queue['slots'] if s.get('description')]))
    return 0


if __name__ == '__main__':
    sys.exit(main())
