#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""نشر سجلات /feed.xml الجديدة على قناة تليجرام — بحد ٤ منشورات في اليوم.

  python3 tools/feed_to_telegram.py --dry-run --sample 5   # يعرض اللي كان هينشر
  python3 tools/feed_to_telegram.py --seed                 # يسجل الـ60 الحاليين كـ«اتنشروا»
  python3 tools/feed_to_telegram.py --apply                # نشر فعلي (محتاج enabled=true)

الحالة في data/telegram_seen.json · والمفتاح data/telegram_feed.json {"enabled": false}.
النشر الفعلي ممنوع لحد ما enabled يبقى true — وده مربوط بتأكيد إن Auto-delete في القناة اتقفل.
"""
import datetime
import json
import os
import re
import sys
import urllib.request

FEED = 'https://ezz-library.pages.dev/feed.xml'
SEEN = 'data/telegram_seen.json'
CONFIG = 'data/telegram_feed.json'
SLOTS = ['10:00', '14:00', '18:00', '21:00']
TZ = datetime.timezone(datetime.timedelta(hours=2))
BASE = 'https://ezz-library.pages.dev'


def load(p, default):
    try:
        return json.load(open(p, encoding='utf-8'))
    except (OSError, ValueError):
        return default


def norm(u):
    """تطبيع الرابط للمطابقة: من غير scheme وwww وشرطة أخيرة."""
    u = (u or '').strip().lower()
    u = re.sub(r'^https?://', '', u)
    u = re.sub(r'^www\.', '', u)
    return u.rstrip('/')


def host_of(u):
    n = norm(u)
    return n.split('/')[0] if n else ''


def sections():
    """خريطة اسم (قسم أو قسم فرعي) -> slug صفحة القسم."""
    try:
        cat = json.load(open('catalog/data/catalog.json', encoding='utf-8'))
    except (OSError, ValueError):
        return {}
    slug_of = {s['key']: s['slug'] for s in cat.get('sections', [])}
    m = {s['title']: s['slug'] for s in cat.get('sections', [])}
    for r in cat.get('records', []):
        sub, sec = r.get('sub'), r.get('sec')
        if sec not in slug_of:
            continue
        if sub:
            m.setdefault(sub, slug_of[sec])
        if r.get('url'):
            m['url:' + norm(r['url'])] = slug_of[sec]
            h = 'host:' + host_of(r['url'])
            prev = m.get(h)
            # الهوست بيتربط بقسم واحد بس؛ لو بيرجع لأكتر من قسم يبقى مش دقيق
            m[h] = slug_of[sec] if prev in (None, slug_of[sec]) else '__ambiguous__'
    return m


def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (ezz-library feed bot)'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode('utf-8', 'replace')


def items(xml):
    out = []
    for raw in re.findall(r'<item>(.*?)</item>', xml, re.S):
        def g(tag):
            m = re.search(r'<%s[^>]*>(.*?)</%s>' % (tag, tag), raw, re.S)
            return (m.group(1).strip() if m else '')
        out.append({'guid': g('guid'), 'link': g('link'), 'title': g('title'), 'desc': g('description')})
    return out


def build(it, slugmap, day):
    title = it['title']
    sec = ''
    if ' — ' in title:
        title, sec = title.rsplit(' — ', 1)
    # الأولوية للرابط: السجل نفسه أدق مصدر لقسمه
    slug = slugmap.get('url:' + norm(it.get('link', '')), '') or slugmap.get(sec, '')
    if not slug and host_of(it.get('link', '')):
        h = slugmap.get('host:' + host_of(it['link']), '')
        slug = '' if h == '__ambiguous__' else h
    if not slug:
        # مفيش قسم دقيق: المنشور ما يتنشرش، وبيتسجل في اللوج
        return None
    link = BASE + '/catalog/s/%s' % slug
    link += '?utm_source=telegram&utm_medium=channel&utm_campaign=daily-%s&utm_content=caption' % day
    title = title.strip()
    if not title:
        # سجل من غير عنوان مايتنشرش
        return None
    desc = re.sub(r'\s+', ' ', (it.get('desc') or '')).strip()
    if len(desc) > 140:
        desc = desc[:139].rstrip() + '…'
    lines = [title]
    if sec:
        lines.append(sec.strip())
    if desc:
        lines.append('')
        lines.append(desc)
    lines.append('')
    lines.append('🔗 ' + link)
    if it['link'] and it['link'] not in link:
        lines.append('المصدر: ' + it['link'])
    return '\n'.join(lines)


def main(argv):
    now = datetime.datetime.now(TZ)
    day = now.strftime('%Y-%m-%d')
    seen = load(SEEN, {'guids': []})
    cfg = load(CONFIG, {'enabled': False})
    try:
        xml = fetch(FEED)
    except Exception as e:
        xml = open('feed.xml', encoding='utf-8').read()
        print('تحذير: الـfeed من الشبكة فشل (%s) — قريت feed.xml المحلي' % e)
    its = items(xml)
    slugmap = sections()
    new = [i for i in its if i['guid'] and i['guid'] not in seen.get('guids', [])]

    if '--seed' in argv:
        seen['guids'] = [i['guid'] for i in its]
        seen['seeded_at'] = now.isoformat(timespec='seconds')
        json.dump(seen, open(SEEN, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('اتسجل %d عنصر كـ«اتنشروا» — النشر يبدأ من أول سجل جديد' % len(its))
        return 0

    if '--dry-run' in argv:
        n = 5
        if '--sample' in argv:
            n = int(argv[argv.index('--sample') + 1])
        print('عناصر في الـfeed: %d · مسجّل: %d · جديد: %d' % (len(its), len(seen.get('guids', [])), len(new)))
        print('الحد اليومي: %d منشورات في المواعيد %s (القاهرة) · النشر الفعلي: %s'
              % (len(SLOTS), ' · '.join(SLOTS), 'مفعّل' if cfg.get('enabled') else 'مقفول'))
        shown, skipped = 0, []
        for it in new:
            msg = build(it, slugmap, day)
            if msg is None:
                skipped.append(it)
                continue
            if shown < n:
                print('\n--- منشور ---')
                print(msg)
                shown += 1
        if skipped:
            print('\n--- سجل بلا رابط قسم دقيق (مايتنشرش) — %d ---' % len(skipped))
            for it in skipped[:5]:
                print('  %s · %s' % (it['title'][:60], it['link'][:60]))
        return 0

    if '--apply' in argv:
        if not cfg.get('enabled'):
            # النشر مقفول بمفتاح في data/telegram_feed.json. ده تخطي مقصود، مش فشل:
            # لو خرجنا بكود خطأ، الوركفلو كله بيموت قبل خطوة «Post the due slot»
            # وسلوتات تيليجرام ماتنزلش — وده اللي حصل يوم ٢٦ ديسمبر.
            print('النشر الفعلي مقفول — data/telegram_feed.json فيها enabled=false · تخطي')
            return 0
        due = [s for s in SLOTS if now.strftime('%H:%M') >= s]
        if not due or not new:
            print('مفيش موعد مستحق أو مفيش سجل جديد')
            return 0
        for it in new:
            msg = build(it, slugmap, day)
            if msg is None:
                print('سجل بلا رابط قسم دقيق — اتجاهل: %s · %s' % (it['title'][:60], it['link'][:60]))
                continue
            print('هينشر: %s' % it['title'])
            return 0
        print('مفيش سجل جديد له رابط قسم دقيق')
        return 0

    print('استخدم --dry-run أو --seed أو --apply')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
