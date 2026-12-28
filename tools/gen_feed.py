#!/usr/bin/env python3
"""Build facebook-feed.xml - the RSS 2.0 feed Zapier reads to post to Facebook.

One item per day that has library activity, newest first, the last 30 kept.
Nothing is typed by hand: the counts and the example names come from
data/canonical.json (every catalog record carries its own `added` date) and the
totals come from data/stats.json.

Each item needs an image, because Zapier's Photo field takes a direct PNG URL:
    fb/YYYY-MM-DD.png must exist for every date in the feed, and its real byte
    size goes into <enclosure length="...">.
Render one with:      python3 tools/gen_fb_card.py 2026-12-18
(that needs playwright; any 1200x630 PNG dropped in fb/ also works).

A hand-written caption can replace the generated one for a given day: add
    {"2026-12-18": "النص كامل هنا"}
to data/feed_captions.json. Plain text only, real line breaks, no HTML.

Usage:
    python3 tools/gen_feed.py           # write facebook-feed.xml
    python3 tools/gen_feed.py --check   # fail if facebook-feed.xml is stale
"""
import json
import os
import re
import sys
from datetime import date, datetime, timedelta, timezone

SITE = 'https://ezz-library.pages.dev'
# Every public URL in the feed points at the one address: the site. The enclosure
# is what Facebook fetches the picture from and the atom:link says where the feed
# itself lives; both are served from the same deploy as the pages, and the old
# github.io host must not appear in anything a reader or a crawler can see.
IMG_BASE = SITE
FEED = 'facebook-feed.xml'
CARDS = 'fb'
KEEP = 30
# Nothing before this date ever enters the feed: the first live Zapier run must
# produce exactly one post (2026-12-17), and a rebuild must not re-add older days.
FEED_START = '2026-12-21'
# Every post that goes out on the page ends with this one line, after the post
# text: the library's Facebook group. The fixed /groups/<id>/ address is used,
# never a /share/ link, which can be a temporary invite. tools/queue_add.py and
# tools/queue_promote.py import these so a queued slot carries the same line.
GROUP_URL = 'https://www.facebook.com/groups/2669027500204753/'
GROUP_LINE = 'انضم لجروب المكتبة: %s' % GROUP_URL


def with_group_line(text):
    """Append the group line unless the text already carries it, so a caption
    that came with the line is never given a second one."""
    text = (text or '').strip()
    if GROUP_URL in text:
        return text
    return (text + '\n\n' + GROUP_LINE) if text else GROUP_LINE
MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو',
          'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')


def ar(n):
    return str(n).translate(AR)


def ar_date(d):
    y, m, day = (int(x) for x in d.split('-'))
    return '%s %s %s' % (ar(day), MONTHS[m - 1], ar(y))


def lib_names():
    try:
        res = json.load(open('resources.json', encoding='utf-8'))
    except FileNotFoundError:
        return set()
    return {(r.get('n') or '').strip() for r in res.get('resources', [])}


def load():
    canon = json.load(open('data/canonical.json', encoding='utf-8'))
    stats = json.load(open('data/stats.json', encoding='utf-8'))
    days = {}
    for e in canon['entries']:
        cat = e['views'].get('catalog') or {}
        added = cat.get('added')
        # count what the library itself gained that day - the same set /new/ lists -
        # so the number on the post matches the page it links to
        if not added or added < FEED_START or not e['views'].get('library'):
            continue
        d = days.setdefault(added, {'n': 0, 'names': []})
        d['n'] += 1
        name = (cat.get('name') or cat.get('en') or '').strip()
        if name and name not in d['names']:
            d['names'].append(name)
    return days, stats


