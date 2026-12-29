# -*- coding: utf-8 -*-
"""متوسط تأخير النشر: كام دقيقة بين موعد السلوت ووقت نشره الفعلي.

الطلب (٢٩ ديسمبر ٢٠٢٦): «٤٦ دقيقة تأخير مش كارثة، بس لو بقى ٤ ساعات كل يوم يبقى
الجدولة مش شغالة وإحنا بنقول شغالة. راقبه أسبوع وقولي المتوسط.»

بيقرا من مكانين:
  * data/post_log.jsonl — أحداث `posted` ومعاها `minutes_late` (من ٢٩ ديسمبر).
  * data/post_queue.json — `telegram_sent_at` مقابل `slot` (بيغطي الأقدم).

  python3 tools/post_latency.py             # آخر ٧ أيام
  python3 tools/post_latency.py --days 30
"""
import datetime
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def rows():
    out = {}
    log = os.path.join(ROOT, 'data/post_log.jsonl')
    if os.path.exists(log):
        for line in open(log, encoding='utf-8'):
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            if rec.get('event') == 'posted' and rec.get('guid'):
                out[rec['guid']] = {
                    'slot': rec.get('slot'), 'title': rec.get('title'),
                    'minutes_late': rec.get('minutes_late'), 'source': 'log'}
    q = os.path.join(ROOT, 'data/post_queue.json')
    if os.path.exists(q):
        for s in json.load(open(q, encoding='utf-8'))['slots']:
            guid = s.get('guid')
            sent = s.get('telegram_sent_at')
            if not sent or guid in out:
                continue
            try:
                a = datetime.datetime.fromisoformat(s['slot'])
                b = datetime.datetime.fromisoformat(sent.replace('Z', '+00:00'))
            except (KeyError, ValueError):
                continue
            out[guid] = {'slot': s.get('slot'), 'title': s.get('title'),
                         'minutes_late': int((b - a).total_seconds() // 60),
                         'source': 'queue'}
    return out


def main(argv):
    days = 7
    if '--days' in argv:
        days = int(argv[argv.index('--days') + 1])
    since = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=days)
    data = []
    for guid, r in rows().items():
        if not r.get('slot'):
            continue
        try:
            t = datetime.datetime.fromisoformat(r['slot'])
        except ValueError:
            continue
        if t < since:
            continue
        data.append((r['minutes_late'] if r['minutes_late'] is not None else 0, guid, r))
    if not data:
        print('مفيش سلوتات منشورة في آخر %d يوم.' % days)
        return 0
    data.sort()
    late = [d[0] for d in data]
    avg = sum(late) / len(late)
    over = [d for d in data if d[0] > 90]
    print('آخر %d يوم · سلوتات منشورة: %d' % (days, len(late)))
    print('متوسط التأخير: %.1f دقيقة · الوسيط: %d · أقصى: %d · أكتر من ٩٠ دقيقة: %d (%.0f%%)'
          % (avg, late[len(late) // 2], max(late), len(over), 100.0 * len(over) / len(late)))
    print('أبطأ ٥:')
    for m, guid, r in data[-5:][::-1]:
        print('  +%4d دقيقة  %s  %s' % (m, guid, (r.get('title') or '')[:50]))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
