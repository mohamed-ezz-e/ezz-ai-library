#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يطبع first_seen لأول مرة فقط — تاريخ حقيقي لدخول السجل، مايتغيّرش أبدًا.

  python3 tools/stamp_first_seen.py .
  python3 tools/stamp_first_seen.py . --check
"""
import io
import json
import os
import sys
from datetime import date

STATE = os.path.join('data', 'first_seen.json')


def load(root):
    p = os.path.join(root, STATE)
    if not os.path.exists(p):
        return {}
    try:
        return json.load(io.open(p, encoding='utf-8'))
    except ValueError:
        return {}


def eids(root):
    c = json.load(io.open(os.path.join(root, 'data', 'canonical.json'), encoding='utf-8'))
    return [e.get('eid') for e in c['entries'] if e.get('eid')]


def main(argv):
    args = [a for a in argv[1:] if not a.startswith('--')]
    root = args[0] if args else '.'
    check = '--check' in argv
    seen = load(root)
    ids = eids(root)
    missing = [i for i in ids if i not in seen]
    if check:
        if missing:
            print('FAIL: %d سجل من غير first_seen (مثال: %s)' % (len(missing), ', '.join(missing[:3])))
            return 1
        print('OK: first_seen مطبوع على %d سجل' % len(ids))
        return 0
    if missing:
        today = date.today().isoformat()
        for i in missing:
            seen[i] = today
        io.open(os.path.join(root, STATE), 'w', encoding='utf-8').write(
            json.dumps(dict(sorted(seen.items())), ensure_ascii=False, indent=0) + '\n')
    print('stamp_first_seen: %d جديد · %d إجمالي' % (len(missing), len(seen)))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
