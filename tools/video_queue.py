#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""اختيار فيديو تليجرام المستحق من video/schedule.json مع منع التكرار.

  python3 tools/video_queue.py --due            # يطبع JSON للمدخل المستحق (أو فاضي)
  python3 tools/video_queue.py --mark DATE SLOT MESSAGE_ID   # يسجل النشر بعد النجاح
  python3 tools/video_queue.py --selftest       # يختبر منع التكرار والملفات الناقصة
"""
import datetime
import json
import os
import sys

SCHEDULE = 'video/schedule.json'
POSTED = 'video/posted.json'
TZ = datetime.timezone(datetime.timedelta(hours=2))  # القاهرة (EET)


def load(path, default):
    try:
        return json.load(open(path, encoding='utf-8'))
    except (OSError, ValueError):
        return default


def now_cairo():
    return datetime.datetime.now(TZ)


def due(now=None, schedule=None, posted=None):
    """يرجع أول مدخل وقته جه ولسه ما اتنشرش، أو None."""
    now = now or now_cairo()
    sch = schedule if schedule is not None else load(SCHEDULE, {'items': []})
    pos = posted if posted is not None else load(POSTED, {'items': []})
    done = {(p.get('date'), p.get('slot')) for p in pos.get('items', [])}
    for it in sch.get('items', []):
        key = (it.get('date'), it.get('slot'))
        if key in done:
            continue
        try:
            when = datetime.datetime.strptime('%s %s' % (it['date'], it['at']), '%Y-%m-%d %H:%M')
        except (KeyError, ValueError):
            return {'error': 'مدخل في الجدول صيغته غلط: %s' % json.dumps(it, ensure_ascii=False)}
        when = when.replace(tzinfo=TZ)
        if when <= now:
            missing = [p for p in (it.get('file'), it.get('caption')) if not p or not os.path.exists(p)]
            if missing:
                return {'error': 'المدخل %s/%s ناقص: %s' % (it.get('date'), it.get('slot'), ' · '.join(str(m) for m in missing))}
            return {'due': it}
    return {}


def mark(date, slot, message_id):
    pos = load(POSTED, {'items': []})
    pos.setdefault('items', [])
    if any(p.get('date') == date and p.get('slot') == slot for p in pos['items']):
        print('مسجل بالفعل: %s/%s' % (date, slot))
        return 0
    pos['items'].append({'date': date, 'slot': slot, 'message_id': message_id,
                         'posted_at': now_cairo().isoformat(timespec='seconds')})
    json.dump(pos, open(POSTED, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('اتسجل: %s/%s · %s' % (date, slot, message_id))
    return 0


def selftest():
    sch = {'items': [
        {'date': '2026-12-27', 'slot': 'am', 'at': '08:30', 'file': 'tools/video_queue.py', 'caption': 'tools/video_queue.py'},
        {'date': '2026-12-27', 'slot': 'pm', 'at': '20:30', 'file': 'tools/video_queue.py', 'caption': 'tools/video_queue.py'},
    ]}
    early = datetime.datetime(2026, 12, 27, 8, 0, tzinfo=TZ)
    after = datetime.datetime(2026, 12, 27, 8, 31, tzinfo=TZ)
    assert due(early, sch, {'items': []}) == {}, 'قبل الميعاد مفيش استحقاق'
    d1 = due(after, sch, {'items': []})
    assert d1.get('due', {}).get('slot') == 'am', 'المستحق هو الصبح'
    posted = {'items': [{'date': '2026-12-27', 'slot': 'am', 'message_id': '1'}]}
    d2 = due(after, sch, posted)
    assert d2 == {}, 'بعد ما اتنشر مايتنشرش تاني'
    missing = {'items': [{'date': '2026-12-27', 'slot': 'pm', 'at': '20:30',
                          'file': 'video/not-there.mp4', 'caption': 'video/not-there.txt'}]}
    d3 = due(datetime.datetime(2026, 12, 27, 21, 0, tzinfo=TZ), missing, posted)
    assert d3.get('error'), 'الملف الناقص لازم يطلع خطأ واضح'
    print('selftest OK — مفيش نشر قبل الميعاد، مفيش تكرار بعد النشر، والملف الناقص بيطلع خطأ')
    return 0


def main(argv):
    if '--selftest' in argv:
        return selftest()
    if '--mark' in argv:
        i = argv.index('--mark')
        return mark(argv[i + 1], argv[i + 2], argv[i + 3])
    res = due()
    print(json.dumps(res, ensure_ascii=False))
    return 1 if res.get('error') else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
