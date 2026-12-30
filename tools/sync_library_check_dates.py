#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يحدّث سطر «آخر فحص للروابط» في data/library_shell.json من الداتا نفسها.

المشكلة (٣٠ ديسمبر ٢٠٢٦): التاريخ كان مكتوب بالإيد في ملاحظة كل مكتبة، فبيقادم
بصمت. `/life` كانت بتطبع «٢٥ ديسمبر» و`data/life_services.json` بيقول
`checked: 2026-12-29`، والـ١٢ مكتبة الجذر كانت بتطبع «٢٧ ديسمبر» والكاتالوج
بيقول ٢٩. الزائر بيشوف رقم أقدم من الحقيقة، وده بيضعّف أوضح نقطة في الصفحة.

القاعدة: لكل مكتبة تاريخ واحد محسوب من مصدرها، والدالة على **مجموعة محددة**
(`max` على تواريخ محددة)، مش على ترتيب وصول أو أول عنصر يكسب:

  - الـ١٣ مكتبة اللي في الكاتالوج → `max(views.catalog.checked)` لسجلاتها في
    data/canonical.json (المكتبة = `views.library.s`).
  - life → `max(checked, verified)` من data/life_services.json.
  - islamic → `max(checked)` على مصادر data/islamic_sources.json.
  - laws → مصدرها مولّد برّه الريبو (laws_normalize)؛ تتساب زي ما هي ومتطبع.

  python3 tools/sync_library_check_dates.py            # يطبّق
  python3 tools/sync_library_check_dates.py --check    # يفشل لو فيه فرق
"""
import json
import os
import re
import sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHELL = 'data/library_shell.json'
MONTHS_AR = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو',
             'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']


def iso(v):
    """يقبل '2026-12-29' أو '2026-12-29T...' ويرجّع date أو None."""
    if not v:
        return None
    m = re.match(r'(\d{4})-(\d{2})-(\d{2})', str(v))
    if not m:
        return None
    try:
        return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None


def newest(values):
    ds = [d for d in (iso(v) for v in values) if d]
    return max(ds) if ds else None


def canonical_dates():
    c = json.load(open(os.path.join(ROOT, 'data/canonical.json'), encoding='utf-8'))
    per = {}
    for e in c.get('entries') or []:
        v = e.get('views') or {}
        lib = (v.get('library') or {}).get('s') if isinstance(v.get('library'), dict) else None
        ch = (v.get('catalog') or {}).get('checked')
        if lib and ch:
            per.setdefault(lib, []).append(ch)
    return {k: newest(v) for k, v in per.items()}


def life_date():
    d = json.load(open(os.path.join(ROOT, 'data/life_services.json'), encoding='utf-8'))
    vals = [d.get('checked')]
    for s in d.get('services') or []:
        vals.append(s.get('verified'))
    return newest(vals)


def islamic_date():
    d = json.load(open(os.path.join(ROOT, 'data/islamic_sources.json'), encoding='utf-8'))
    vals = [d.get('checked')]
    for sub in d.get('subsections') or []:
        for s in sub.get('sources') or []:
            vals.append(s.get('checked'))
    return newest(vals)


def note_for(d):
    return 'آخر فحص للروابط: %d %s %d' % (d.day, MONTHS_AR[d.month - 1], d.year)


def note_ar(d):
    """نفس السطر بأرقام هندية-عربية — ده اللي بيتكتب في الصفحة."""
    return ('آخر فحص للروابط: %d %s %d' % (d.day, MONTHS_AR[d.month - 1], d.year)
            ).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))


# السطر كما هو مكتوب في صفحة المكتبة (بالأرقام اللي هي عليها).
PAGE_NOTE = re.compile(r'آخر فحص للروابط: ?[0-9٠-٩]{1,2} [^<]{3,20} ?[0-9٠-٩]{4}')


def main():
    check = '--check' in sys.argv
    path = os.path.join(ROOT, SHELL)
    txt = open(path, encoding='utf-8').read()
    data = json.loads(txt)
    canon = canonical_dates()
    special = {'life/index.html': life_date(), 'islamic/index.html': islamic_date()}
    changed, skipped = [], []
    for lib in data['libraries']:
        p = lib['path']
        if p == 'opps/index.html':
            continue
        if p in special:
            d = special[p]
        else:
            slug = p.split('/')[0].replace('.html', '')
            d = canon.get(slug)
        if not d:
            skipped.append(p)
            continue
        note = note_for(d)
        if (lib.get('note') or '') == note:
            continue
        i = txt.find('"path": "%s"' % p)
        if i < 0:
            continue
        m = re.compile(r'"note":\s*"(?:[^"\\]|\\.)*"').search(txt, i)
        if not m:
            continue
        txt = txt[:m.start()] + '"note": %s' % json.dumps(note, ensure_ascii=False) + txt[m.end():]
        changed.append('%s → %s' % (p, note))
    # الصفحات: lit/index.html مستثناة من unify_library_shell (skip_shell)، فسطرها
    # ما بيتحدّثش من الهيرو الموحّد. بنكتب السطر في كل صفحة مكتبة من نفس المصدر،
    # فالرقم الظاهر للزائر ما بيقادمش حتى لو الصفحة ليها هيدرها الخاص.
    for lib in data['libraries']:
        fp = lib['path']
        if fp not in special and not canon.get(fp.split('/')[0].replace('.html', '')):
            continue
        d = special.get(fp) or canon.get(fp.split('/')[0].replace('.html', ''))
        if not d:
            continue
        page = os.path.join(ROOT, fp)
        if not os.path.exists(page):
            continue
        src = open(page, encoding='utf-8').read()
        want = note_ar(d)
        got = PAGE_NOTE.search(src)
        if not got or got.group(0) == want:
            continue
        changed.append('%s (الصفحة) → %s' % (fp, want))
        if not check:
            open(page, 'w', encoding='utf-8').write(PAGE_NOTE.sub(want, src, count=1))

    for s in skipped:
        print('  - %-22s (مفيش مصدر تاريخ — متسابة زي ما هي)' % s)
    if not changed:
        print('OK: كل تواريخ الفحص مطابقة للداتا')
        return 0
    if check:
        print('FAIL: %d مكتبة تاريخها مش من الداتا:' % len(changed))
        for c in changed:
            print('  ' + c)
        return 1
    open(path, 'w', encoding='utf-8').write(txt)
    json.loads(txt)  # تأكيد إن الملف لسه JSON سليم
    print('حُدِّث %d مكتبة:' % len(changed))
    for c in changed:
        print('  ' + c)
    return 0


if __name__ == '__main__':
    sys.exit(main())
