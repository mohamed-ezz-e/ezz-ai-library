#!/usr/bin/env python3
"""Fail loudly when the post queue is running dry.

    python3 tools/check_queue_depth.py            # 48 hours ahead
    python3 tools/check_queue_depth.py --hours 72

The queue stopped publishing on 2026-12-26 because nobody noticed it had run
out: the last slot was 08:00 and nothing followed it, and the workflow stayed
green while the page went quiet. This check makes a short queue visible - it
exits 1 with the numbers, so the Post queue run goes red instead of silent.

Read-only. It never adds, moves or publishes a slot.
"""
import json
import sys
from datetime import datetime, timedelta, timezone

QUEUE = 'data/post_queue.json'


def main(argv):
    hours = 48
    if '--hours' in argv:
        hours = int(argv[argv.index('--hours') + 1])

    with open(QUEUE, encoding='utf-8') as f:
        queue = json.load(f)

    now = datetime.now(timezone.utc)
    upcoming, broken = [], []
    for s in queue.get('slots', []):
        if s.get('state') != 'pending':
            continue
        try:
            dt = datetime.fromisoformat(s['slot'])
        except (KeyError, ValueError):
            broken.append((s.get('guid', '?'), s.get('slot', '?')))
            continue
        if dt.tzinfo is None:
            broken.append((s.get('guid', '?'), '%s (بلا منطقة زمنية)' % s.get('slot')))
            continue
        if dt >= now:
            upcoming.append((dt, s.get('guid', '')))

    if broken:
        print('FAIL: %d سلوت pending وقته غلط — مش هيتنشر ومش هيتحسب.' % len(broken))
        for guid, slot in broken[:10]:
            print('  %s → %s' % (guid, slot))
        return 1

    upcoming.sort()
    last = upcoming[-1][0] if upcoming else None
    need_by = now + timedelta(hours=hours)

    if last is None or last < need_by:
        print('FAIL: الكيو قصير — محتاج سلوتات تغطي %d ساعة قدام.' % hours)
        print('  السلوتات الجاية: %d' % len(upcoming))
        print('  آخر سلوت جاي: %s' % (last.isoformat() if last else 'مفيش'))
        print('  لازم يكون فيه سلوت عند %s على الأقل.' % need_by.isoformat())
        return 1

    cover = (last - now).total_seconds() / 3600.0
    print('OK: الكيو مغطي %.0f ساعة قدام · %d سلوت جاي · آخر سلوت %s'
          % (cover, len(upcoming), last.strftime('%Y-%m-%d %H:%M %z')))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
