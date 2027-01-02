#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يولّد سلوت ٠٨:٠٠ بتاع النهاردة من إضافات أمس — أو مابيعملش سلوت خالص.

ليه الملف ده موجود (٢٨ ديسمبر ٢٠٢٦): سلوت ٠٨:٠٠ بيلخّص «إضافات أمس»، فأي حد
بيكتبه قبل يومه بيضطر يكتب كلام عام أو يخمّن. النتيجة إن الكيو كان دايمًا واقف
عند بكرة. الحل: السلوت ده بيتولّد الساعة ٧ الصبح يومه من data/changelog.json.

قواعد صارمة:
  · مفيش إضافات أمس → **مفيش سلوت**. صفحة بلا جديد مش عيب، بوست عام كل يوم عيب.
  · كل رقم من data/stats.json — مفيش رقم مكتوب بالإيد.
  · مابيلمسش سلوت موجود (نفس الـguid) — تشغيله كل شوية آمن.

    python3 tools/gen_daily_slot.py            # يضيف سلوت النهاردة لو فيه إضافات أمس
    python3 tools/gen_daily_slot.py --dry-run  # يطبع اللي هيعمله بس
    python3 tools/gen_daily_slot.py --date 2026-12-30   # لاختبار يوم معيّن
"""
import json
import os
import sys
from datetime import date, datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

CAIRO = timezone(timedelta(hours=2))
QUEUE = 'data/post_queue.json'
CHANGELOG = 'data/changelog.json'
STATS = 'data/stats.json'
DEFAULT_IMAGE = 'fb/cover-655-2026-12-21.jpg'

AR_MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو',
             'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')


def ar(n):
    return str(n).translate(AR)


def arg(flag, default=None):
    a = sys.argv[1:]
    if flag in a:
        i = a.index(flag)
        return a[i + 1] if i + 1 < len(a) else default
    return default


def load(p):
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def main():
    dry = '--dry-run' in sys.argv
    today_s = arg('--date') or datetime.now(CAIRO).date().isoformat()
    today = date.fromisoformat(today_s)
    yesterday = (today - timedelta(days=1)).isoformat()

    cl = load(CHANGELOG)
    days = cl['days'] if isinstance(cl, dict) else cl
    entry = next((d for d in days if d.get('date') == yesterday), None)
    items = (entry or {}).get('items') or []
    total = (entry or {}).get('count') or len(items)
    if not items:
        print('مفيش إضافات أمس (%s) — مفيش سلوت النهاردة.' % yesterday)
        return 0

    st = load(STATS)
    q = load(QUEUE)
    guid = 'ezz-0800-%s' % today_s
    if any(s.get('guid') == guid for s in q['slots']):
        print('السلوت موجود بالفعل (%s) — مفيش تغيير.' % guid)
        return 0

    # (١ يناير ٢٠٢٧) الكابشن كان بيودّي على الرئيسية، وبوابة check_caption_numbers
    # بترفض ده: «كل منشور لازم يودّي على صفحة محددة» — الزائر اللي بيقرا بوست عن
    # إضافات المكتبة محتاج يوصل للكتالوج في دوسة واحدة، مش للصفحة الرئيسية.
    # الكتالوج هو الصفحة اللي بتعرض الإضافات نفسها (وبيفلتر بالأحدث).
    shown = items[:3]
    lines = []
    for it in shown:
        name = (it.get('name') or '').strip()
        en = (it.get('en') or '').strip()
        lines.append('🔹 %s%s' % (name, (' — ' + en) if en else ''))

    lib = st['library']
    libs = st['libraries']
    d = date.fromisoformat(today_s)
    desc = (
        '🆕 إضافات جديدة في مكتبة عز\n\n'
        'إضافات أمس (%s) — %s مورد:\n\n%s\n\n'
        'المكتبة: أكثر من %s سجل في الفهرس الشامل · أكثر من %s قسمًا · أكثر من %s موردًا في المكتبة الرئيسية.\n'
        '🆓 مجانية بالكامل وبدون تسجيل.\n'
        'أرقام المكتبة بتاريخ %s %s %s\n\n'
        '🌐 https://ezz-library.pages.dev/catalog/\n\n'
        '#مكتبة_عز #إضافات_جديدة\n'
    ) % (yesterday, ar(total), '\n'.join(lines),
         ar(((st['catalog']['records'] - 1) // 100) * 100),
         ar(((st['catalog']['sections'] - 1) // 10) * 10),
         ar(((libs['resources'] - 1) // 100) * 100),
         ar(d.day), AR_MONTHS[d.month - 1], ar(d.year))

    slot = {
        'guid': guid,
        'slot': '%sT08:00:00+02:00' % today_s,
        'title': 'إضافات المكتبة — %s' % today_s,
        'link': 'https://ezz-library.pages.dev/catalog/',
        'image': DEFAULT_IMAGE,
        'description': desc,
        'state': 'pending',
    }
    if dry:
        print(json.dumps(slot, ensure_ascii=False, indent=1))
        return 0
    q['slots'].append(slot)
    q['slots'].sort(key=lambda s: s.get('slot') or '')
    with open(QUEUE, 'w', encoding='utf-8') as f:
        json.dump(q, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print('أُضيف سلوت %s بـ%s بندًا من إضافات %s.' % (guid, total, yesterday))
    return 0


if __name__ == '__main__':
    sys.exit(main())