def caption(d, info, stats):
    try:
        over = json.load(open('data/feed_captions.json', encoding='utf-8'))
        if d in over and over[d].strip():
            return with_group_line(over[d])
    except FileNotFoundError:
        pass
    n = info['n']
    lib = lib_names()
    ordered = sorted(info['names'], key=lambda x: (x not in lib, info['names'].index(x)))
    names = ordered[:6]
    lines = ['جديد مكتبة عز — %s' % ar_date(d), '']
    lines.append(('اتضاف النهارده %s مصادر جديدة للمكتبة:' % ar(n)) if n > 2
                 else ('اتضاف النهارده %s مصدر جديد للمكتبة:' % ar(n)))
    lines += ['• %s' % x for x in names]
    if n > len(names):
        lines.append('• وغيرهم كتير')
    lines += [
        '',
        'كل مصدر في المكتبة متحقق منه، وتاريخ فحصه مسجل على بطاقته، '
        'والفهرس الشامل بيجمع المكتبة كلها في قاعدة واحدة.',
        '',
        'إجمالي الفهرس: %s مصدرًا' % ar(stats['catalog']['records']),
        'المكتبة الرئيسية: %s موردًا' % ar(stats['library']['resources']),
        '',
        'الجديد كله: %s/new/' % SITE,
        'المكتبة: %s/' % SITE,
    ]
    return with_group_line('\n'.join(lines))


def parsed_pubdate(text):
    """'Mon, 21 Dec 2026 07:55:00 +0200' -> an aware datetime. The feed is sorted
    on this, never on the string, and a bad date stops the build instead of
    quietly landing the item in the wrong place."""
    for fmt in ('%a, %d %b %Y %H:%M:%S %z', '%a, %d %b %Y %H:%M:%S'):
        try:
            return datetime.strptime(text.strip(), fmt)
        except ValueError:
            continue
    raise SystemExit('unreadable pubDate: %r' % text)


def pubdate(d):
    dt = datetime.strptime(d, '%Y-%m-%d').replace(hour=20)
    return dt.strftime('%a, %d %b %Y %H:%M:%S +0200')


def queue_config():
    """data/post_queue.json decides whether the auto daily item is still on.
    While the slot queue runs the campaign (suppress_daily_from), a day at or
    after that date never adds the generated item - otherwise a day with library
    activity would add a fifth, unplanned post. Earlier days stay untouched."""
    try:
        return json.load(open('data/post_queue.json', encoding='utf-8'))
    except FileNotFoundError:
        return {}


def manual_items():
    """Hand-published items, newest first. data/feed_manual.json is a list of
    {guid,title,link,pubDate,date,image,type,description}. `description` is used
    verbatim, so a manual post can carry its exact caption. `image` is a repo
    path; its real byte size goes into the enclosure length.
    """
    try:
        raw = json.load(open('data/feed_manual.json', encoding='utf-8'))
    except FileNotFoundError:
        return []
    out = []
    for it in raw:
        img = it['image']
        if not os.path.exists(img):
            raise SystemExit('missing %s - the manual feed item needs its image' % img)
        out.append({
            'title': it['title'],
            'guid': it['guid'],
            'link': it.get('link') or (SITE + '/'),
            'pubdate': it['pubDate'],
            'date': it.get('date') or FEED_START,
            'desc': it['description'],
            'url': '%s/%s' % (IMG_BASE, img),
            'type': it.get('type') or 'image/jpeg',
            'len': os.path.getsize(img),
        })
    return out


