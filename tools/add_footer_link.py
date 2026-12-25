#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Put the «كيف يعمل فريق المكتبة» link in the footer of every page.

The team page explains how the library works; it belongs in the footer next to
the other standing links, not only on /team. The link goes into the footer's
link group (`.fl`), or at the end of the footer when a page uses another footer
shape. Safe to run again: a page that already carries the link is left alone.

    python3 tools/add_footer_link.py            # every *.html in the repo
    python3 tools/add_footer_link.py --check    # exit 1 if any page is missing it
"""
import io
import os
import re
import sys

HREF = 'team-work.html'
LINK = '<a href="/team-work.html">كيف يعمل الفريق</a>'
SKIP_DIRS = ('.git', 'node_modules', 'pagefind', 'tools')


def pages(root='.'):
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            if f.endswith('.html'):
                yield os.path.join(base, f)


def patch(html):
    if HREF in html:
        return html
    # 1) مجموعة روابط الفوتر
    m = re.search(r'<div class="fl">(.*?)</div>', html, re.S)
    if m:
        return html[:m.end(1)] + LINK + html[m.end(1):]
    # 2) أي فوتر تاني: آخر رابط قبل إغلاق الفوتر
    i = html.rfind('</footer>')
    if i != -1:
        return html[:i] + LINK + html[i:]
    return html


def main(argv):
    check = '--check' in argv
    missing, done = [], 0
    for path in sorted(pages('.')):
        if os.path.basename(path) == 'team-work.html':
            continue
        html = io.open(path, encoding='utf-8').read()
        if '</footer>' not in html:
            continue
        new = patch(html)
        if new == html:
            continue
        missing.append(path)
        if check:
            continue
        io.open(path, 'w', encoding='utf-8').write(new)
        done += 1
    if check:
        print('%d page(s) without the team-work footer link' % len(missing))
        for m in missing[:8]:
            print('  ', m)
        return 1 if missing else 0
    print('team-work link added to %d page(s)' % done)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
