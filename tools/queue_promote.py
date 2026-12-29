#!/usr/bin/env python3
"""Publish the due post slot into facebook-feed.xml.

data/post_queue.json holds every planned Facebook post: its caption, its image
and the exact time it should go out. A GitHub Actions workflow runs this script
every five minutes; when a slot comes due it appends that item to
data/feed_manual.json, marks it published and rebuilds the feed, so the RSS Zap
finds exactly one new item and posts it.

A slot never goes out before its time. It is promoted by the first run that
finds the slot time reached, and it stays eligible for `late_grace_minutes`
(45) after that, so a late workflow run still publishes it instead of skipping
it. Past that grace the slot is never published hours late: with --write it is
moved to the terminal state `missed` (with `missed_at`), so a slot whose window
has gone can never sit in `pending` for ever and hide behind a MISSED line in
every later run.

Dry run by default. --write does it.

    python3 tools/queue_promote.py                  # what is due right now?
    python3 tools/queue_promote.py --status         # every slot and its state
    python3 tools/queue_promote.py --write          # publish what is due
    python3 tools/queue_promote.py --now 2026-12-21T07:55:00+02:00 --write

Exit code 0 whether or not something was due; non-zero only on a real error, so
a broken queue stops the workflow instead of skipping a post in silence.
"""
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone

CAIRO = timezone(timedelta(hours=2))  # the feed's dates are written in Cairo time

from gen_feed import with_group_line

QUEUE = 'data/post_queue.json'
MANUAL = 'data/feed_manual.json'


def load_queue():
    with open(QUEUE, encoding='utf-8') as f:
        return json.load(f)


