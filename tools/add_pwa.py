#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Add the PWA wiring to every published page.

Each page gets three things, once:
  <link rel="manifest" href="/manifest.webmanifest">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png">
  <script src="/pwa.js" defer></script>
and a theme-color meta if it has none.

Absolute paths, because the pages live at different depths. Safe to run again:
a page that already carries a piece is left alone.

    python3 tools/add_pwa.py            # every *.html in the repo
    python3 tools/add_pwa.py --check    # exit 1 if any page is missing the wiring
"""
import os
import re
import sys

MANIFEST = '<link rel="manifest" href="/manifest.webmanifest">'
APPLE = '<link rel="apple-touch-icon" href="/apple-touch-icon.png">'
SCRIPT = '<script src="/pwa.js" defer></script>'
THEME = '<meta name="theme-color" content="#0A1A33">'

SKIP_DIRS = ('.git', 'node_modules', 'pagefind', 'tools', 'opps/tools')


def pages(root='.'):
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        if base.replace('\\', '/').lstrip('./').startswith('tools'):
            continue
        for f in files:
            if f.endswith('.html'):
                yield os.path.join(base, f)


def has(html, needle):
    return needle in html


def patch(html):
    head_bits = []
    if not has(html, 'rel="manifest"'):
        head_bits.append(MANIFEST)
    if not has(html, 'rel="apple-touch-icon"'):
        head_bits.append(APPLE)
    if not has(html, 'name="theme-color"'):
        head_bits.append(THEME)

    out = html
    if head_bits:
        i = out.lower().find('</head>')
        if i == -1:
            return html
        out = out[:i] + '\n'.join(head_bits) + '\n' + out[i:]

    if not has(out, 'src="/pwa.js"') and not has(out, "src='pwa.js'") and 'pwa.js' not in out:
        j = out.lower().rfind('</body>')
        if j != -1:
            out = out[:j] + SCRIPT + '\n' + out[j:]
    return out


def main(argv):
    check = '--check' in argv
    missing, done = [], 0
    for path in sorted(pages('.')):
        with open(path, encoding='utf-8') as f:
            html = f.read()
        if '</head>' not in html:
            continue
        new = patch(html)
        if new == html:
            continue
        missing.append(path)
        if check:
            continue
        with open(path, 'w', encoding='utf-8') as f:
            f.write(new)
        done += 1
    if check:
        print('%d page(s) missing PWA wiring' % len(missing))
        for m in missing[:10]:
            print('  ', m)
        return 1 if missing else 0
    print('PWA wiring added to %d page(s)' % done)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