def build():
    days, stats = load()
    items = []
    cut = queue_config().get('suppress_daily_from')
    for d in [x for x in sorted(days, reverse=True)[:KEEP] if not cut or x < cut]:
        png = os.path.join(CARDS, '%s.png' % d)
        if not os.path.exists(png):
            raise SystemExit('missing %s - run: python3 tools/gen_fb_card.py %s' % (png, d))
        items.append({
            'date': d,
            'title': 'جديد مكتبة عز — %s' % ar_date(d),
            'guid': 'ezz-library-%s' % d,
            'link': SITE + '/',
            'desc': caption(d, days[d], stats),
            'url': '%s/%s/%s.png' % (IMG_BASE, CARDS, d),
            'type': 'image/png',
            'len': os.path.getsize(png),
        })
    for d, it in enumerate(items):
        it['pubdate'] = pubdate(it['date'])
    # one order for the whole feed: newest pubDate first. Sorting the raw pubDate
    # strings put "Sun, 20 Dec" above "Mon, 21 Dec" (S before M), so a new item
    # could land below yesterday's and an RSS trigger reading the top item would
    # find nothing new. Parse the date and sort on it, every time, for every item.
    items = items + manual_items()
    items.sort(key=lambda it: parsed_pubdate(it['pubdate']), reverse=True)

    # The caption of every item quotes library totals, and a feed that goes out
    # with yesterday's totals tells the audience a number that is not true any
    # more (764 posted while the library had 944). Refresh every item's numbers
    # from the data here, and stamp the day they belong to, so the feed can only
    # ever carry today's figures.
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
        from sync_queue_numbers import (numbers as _numbers, rewrite as _rewrite,
                                        with_date_line as _dated, section_counts as _secs,
                                        rewrite_section as _rsec)
        _n, _sc = _numbers(), _secs()
        _today = datetime.now(timezone(timedelta(hours=2))).strftime('%Y-%m-%d')
        for _it in items:
            _slug = None
            _m = re.search(r'/([a-z0-9-]+)(?:\.html)?(?:[?#].*)?$', _it.get('link') or '')
            if _m:
                _slug = _m.group(1)
            _it['desc'] = _dated(_rsec(_rewrite(_it['desc'], _n), _slug, _sc), _today)
    except Exception as _exc:  # the drift checks catch a stale caption anyway
        print('warning: feed caption numbers not refreshed: %s' % _exc)
    if not items:
        raise SystemExit('the feed would be empty: no daily records and no manual items')

    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">',
           '  <channel>',
           '    <title>جديد مكتبة عز للذكاء الاصطناعي</title>',
           '    <link>%s/</link>' % SITE,
           '    <description>كل اللي بيتضاف لمكتبة عز: مصادر وأدوات ومراجع مجانية، '
           'بفحص وتاريخ تحقق.</description>',
           '    <language>ar-eg</language>',
           '    <lastBuildDate>%s</lastBuildDate>' % items[0]['pubdate'],
           '    <atom:link href="%s/%s" rel="self" type="application/rss+xml" />' % (IMG_BASE, FEED)]
    for it in items:
        out += [
            '    <item>',
            '      <title>%s</title>' % it['title'],
            '      <link>%s</link>' % it['link'],
            '      <guid isPermaLink="false">%s</guid>' % it['guid'],
            '      <pubDate>%s</pubDate>' % it['pubdate'],
            '      <description><![CDATA[%s]]></description>' % it['desc'],
            # الطول بالبايت اتشال بقرار ٢٩ ديسمبر ٢٠٢٦: الصور بتترسم وقت النشر
            # في البيئة اللي بتنشر، وكل بيئة بتطلع نفس الصورة ببايتات مختلفة،
            # فطول الملف في الفيد كان بيخلّي نص الفيد يتغير بين البيئتين من غير
            # أي تغيير حقيقي. الفيد بيشاور على الصورة، والبوابة بتقارن البيانات.
            '      <enclosure url="%s" type="%s" />' % (it['url'], it['type']),
            '    </item>',
        ]
    out += ['  </channel>', '</rss>', '']
    return '\n'.join(out)


def main(argv):
    xml = build()
    check = '--check' in argv
    if check:
        try:
            old = open(FEED, encoding='utf-8').read()
        except FileNotFoundError:
            old = None
        if old != xml:
            print('STALE: %s does not match data - run python3 tools/gen_feed.py' % FEED)
            return 1
        print('PASS %s is up to date' % FEED)
        return 0
    with open(FEED, 'w', encoding='utf-8') as f:
        f.write(xml)
    print('wrote %s' % FEED)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