def load_manual():
    try:
        with open(MANUAL, encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return []


def slot_time(slot):
    """Parse the slot's ISO time. A time without an offset is refused: the whole
    point is that 08:00 means 08:00 in Cairo, not 08:00 UTC."""
    raw = (slot.get('slot') or '').strip()
    if not raw:
        raise SystemExit('slot %s has no time' % slot.get('guid'))
    try:
        dt = datetime.fromisoformat(raw)
    except ValueError:
        raise SystemExit('slot %s has an unreadable time: %s' % (slot.get('guid'), raw))
    if dt.tzinfo is None:
        raise SystemExit('slot %s has no UTC offset (write +02:00): %s'
                         % (slot.get('guid'), raw))
    return dt


def pubdate(dt):
    return dt.strftime('%a, %d %b %Y %H:%M:%S %z')


def entry_for(slot, dt, now):
    img = slot['image']
    if not os.path.exists(img):
        raise SystemExit('slot %s: image missing from the repo: %s' % (slot['guid'], img))
    desc = (slot.get('description') or '').strip()
    if not desc:
        raise SystemExit('slot %s has no description (the post text)' % slot['guid'])
    # every post on the page ends with the group line, including a slot queued
    # before that rule existed; with_group_line never adds it twice
    desc = with_group_line(desc)
    # The caption quotes library totals. Refresh them from the data at the moment
    # the slot is promoted, so a slot queued days ago can never reach the page
    # with yesterday's numbers (a cached feed once posted 764 while the library
    # had 944). Never trust a number stored in the slot itself.
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
        from sync_queue_numbers import (numbers as _numbers, rewrite as _rewrite,
                                        with_date_line as _dated, section_counts as _secs,
                                        rewrite_section as _rsec)
        _slug = None
        _m = re.search(r'/([a-z0-9-]+)(?:\.html)?(?:[?#].*)?$', (slot.get('link') or ''))
        if _m:
            _slug = _m.group(1)
        desc = _dated(_rsec(_rewrite(desc, _numbers()), _slug, _secs()),
                      now.astimezone(CAIRO).strftime('%Y-%m-%d'))
    except Exception as exc:  # never block a post on the refresh; check_canonical catches drift
        print('warning: caption numbers not refreshed: %s' % exc)
    return {
        'guid': slot['guid'],
        'title': (slot.get('title') or '').strip() or 'مكتبة عز للذكاء الاصطناعي',
        'link': (slot.get('link') or '').strip(),
        'pubDate': pubdate(now.astimezone(CAIRO)),
        'date': dt.strftime('%Y-%m-%d'),
        'image': img,
        'type': 'image/jpeg' if img.lower().endswith(('.jpg', '.jpeg')) else 'image/png',
        'description': desc,
    }


def status(queue):
    now = datetime.now(timezone.utc)
    for s in queue['slots']:
        dt = slot_time(s)
        state = s.get('state', 'pending')
        if s.get('telegram_only'):
            print('telegram-only %s %s  %s  %s' % (s.get('slot', ''), s.get('state', 'pending'),
                                                   s.get('guid', ''), s.get('image', '')))
            continue
        mark = state if state in ('published', 'superseded', 'missed') else (
            'DUE' if dt <= now <= dt + timedelta(minutes=int(queue.get('late_grace_minutes', 45)))
            else ('MISSED' if now > dt else 'waiting'))
        print('%-10s %s  %s  %s' % (mark, dt.strftime('%Y-%m-%d %H:%M %z'),
                                    s['guid'], s.get('image', '')))
    print('%d slot(s), %d published' % (len(queue['slots']),
                                        sum(1 for s in queue['slots'] if s.get('state') == 'published')))


def main(argv):
    queue = load_queue()
    if '--status' in argv:
        status(queue)
        return 0

    now = datetime.now(timezone.utc)
    if '--now' in argv:
        now = datetime.fromisoformat(argv[argv.index('--now') + 1])
        if now.tzinfo is None:
            raise SystemExit('--now needs an offset, e.g. 2026-12-21T07:55:00+02:00')

    grace = timedelta(minutes=int(queue.get('late_grace_minutes', 45)))
    write = '--write' in argv

    # only a pending slot can go out: published ones already did, and a
    # superseded one was replaced by a later slot with a fresh guid
    # telegram_only slots are Telegram's own; they never enter the Facebook feed
    due = [s for s in queue['slots']
           if s.get('state', 'pending') == 'pending' and not s.get('telegram_only')
           and slot_time(s) <= now <= slot_time(s) + grace]
    stale = [s for s in queue['slots']
             if s.get('state', 'pending') == 'pending' and not s.get('telegram_only')
             and now > slot_time(s) + grace]
    for s in stale:
        print('MISSED  %s was due %s and its %d-minute grace has passed - not published%s'
              % (s['guid'], slot_time(s).strftime('%Y-%m-%d %H:%M %z'),
                 int(queue.get('late_grace_minutes', 45)),
                 '' if not write else ' - marking it missed so it stops showing as pending'))
    if write:
        # سجل دائم: البوست اللي بيضيع لازم يفضل مكتوب حتى لو post_queue.json
        # اتعاد توليده. من غير السطر ده، بوست ضايع = بوست هيتكرر بكرة ومحدش عارف.
        # ROOT مش معرّف في الموديول ده — نفس عيب telegram_publish (٢٩ ديسمبر).
        log_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                'data/post_log.jsonl')
        for s in stale:
            s['state'] = 'missed'
            s['missed_at'] = now.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
            s['missed_reason'] = ('the workflow did not run inside the %d-minute grace window'
                                  % int(queue.get('late_grace_minutes', 45)))
            try:
                with open(log_path, 'a', encoding='utf-8') as fh:
                    fh.write(json.dumps({'event': 'missed', 'guid': s.get('guid'),
                                         'slot': s.get('slot'), 'title': s.get('title'),
                                         'missed_at': s['missed_at'],
                                         'reason': s['missed_reason']},
                                        ensure_ascii=False) + '\n')
            except OSError:
                pass
    if not due and not (write and stale):
        print('nothing due at %s (next: %s)' % (
            now.strftime('%Y-%m-%d %H:%M %z'),
            min((slot_time(s).strftime('%Y-%m-%d %H:%M %z')
                 for s in queue['slots']
                 if s.get('state', 'pending') == 'pending' and not s.get('telegram_only')), default='none')))
        return 0

    retired = set(queue.get('retired_guids', []))
    due = [s for s in due if s['guid'] not in retired]
    manual = load_manual()
    taken = {x.get('guid') for x in manual}
    max_attempts = int(queue.get('max_attempts', 3))
    for slot in due:
        dt = slot_time(slot)
        # سقف المحاولات: العنصر اللي فشل ٣ مرات مايتعادش للأبد، بيتحط failed بسبب
        if int(slot.get('attempts') or 0) >= max_attempts:
            if write:
                slot['state'] = 'failed'
                slot['failed_at'] = now.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
                slot['failed_reason'] = ('تجاوز سقف %d محاولات نشر' % max_attempts)
            print('FAILED  %s تجاوز %d محاولات - مش هيتعاد' % (slot['guid'], max_attempts))
            continue
        if write:
            slot['attempts'] = int(slot.get('attempts') or 0) + 1
            slot['last_attempt_at'] = now.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        if slot['guid'] in taken:
            print('%s is already in %s - marking it published' % (slot['guid'], MANUAL))
        else:
            manual.append(entry_for(slot, dt, now))
            taken.add(slot['guid'])
            print('%s -> %s (%d chars, image %s)' % (
                slot['guid'], dt.strftime('%Y-%m-%d %H:%M %z'),
                len(slot['description']), slot['image']))
        slot['state'] = 'published'
        slot['published_at'] = now.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')

    if not write:
        print('dry run - nothing written. Add --write to publish.')
        return 0

    with open(MANUAL, 'w', encoding='utf-8') as f:
        json.dump(manual, f, ensure_ascii=False, indent=1)
    with open(QUEUE, 'w', encoding='utf-8') as f:
        json.dump(queue, f, ensure_ascii=False, indent=1)

    subprocess.run([sys.executable, 'tools/gen_feed.py'], check=True)
    print('rebuilt facebook-feed.xml')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
