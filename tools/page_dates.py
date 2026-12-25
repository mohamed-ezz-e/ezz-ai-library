#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Track the real last-modified date of every page, in the repo.

A sitemap's <lastmod> should be the date the page actually changed. File mtimes
lie (a fresh clone stamps everything today) and a bare git date fails on a
shallow CI clone, so the date is kept here: each page's sha256 is compared with
the stored one, and only a page whose bytes changed gets today's date.

    python3 tools/page_dates.py            # update dates for changed pages
    python3 tools/page_dates.py --seed     # first run: date each page from its
                                           # last commit instead of stamping all
                                           # of them today
    python3 tools/page_dates.py --check    # exit 1 if the file is out of date

data/page_dates.json is committed, so every machine produces the same sitemap.
"""
import datetime
import hashlib
import io
import json
import os
import subprocess
import sys

OUT = 'data/page_dates.json'
SKIP_DIRS = ('.git', 'node_modules', 'pagefind', 'tools')


def pages(root='.'):
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            if f.endswith('.html'):
                yield os.path.join(base, f).replace(os.sep, '/').lstrip('./')


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()


def git_date(path):
    try:
        r = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', path],
                           capture_output=True, text=True, timeout=10)
        return (r.stdout or '').strip() or None
    except Exception:
        return None


def today():
    return datetime.date.today().isoformat()


def load():
    try:
        return json.load(io.open(OUT, encoding='utf-8'))
    except Exception:
        return {'_note': 'تاريخ آخر تعديل فعلي لكل صفحة: بيتحدث لما البايتس تتغير، مش لما النهاردة تيجي.',
                'pages': {}}


def run(seed=False, check=False):
    data = load()
    stored = data.setdefault('pages', {})
    changed, added = [], []
    for p in sorted(pages('.')):
        digest = sha(p)
        rec = stored.get(p)
        if rec and rec.get('sha256') == digest:
            continue
        if rec is None:
            added.append(p)
        else:
            changed.append(p)
        date = (git_date(p) if seed else None) or today()
        stored[p] = {'sha256': digest, 'date': date}
    if check:
        if added or changed:
            print('FAIL page dates out of date: %d new, %d changed' % (len(added), len(changed)))
            return 1
        print('PASS page dates match the pages')
        return 0
    io.open(OUT, 'w', encoding='utf-8').write(json.dumps(data, ensure_ascii=False, indent=1) + '\n')
    print('page dates: %d added, %d updated, %d tracked' % (len(added), len(changed), len(stored)))
    return 0


def main(argv):
    return run(seed='--seed' in argv, check='--check' in argv)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
