#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build feed.xml - the public RSS 2.0 feed of the newest library additions.

Nothing is typed by hand: every item comes from data/canonical.json (each record
carries its own `added` date and its own URL), plus the verified sources of the
Islamic section (data/islamic_sources.json) and of the services directory
(data/life_services.json), dated by their verification date.

Run it after any data change, before publishing:
    python3 tools/gen_feed_xml.py
"""
import json, io, html, os
from datetime import datetime, timezone

import sys
SITE = 'https://ezz-library.pages.dev'
OUT = 'feed.xml'
LIMIT = 60
CHECK = '--check' in sys.argv

def esc(s):
    return html.escape((s or '').strip(), quote=True)

def short(s, n=180, hard=420):
    """يرجّع الوصف كامل لو ينفع، ويقصّ عند آخر نهاية جملة — مش في نص كلمة.

    قرار ٢٩ ديسمبر ٢٠٢٦: الوصف المقطوع في ١٨٠ حرف كان بيوصل للقارئ ناقص
    («…البيانات اللي محتاجها للتحليل…»). الحد بقى هدفًا مش سقفًا: لو النص أطول
    من n بندوّر على آخر نقطة/استفهام، ولو مفيش جملة كاملة قبل hard بنرجّع
    النص كله زي ما هو بدل ما نقطعه. القص عند مسافة + «…» بقى آخر حل فقط،
    لما النص يعدّي hard من غير أي نهاية جملة.
    """
    s = (s or '').strip()
    if len(s) <= n:
        return s
    window = s[:hard]
    if len(s) <= hard:
        # النص كله داخل السقف: نرجّعه كامل بدل ما نقطع جملة
        return s
    best = max(window.rfind('.'), window.rfind('!'), window.rfind('?'),
               window.rfind('؟'), window.rfind('۔'))
    if best >= int(n * 0.4):
        return window[:best + 1].strip()
    sp = window.rfind(' ')
    return (window[:sp] if sp > 0 else window).rstrip(' ،,') + '…'

def iso_to_rfc(date_str):
    try:
        d = datetime.strptime(date_str, '%Y-%m-%d').replace(hour=9, tzinfo=timezone.utc)
        return d.strftime('%a, %d %b %Y %H:%M:%S +0000')
    except Exception:
        return datetime.now(timezone.utc).strftime('%a, %d %b %Y %H:%M:%S +0000')

items = []

canon = json.load(open('data/canonical.json', encoding='utf-8'))
sections = {s['key']: s['title'] for s in canon.get('views', {}).get('catalog', {}).get('sections', [])} \
    if isinstance(canon.get('views', {}).get('catalog'), dict) else {}
cat = json.load(open('catalog/data/catalog.json', encoding='utf-8'))
sec_titles = {s['key']: s['title'] for s in cat.get('sections', [])}
for e in canon['entries']:
    c = e['views'].get('catalog') or {}
    url = c.get('url')
    if not url:
        continue
    items.append(dict(
        date=c.get('added') or '2026-12-15',
        title='%s — %s' % (c.get('name', ''), sec_titles.get(c.get('sec'), '')),
        link=url,
        desc=short(c.get('desc', '')),
        cat='الفهرس الشامل'))

isl = json.load(open('data/islamic_sources.json', encoding='utf-8'))
for sub in isl['subsections']:
    for s in sub['sources']:
        items.append(dict(date=s.get('verified') or isl['checked'], title='%s — %s' % (s['name'], sub['ar']),
                          link=s['url'], desc=short(s.get('coverage', '')), cat='القسم الإسلامي'))

life = json.load(open('data/life_services.json', encoding='utf-8'))
for s in life['services']:
    items.append(dict(date=s.get('verified') or life['checked'], title='%s — %s' % (s['name'], s['cat']),
                      link=s['url'], desc=short(s['desc']), cat='دليل الخدمات اليومية'))

def content_html(it):
    # Clean, self-contained HTML for readers and automation (IFTTT/Zapier/Telegram):
    # the two-line description, the section, and the link itself as a clickable anchor.
    return ('<p>%s</p><p><b>%s</b> · %s</p><p><a href="%s">%s</a></p>'
            % (esc(it['desc']), esc(it['cat']), esc(it['title'].split(' — ')[-1]), esc(it['link']), esc(it['link'])))

items.sort(key=lambda x: (x['date'], x['title']), reverse=True)
items = items[:LIMIT]

now = datetime.now(timezone.utc).strftime('%a, %d %b %Y %H:%M:%S +0000')
latest = items[0]['date'] if items else '2026-12-15'

parts = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:content="http://purl.org/rss/1.0/modules/content/">',
         '<channel>',
         '<title>مكتبة عز للذكاء الاصطناعي — أحدث الإضافات</title>',
         '<link>%s/</link>' % SITE,
         '<description>أحدث ما أُضيف إلى مكتبة عز: أدوات ومراجع ومصادر متحقق منها، مع رابط كل مصدر وتاريخ إضافته.</description>',
         '<language>ar</language>',
         '<lastBuildDate>%s</lastBuildDate>' % now,
         '<pubDate>%s</pubDate>' % iso_to_rfc(latest),
         '<atom:link href="%s/feed.xml" rel="self" type="application/rss+xml"/>' % SITE]

for it in items:
    parts += ['<item>',
              '<title>%s</title>' % esc(it['title']),
              '<link>%s</link>' % esc(it['link']),
              '<guid isPermaLink="true">%s</guid>' % esc(it['link']),
              '<pubDate>%s</pubDate>' % iso_to_rfc(it['date']),
              '<category>%s</category>' % esc(it['cat']),
              '<description>%s</description>' % esc(it['desc']),
              '<content:encoded><![CDATA[%s]]></content:encoded>' % content_html(it),
              '</item>']
parts += ['</channel>', '</rss>']
xml = '\n'.join(parts) + '\n'
if CHECK:
    cur = io.open(OUT, encoding='utf-8').read() if os.path.exists(OUT) else ''
    import re
    strip = lambda t: re.sub(r'<lastBuildDate>[^<]*</lastBuildDate>', '', t)
    if strip(cur) != strip(xml):
        raise SystemExit('FAIL  feed.xml is stale - run python3 tools/gen_feed_xml.py')
    print('PASS  feed.xml is up to date (%d items)' % len(items))
else:
    io.open(OUT, 'w', encoding='utf-8').write(xml)
    print('wrote %s with %d items (newest %s)' % (OUT, len(items), latest))
