#!/usr/bin/env python3
"""Add one hand-published item to the Facebook feed (data/feed_manual.json).

The marketing agent sends an RSS <item> block plus its image. This script takes
that item verbatim and appends it to the manual list; gen_feed.py then puts it at
the top of facebook-feed.xml with its real image byte size.

    python3 tools/add_feed_item.py --xml /downloads/item.xml \
        --image fb/section-islamic-2026-12-20.jpg

What it reads from the <item>: title, link, guid, pubDate, description.
What it needs from you: the image path inside the repo (the file must already be
copied there, e.g. fb/<name>.jpg), and optionally --type (default: from the
image extension).

Safety: refuses a guid that already exists, refuses a missing image, and never
touches the daily items - those keep coming from data/canonical.json.

Then rebuild and publish the feed:
    python3 tools/gen_feed.py && python3 tools/gen_feed.py --check
"""
import json
import os
import sys
import xml.etree.ElementTree as ET
from datetime import datetime

MANUAL = 'data/feed_manual.json'


def date_of(pubdate):
    """'Sun, 20 Dec 2026 21:15:00 +0200' -> '2026-12-20' (falls back to today)."""
    for fmt in ('%a, %d %b %Y %H:%M:%S %z', '%a, %d %b %Y %H:%M:%S'):
        try:
            return datetime.strptime(pubdate.strip(), fmt).strftime('%Y-%m-%d')
        except ValueError:
            continue
    return datetime.now().strftime('%Y-%m-%d')


def field(item, tag):
    el = item.find(tag)
    return (el.text or '').strip() if el is not None else ''


def main(argv):
    if '--xml' not in argv or '--image' not in argv:
        raise SystemExit(__doc__.strip().splitlines()[0] +
                         '\nusage: add_feed_item.py --xml ITEM.xml --image fb/name.jpg')
    xml_path = argv[argv.index('--xml') + 1]
    image = argv[argv.index('--image') + 1]
    img_type = 'image/jpeg' if image.lower().endswith(('.jpg', '.jpeg')) else 'image/png'

    if not os.path.exists(image):
        raise SystemExit('image not found in the repo: %s' % image)

    root = ET.parse(xml_path).getroot()
    item = root if root.tag == 'item' else root.find('.//item')
    if item is None:
        raise SystemExit('no <item> in %s' % xml_path)

    entry = {
        'guid': field(item, 'guid'),
        'title': field(item, 'title'),
        'link': field(item, 'link'),
        'pubDate': field(item, 'pubDate'),
        'date': date_of(field(item, 'pubDate')),
        'image': image,
        'type': img_type,
        'description': field(item, 'description'),
    }
    if not entry['guid'] or not entry['description']:
        raise SystemExit('item needs both a guid and a description')

    try:
        manual = json.load(open(MANUAL, encoding='utf-8'))
    except FileNotFoundError:
        manual = []
    if any(x.get('guid') == entry['guid'] for x in manual):
        raise SystemExit('guid already in %s: %s' % (MANUAL, entry['guid']))

    manual.append(entry)
    with open(MANUAL, 'w', encoding='utf-8') as f:
        json.dump(manual, f, ensure_ascii=False, indent=1)
    print('added %s (%d chars, image %s, %d bytes) - now run: python3 tools/gen_feed.py'
          % (entry['guid'], len(entry['description']), image, os.path.getsize(image)))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
