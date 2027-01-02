#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Guard the «المجاني المحدود» rule: a partial-free card must state the real
free tier, not the marketing line.

Every record may carry `free_facts`:
    {"free": "٣ مشاريع/شهر", "quality": "٧٢٠p · ٣٠ ثانية",
     "wm": false, "comm": true, "src": "https://…", "checked": "2026-12-23"}

This tool checks the shape (no number without a source, no missing source or
date) and reports how many paid / partial-free cards still need the facts.

  python3 tools/check_free_facts.py .          # report + validate
  python3 tools/check_free_facts.py . --check  # exit 1 on a malformed record
"""
import json
import os
import re
import sys

CANON = 'data/canonical.json'
ALLOWED = {'free', 'quality', 'wm', 'comm', 'src', 'checked'}
NUM = re.compile(r'[0-9٠-٩]')


def main(root, argv):
    os.chdir(root)
    canon = json.load(open(CANON, encoding='utf-8'))
    bad, with_facts = [], []
    paid, partial = [], []
    for e in canon['entries']:
        rec = e['views'].get('catalog') or {}
        cost = rec.get('cost')
        ff = rec.get('free_facts')
        if cost == 'paid':
            paid.append(e['eid'])
        elif cost == 'free_partial':
            partial.append(e['eid'])
        if ff is None:
            continue
        with_facts.append(e['eid'])
        extra = set(ff) - ALLOWED
        if extra:
            bad.append('%s: unknown key(s) %s' % (e['eid'], sorted(extra)))
        if not ff.get('free'):
            bad.append('%s: no «free» line' % e['eid'])
        if not ff.get('src'):
            bad.append('%s: numbers without a source url' % e['eid'])
        if not ff.get('checked'):
            bad.append('%s: no checked date' % e['eid'])
        for k in ('wm', 'comm'):
            if k in ff and ff[k] not in (True, False):
                bad.append('%s: %s must be true or false' % (e['eid'], k))
        for k in ('free', 'quality'):
            if ff.get(k) and NUM.search(str(ff[k])) and not ff.get('src'):
                bad.append('%s: %s has a number with no source' % (e['eid'], k))
    # The 369 cards that still need free_facts are known debt, not a regression:
    # this step reports the number and fails only when it grows past the stored
    # baseline. A gate that is red every day stops being read.
    missing = len(paid) + len(partial) - len(with_facts)
    base_path = os.path.join('.', 'data', 'free_facts_baseline.json')
    try:
        baseline = json.load(open(base_path, encoding='utf-8'))
    except OSError:
        baseline = {}
    base_missing = baseline.get('missing')
    if base_missing is None:
        bad.append('data/free_facts_baseline.json مش موجود — مفيش مرجع نقارن بيه')
    elif missing > base_missing:
        bad.append('السجلات الناقصة زادت: %d دلوقتي مقابل %d في الأساس (regression)'
                   % (missing, base_missing))
    elif missing < base_missing:
        print('تحسّن: السجلات الناقصة %d بدل %d — نزّل الأساس في data/free_facts_baseline.json'
              % (missing, base_missing))
    if not canon.get('entries'):
        bad.append('canonical.json فاضي — الفحص ماقاسش حاجة')
    print('ناقص free_facts: %d سجل (الأساس %s)' % (missing, base_missing))
    print('free_facts: %d record(s) carry the real free tier (paid %d · partial %d)'
          % (len(with_facts), len(paid), len(partial)))
    if bad:
        print('PROBLEMS: %d' % len(bad))
        for b in bad[:20]:
            print('  -', b)
        return 1  # a gate fails on problems, with or without --check
    print('OK: every free_facts block has a source, a date and no unsourced number')
    return 0


if __name__ == '__main__':
    root = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else '.'
    sys.exit(main(root, sys.argv[2:] if root != '.' else sys.argv[1:]))
