#!/usr/bin/env python3
"""Add one planned post to data/post_queue.json.

The marketing agent sends an RSS <item> block plus its poster image. This puts
the item in the queue with the exact time it should go out; tools/queue_promote.py
then publishes it a few minutes before that time, and the RSS Zap posts it.

    python3 tools/queue_add.py --xml /downloads/item.xml \
        --image fb/section-islamic-2026-12-21.jpg \
        --slot '2026-12-21T08:00:00+02:00'

What it reads from the <item>: title, link, guid, description (the caption, kept
verbatim). The time comes from --slot and nowhere else: pubDate inside the item
is ignored, because the slot is what the schedule runs on.

Refuses a guid that is already in the queue or already in the feed, a missing
image, and a slot in the past. Then commit the image, data/post_queue.json and
push - no feed change yet; the queue does that at the slot.
"""
import json
import os
import sys
import xml.etree.ElementTree as ET
from datetime import datetime

from gen_feed import with_group_line

QUEUE = 'data/post_queue.json'
MANUAL = 'data/feed_manual.json'


def field(item, tag):
    el = item.find(tag)
    return (el.text or '').strip() if el is not None else ''


def main(argv):
    for need in ('--xml', '--image', '--slot'):
        if need not in argv:
            raise SystemExit('usage: queue_add.py --xml ITEM.xml --image fb/x.jpg '
                             "--slot '2026-12-21T08:00:00+02:00'")
    xml_path = argv[argv.index('--xml') + 1]
    image = argv[argv.index('--image') + 1]
    raw_slot = argv[argv.index('--slot') + 1]

    if not os.path.exists(image):
        raise SystemExit('image not found in the repo: %s' % image)
    dt = datetime.fromisoformat(raw_slot)
    if dt.tzinfo is None:
        raise SystemExit('--slot needs a UTC offset, e.g. 2026-12-21T08:00:00+02:00')
    if dt <= datetime.now(dt.tzinfo):
        raise SystemExit('--slot is in the past: %s' % raw_slot)

    root = ET.parse(xml_path).getroot()
    item = root if root.tag == 'item' else root.find('.//item')
    if item is None:
        raise SystemExit('no <item> in %s' % xml_path)

    slot = {
        'guid': field(item, 'guid'),
        'slot': dt.isoformat(),
        'title': field(item, 'title'),
        'link': field(item, 'link'),
        'image': image,
        # the caption as the marketing agent wrote it, plus the one fixed last
        # line every post on the page ends with (the library group link)
        'description': with_group_line(field(item, 'description')),
        'state': 'pending',
    }
    if not slot['guid'] or not slot['description']:
        raise SystemExit('item needs both a guid and a description')

    with open(QUEUE, encoding='utf-8') as f:
        queue = json.load(f)
    if slot['guid'] in set(queue.get('retired_guids', [])):
        raise SystemExit('guid is retired and may never be reused: %s' % slot['guid'])
    if any(s.get('guid') == slot['guid'] for s in queue['slots']):
        raise SystemExit('guid already in the queue: %s' % slot['guid'])
    try:
        with open(MANUAL, encoding='utf-8') as f:
            if any(x.get('guid') == slot['guid'] for x in json.load(f)):
                raise SystemExit('guid already published in %s: %s' % (MANUAL, slot['guid']))
    except FileNotFoundError:
        pass

    queue['slots'].append(slot)
    queue['slots'].sort(key=lambda s: s['slot'])
    with open(QUEUE, 'w', encoding='utf-8') as f:
        json.dump(queue, f, ensure_ascii=False, indent=1)
    print('queued %s for %s (%d chars, image %s, %d bytes)' % (
        slot['guid'], dt.strftime('%Y-%m-%d %H:%M %z'),
        len(slot['description']), image, os.path.getsize(image)))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
