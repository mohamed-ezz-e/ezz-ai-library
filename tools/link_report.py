#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يصنّف نتيجة فحص الروابط: مكسور فعلاً / محجوب عن الفحص / بطيء.

القاعدة (بقرار محمد): مش كل ما الفاحص يشتكي يعني الرابط مكسور.
- أخطاء حقيقية تفشّل التشغيل: 404 · 410 · 5xx · DNS · شهادة منتهية · موقع مش بيرد خالص.
- محجوب عن الفحص، مش خطأ: 202 · 400 · 401 · 403 · 405 · 412 · 429 · شهادة ناقصة السلسلة
  · HTTP/2 protocol error · reset.
- Timeouts: تحذير، ومعاها إعادة محاولة واحدة للمواقع الحكومية بحد ٤٠ ثانية.

الأوامر:
  gov-list REPORT          يطبع روابط الـtimeout الحكومية (لإعادة المحاولة)
  build REPORT [--retry R] يكتب rolling-body.md و link-real-count.txt
"""
import json
import re
import sys

GOV = re.compile(r'://(?:[^/]*\.)?gov(?:\.[a-z]{2})?(?:[:/]|$)|://[^/]*\.gov\.[a-z]{2}(?:[:/]|$)')

BLOCKED_CODES = {202, 400, 401, 403, 405, 412, 429}

LINE = re.compile(r'^\*\s+\[(?P<tag>[^\]]+)\]\s+<(?P<url>[^>]+)>\s*(?:\(at [0-9:]+\))?\s*\|?\s*(?P<why>.*)$')


def parse(path):
    """[(tag, url, why)] من تقرير lychee بصيغة markdown."""
    out = []
    try:
        text = open(path, encoding='utf-8').read()
    except FileNotFoundError:
        return out
    for raw in text.splitlines():
        m = LINE.match(raw.strip())
        if not m:
            continue
        tag = m.group('tag').strip()
        url = m.group('url').strip()
        why = (m.group('why') or '').strip()
        if tag.upper() == 'TIMEOUT':
            out.append(('TIMEOUT', url, why or 'Request timed out'))
        elif tag.isdigit():
            out.append((int(tag), url, why))
        elif tag.upper() == 'ERROR':
            out.append(('ERROR', url, why))
    return out


def classify(item):
    """يرجّع (bucket, reason) حيث bucket في: real / blocked / slow."""
    tag, url, why = item
    w = why.lower()
    if tag == 'TIMEOUT':
        return 'slow', why or 'Request timed out'
    if 'ssl certificate expired' in w or 'certificate has expired' in w or 'expired certificate' in w:
        return 'real', why
    if 'ssl certificate not trusted' in w or 'incomplete chain' in w or 'unknown issuer' in w:
        return 'blocked', why
    if 'http/2' in w:
        return 'blocked', why
    if 'reset by peer' in w or 'connection reset' in w:
        return 'blocked', why
    if 'connection failed' in w or 'dns' in w or 'lookup address' in w or 'failed to resolve' in w:
        return 'real', why
    if 'ssl certificate error' in w or 'certificate' in w:
        return 'blocked', why
    if isinstance(tag, int):
        if tag in BLOCKED_CODES:
            return 'blocked', why
        if tag in (404, 410) or tag >= 500:
            return 'real', why
        return 'blocked', why
    return 'blocked', why or 'سبب غير معروف'


def gov_urls(path):
    urls = []
    for item in parse(path):
        if item[0] != 'TIMEOUT':
            continue
        if GOV.search(item[1]) and item[1] not in urls:
            urls.append(item[1])
    return urls


def summary(path):
    counts = {'real': 0, 'blocked': 0, 'slow': 0}
    rows = {'real': [], 'blocked': [], 'slow': []}
    for item in parse(path):
        b, why = classify(item)
        counts[b] += 1
        rows[b].append((item[1], why))
    return counts, rows


def merge(primary, retry):
    """نتيجة إعادة المحاولة بتحل محل نتيجة الفحص الأول للمواقع اللي اتجرّبت تاني."""
    counts, rows = summary(primary)
    tried = gov_urls(primary)
    if not tried:
        return counts, rows
    retry_items = parse(retry) if retry else []
    still_failing = {i[1] for i in retry_items}
    fixed = set(tried) - still_failing
    if fixed:
        for bucket in ('slow', 'blocked', 'real'):
            keep = [r for r in rows[bucket] if r[0] not in fixed]
            counts[bucket] = len(keep)
            rows[bucket] = keep
    for item in retry_items:
        b, why = classify(item)
        if b == 'slow':
            why = 'لسه بطيء بعد إعادة المحاولة (٤٠ ثانية)'
        if item[1] not in [r[0] for r in rows[b]]:
            rows[b].append((item[1], why))
            counts[b] += 1
    return counts, rows


def build(primary, retry=None):
    counts, rows = merge(primary, retry) if retry else summary(primary)
    total = sum(counts.values())
    out = []
    out.append('## الخلاصة')
    out.append('')
    out.append('| البند | العدد |')
    out.append('|-------|-------|')
    out.append('| أخطاء حقيقية (تفشّل الفحص) | %d |' % counts['real'])
    out.append('| محجوب عن الفحص (مش خطأ) | %d |' % counts['blocked'])
    out.append('| بطيء / Timeout (تحذير) | %d |' % counts['slow'])
    out.append('')
    if counts['real']:
        out.append('## روابط مكسورة فعلاً')
        out.append('')
        for url, why in sorted(rows['real']):
            out.append('* <%s> — %s' % (url, why))
        out.append('')
    else:
        out.append('مفيش رابط مكسور فعلاً في الفحص ده.')
        out.append('')
    if counts['blocked'] or counts['slow']:
        out.append('<details><summary>محجوب عن الفحص / بطيء — مش أخطاء</summary>')
        out.append('')
        if counts['blocked']:
            out.append('**محجوب عن الفحص** (الموقع بيرفض الفحص الآلي أو شهادته ناقصة — بيفتح في المتصفح):')
            out.append('')
            for url, why in sorted(rows['blocked']):
                out.append('* <%s> — %s' % (url, why))
            out.append('')
        if counts['slow']:
            out.append('**بطيء** (مفيش رد في الوقت المسموح، وأغلبها مواقع حكومية):')
            out.append('')
            for url, why in sorted(rows['slow']):
                out.append('* <%s> — %s' % (url, why))
            out.append('')
        out.append('</details>')
        out.append('')
    out.append('المجموع: %d رابط في الفحص.' % total)
    body = '\n'.join(out) + '\n'
    open('rolling-body.md', 'w', encoding='utf-8').write(body)
    open('link-real-count.txt', 'w', encoding='utf-8').write('%d\n' % counts['real'])
    write_state(rows)
    return counts


def write_state(rows, path='link-state.json'):
    """المصدر الوحيد لحالة الرابط: ملف واحد بيقرأ منه الموقع والبلاغ.

    down = مكسور فعلاً · blocked = محجوب عن الفحص الآلي (بيفتح في المتصفح)
    review = بطيء/مش رد في الوقت · أي رابط مش في الملف حالته works
    """
    import datetime
    urls = {}
    for url, why in rows.get('real', []):
        urls[url] = {'state': 'down', 'why': why}
    for url, why in rows.get('blocked', []):
        urls[url] = {'state': 'blocked', 'why': why}
    for url, why in rows.get('slow', []):
        urls[url] = {'state': 'recheck', 'why': why}
    data = {'checked': datetime.date.today().isoformat(), 'urls': urls}
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(data, fh, ensure_ascii=False, sort_keys=True)
        fh.write('\n')
    return len(urls)


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    cmd = argv[1]
    if cmd == 'gov-list':
        for u in gov_urls(argv[2]):
            print(u)
        return 0
    if cmd == 'build':
        retry = None
        if '--retry' in argv:
            retry = argv[argv.index('--retry') + 1]
        c = build(argv[2], retry)
        print('حقيقي: %d · محجوب: %d · بطيء: %d' % (c['real'], c['blocked'], c['slow']))
        return 0
    print('أمر غير معروف: %s' % cmd, file=sys.stderr)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv))
