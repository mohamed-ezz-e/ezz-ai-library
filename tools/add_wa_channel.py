#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Add the WhatsApp channel button to the footer of every page that already
carries the library's follow buttons (tg-follow / fb-follow).

The channel went live on 29 December 2026. The footer is the second place the
library lists its channels, after the «مجتمع مكتبة عز» block that
add_follow_block.py writes, so the button is added next to the two that are
already there and never in front of them: the order of the existing buttons is
left exactly as it is.

The run is idempotent: a page that already carries wa-follow is left alone, and
the insert is anchored on the last follow anchor of the footer row, so running
it twice cannot stack a second button.

    python3 tools/add_wa_channel.py            # every *.html in the repo
    python3 tools/add_wa_channel.py --check    # exit 1 if any page is missing it
"""
import os
import re
import sys

WA = 'https://whatsapp.com/channel/0029Vb93muy0rGiRNYxEbl0K'

ICON = ('<svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true" focusable="false">'
        '<path fill="currentColor" d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15'
        '-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475'
        '-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52'
        '.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207'
        '-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372'
        '-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487'
        '.709.306 1.262.489 1.694.625.712.227 1.36.195 1.872.118.571-.085 1.758-.719 2.006-1.413'
        '.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004'
        'a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26'
        'c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994'
        'c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892'
        'c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005'
        'c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413"/></svg>')

LINK = ('<a class="wa-follow" href="%s" target="_blank" rel="noopener noreferrer" '
        'aria-label="قناة مكتبة عز على واتساب">%sقناة واتساب</a>' % (WA, ICON))

# آخر زرار في صف المتابعة: جروب فيسبوك، ولو الصفحة مفيهاش جروب يبقى تليجرام.
ANCHORS = [re.compile(r'<a class="fb-follow"[^>]*>.*?</a>', re.S),
           re.compile(r'<a class="tg-follow"[^>]*>.*?</a>', re.S)]


def pages(root='.'):
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in ('.git', 'node_modules', 'pagefind', 'data', 'tools')]
        for f in files:
            if f.endswith('.html'):
                yield os.path.join(base, f)


def add(html):
    """Return the page with the button appended to its footer row, or None when
    the page has no footer row at all."""
    if 'f-follow' not in html:
        return None
    if 'wa-follow' in html:
        return html
    for pat in ANCHORS:
        hits = list(pat.finditer(html))
        if hits:
            m = hits[-1]
            return html[:m.end()] + LINK + html[m.end():]
    return None


def main(argv):
    check = '--check' in argv
    missing, done = [], 0
    for path in sorted(pages('.')):
        with open(path, encoding='utf-8') as f:
            html = f.read()
        new = add(html)
        if new is None:
            continue
        if check:
            if new != html:
                missing.append(path)
            continue
        if new != html:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(new)
            done += 1
    if check:
        print('%d page(s) would change' % len(missing))
        for m in missing[:20]:
            print('  ', m)
        return 1 if missing else 0
    print('added the WhatsApp button to %d page(s)' % done)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
