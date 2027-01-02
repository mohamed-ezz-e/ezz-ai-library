#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يشيل سجل من data/canonical.json بتعديل سطري — من غير إعادة كتابة الملف.

ليه أداة مش تعديل بالإيد: `canonical.json` بيتكتب بتنسيق ثابت (سطر لكل مفتاح)،
وأي `json.dump` بيعيد تنسيق ٩١ ألف سطر — وده يكسر باتشات وكيل الكتالوج اللي
بتتطبق نصيًا. فالإزالة هنا على مستوى السطور: الكتلة بتتشال زي ما هي، وأي
إشارة للـeid في مصفوفات الترتيب بتتشال، و`counts` بيتنقص بالأرقام.

    python3 tools/remove_entry.py AI-0015            # يشيل (ويعمل نسخة .bak)
    python3 tools/remove_entry.py AI-0015 --check    # يقول إيه اللي هيتشال، بلا كتابة
    python3 tools/remove_entry.py AI-0015 --restore  # يرجّع من .bak
"""
import json
import os
import re
import shutil
import sys

CANON = 'data/canonical.json'
BAK = CANON + '.bak'


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    eid = argv[1]
    check = '--check' in argv
    restore = '--restore' in argv
    if restore:
        if not os.path.exists(BAK):
            print('FAIL: مفيش نسخة احتياطية %s' % BAK)
            return 1
        shutil.copy(BAK, CANON)
        print('OK: رجع من %s' % BAK)
        return 0

    lines = open(CANON, encoding='utf-8').read().split('\n')
    eid_line = re.compile(r'^\s*"eid": "%s",\s*$' % re.escape(eid))
    hits = [i for i, l in enumerate(lines) if eid_line.match(l)]
    if not hits:
        print('FAIL: %s مش موجود في %s' % (eid, CANON))
        return 1
    if len(hits) > 1:
        print('FAIL: %s متكرر %d مرة — مش هلمس حاجة' % (eid, len(hits)))
        return 1
    i = hits[0]
    start = i
    while start > 0 and lines[start].strip() not in ('{',):
        start -= 1
    # الكتلة فيها كائنات متداخلة (views.catalog · views.library)، فأول سطر
    # بيتقفل بـ`},` جوّه الكتلة مش نهايتها. بنعدّ الأقواس من سطر البداية لحد
    # ما العمق يرجع صفر — ده آخر سطر في السجل.
    depth = 0
    end = start
    while end < len(lines):
        depth += lines[end].count('{') - lines[end].count('}')
        if depth <= 0 and end > start:
            break
        end += 1
    block = lines[start:end + 1]
    had_library = '"library"' in '\n'.join(block)

    ref = re.compile(r'^\s*"%s",?\s*$' % re.escape(eid))
    refs = [j for j, l in enumerate(lines) if ref.match(l) and not (start <= j <= end)]

    removed = block + [lines[j] for j in refs]
    keep = [l for j, l in enumerate(lines) if j not in set(range(start, end + 1)) | set(refs)]
    txt = '\n'.join(keep)

    # counts
    try:
        before = json.loads('\n'.join(lines))
        counts = before['counts']
    except Exception as e:
        print('FAIL: الملف الأصلي مش JSON سليم (%s) — وقفت' % e)
        return 1
    c_entries = counts.get('entries', 0) - 1
    c_cat = counts.get('catalog_records', 0) - 1
    c_lib = counts.get('library_records', 0) - (1 if had_library else 0)
    for key, val in (('entries', c_entries), ('catalog_records', c_cat), ('library_records', c_lib)):
        txt = re.sub(r'("%s":\s*)%d' % (key, counts.get(key, 0)), r'\g<1>%d' % val, txt, count=1)

    # لو الإشارة كانت آخر عنصر في مصفوفة، الفاصلة اللي قبلها بتبقى زايدة
    # (JSON مابيقبلش فاصلة قبل ] أو }). بنشيلها — في JSON السليم الفاصلة دي
    # غلط دايمًا، فالتنضيف آمن.
    txt = re.sub(r',(\s*[\]\}])', r'\1', txt)
    try:
        after = json.loads(txt)
    except Exception as e:
        print('FAIL: الناتج مش JSON سليم (%s) — وقفت، الملف زي ما هو' % e)
        return 1
    if any(e.get('eid') == eid for e in after['entries']):
        print('FAIL: السجل لسه موجود بعد الإزالة — وقفت')
        return 1
    leftovers = txt.count('"%s"' % eid)
    print('%s: كتلة %d سطر · إشارات ترتيب %d · entries %d→%d · catalog %d→%d · library %d→%d · إشارات باقية %d'
          % (eid, len(block), len(refs), counts.get('entries'), c_entries,
             counts.get('catalog_records'), c_cat, counts.get('library_records'), c_lib, leftovers))
    if check:
        print('(فحص فقط — مفيش كتابة)')
        return 0
    shutil.copy(CANON, BAK)
    open(CANON, 'w', encoding='utf-8').write(txt)
    print('OK: اتشال. نسخة احتياطية: %s — للرجوع: --restore' % BAK)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
