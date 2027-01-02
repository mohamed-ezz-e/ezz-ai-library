#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fail when a post caption quotes a number that the data does not hold.

Every figure a caption carries has to come from data/stats.json (or the section
counts behind it), never from the moment the slot was written. The captions are
published on a public Facebook page, so a stale number is a public claim.

    python3 tools/check_caption_numbers.py           # exit 1 on any mismatch
    python3 tools/check_caption_numbers.py --verbose # also list numbers it did not judge
"""
import glob
import os
import json
import re
import sys
from datetime import datetime, timezone

ROOT = __file__.rsplit('/tools/', 1)[0]
AR = '٠١٢٣٤٥٦٧٨٩'


APPROVED_LINE = re.compile(
    r'المكتبة:\s*أكثر من\s*([0-9٠-٩,،]+)\s*سجل في الفهرس الشامل\s*·\s*'
    r'(?P<sec_floor>أكثر من\s*)?([0-9٠-٩]+)\s*قسمًا\s*·\s*'
    r'(?P<res_floor>أكثر من\s*)?([0-9٠-٩]+)\s*موردًا في المكتبة الرئيسية\.?')
AR2EN = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')


def ar2int(tok):
    return int(''.join(str(AR.index(c)) if c in AR else c for c in tok))


def load(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def section_counts():
    res = load(ROOT + '/resources.json')['resources']
    out = {}
    for r in res:
        sid = r.get('s')
        if sid:
            out[sid] = out.get(sid, 0) + 1
    return out


def section_subs():
    """How many sub-sections each library page shows."""
    out = {}
    for sec in load(ROOT + '/resources.json')['sections']:
        sid, sub = sec.get('id'), sec.get('subs')
        if not sid:
            continue
        if isinstance(sub, int):
            out[sid] = sub
        elif isinstance(sub, list):
            out[sid] = len(sub)
    # two libraries keep their own data file instead of resources.json
    # صفحة الفهرس الشامل: الكابشن بيقول «٢٦ قسمًا» يعني أقسام الفهرس نفسها.
    try:
        out['catalog'] = len(load(ROOT + '/catalog/data/catalog.json')['sections'])
    except (OSError, KeyError, TypeError):
        pass
    for path, sid in (('/data/life_services.json', 'life'),
                      ('/data/islamic_sources.json', 'islamic')):
        try:
            d = load(ROOT + path)
        except OSError:
            continue
        if sid not in out and isinstance(d.get('subsections'), list):
            out[sid] = len(d['subsections'])
    return out


def section_name(slug):
    for sec in load(ROOT + '/resources.json')['sections']:
        if sec.get('id') == slug:
            return sec.get('title', slug)
    return slug


def changelog_counts():
    """عدد الإضافات لكل يوم من data/changelog.json (مصدر كابشن «إضافات أمس»)."""
    try:
        d = load(ROOT + '/data/changelog.json')
    except OSError:
        return {}
    days = d if isinstance(d, list) else (d.get('days') or d.get('entries') or [])
    out = {}
    for day in days:
        if isinstance(day, dict) and day.get('date'):
            out[day['date']] = day.get('count') or len(day.get('items') or [])
    return out


def opps_numbers():
    kinds = {}
    for path in sorted(glob.glob(ROOT + '/opps/assets/data/opps-*.json')):
        for o in load(path).get('opportunities', []):
            kinds[o.get('kind')] = kinds.get(o.get('kind'), 0) + 1
    return sum(kinds.values()), len(kinds)


NUM = r'([٠-٩]+|\d+)'



# أرقام كانت منشورة في كابشنات الفيديو والخلاصات اليدوية، وكلها بقت قديمة.
# البوابة دي بتشمل `video/*.txt` و`data/feed_manual.json` كمان، مش الكيو بس —
# لأن اللي بيتبعت على فيسبوك/تليجرام مش الكيو لوحده (main ٣١ ديسمبر ٢٠٢٦).
LEGACY = [
    '5,040', '646 مورد', '15 مكتبة', '126 تصنيف', '14 خدمة', '740 مورد',
]


def legacy_claims():
    """يرجّع [(ملف, عبارة)] لأي رقم قديم لسه مكتوب في نص بيتبعت."""
    hits = []
    paths = sorted(glob.glob(ROOT + '/video/*.txt'))
    paths.append(ROOT + '/data/feed_manual.json')
    paths.append(ROOT + '/post_queue.json')
    for path in paths:
        try:
            text = open(path, encoding='utf-8').read()
        except OSError:
            continue
        for needle in LEGACY:
            if needle in text:
                hits.append((os.path.basename(path), needle))
    return hits



def stale_counts():
    """أي «N قسمًا» أو «N سجل في الفهرس» مكتوب بالإيد في نص بينشر.

    (٢ يناير ٢٠٢٧، main) نصوص النشر كانت بتقول «٣٤ قسمًا» والداتا بتقول ٣٧،
    والرقم كان مكتوب في ملفات وصف الفيديو مش في مولّد. القاعدة: أي رقم من
    النوعين في نص بينشر لازم يساوي `stats.json` — وإلا البوابة تفشل.
    «أكثر من N» حد أدنى: لازم يكون أصغر من الحقيقي وقريب منه (مضاعف واحد).
    """
    cat = load(ROOT + '/data/stats.json')['catalog']
    bad = []
    paths = sorted(glob.glob(ROOT + '/video/*.txt'))
    paths += sorted(glob.glob(ROOT + '/*.txt'))
    # (٢ يناير ٢٠٢٧) الكيو وfeed_manual.json مش هنا: كابشناتهم فيها أرقام
    # **قسم واحد** («٦ أقسام» في مكتبة التصميم) مش إجمالي الفهرس، وفحصهم
    # بالقاعدة دي كان بيطلّع ٦ إنذارات كاذبة. الكيو ليه قواعده فوق
    # (APPROVED_LINE و«N مورد» بسياق القسم). هنا: نصوص النشر الحرة بس.
    seen = set()
    for path in paths:
        if path in seen or not os.path.isfile(path):
            continue
        seen.add(path)
        try:
            text = open(path, encoding='utf-8').read()
        except OSError:
            continue
        base = os.path.basename(path)
        # (٢ يناير ٢٠٢٧) الأرقام في ملفات الوصف كتير منها **لقسم واحد** مش
        # للفهرس كله (١٢٦ إنذار كاذب في أول تشغيل). بنقيس **سطر العنوان** بس:
        # سطر فيه «قسم» و«سجل» مع بعض — ده اللي بيقول رقم المكتبة الكلي.
        head = '\n'.join(l for l in text.splitlines()
                          if 'قسم' in l and 'سجل' in l)
        text = head
        for m in re.finditer(NUM + r'\s*قسم(?:ًا|ا)?', text):
            n = ar2int(m.group(1))
            floor = 'أكثر من' in text[max(0, m.start() - 12):m.start()]
            # «أكثر من N»: الحد الأدنى صح ما دام الرقم الحقيقي فوقه ومش
            # بعيد عنه بالضعف — الحد الأدنى القديم جدًا (١٠٠ مقابل ٣٧) فشل.
            ok = (n <= cat['sections'] <= n * 2) if floor else (n == cat['sections'])
            if not ok:
                bad.append((base, 'أقسام', m.group(1), cat['sections']))
        for m in re.finditer(NUM + r'\s*سجل\s*في\s*الفهرس', text):
            n = ar2int(m.group(1))
            floor = 'أكثر من' in text[max(0, m.start() - 12):m.start()]
            ok = (n <= cat['records'] <= n * 2) if floor else (n == cat['records'])
            if not ok:
                bad.append((base, 'سجل في الفهرس', m.group(1), cat['records']))
    return bad


def link_claims():
    """كل منشور لازم يودّي على صفحة محددة بلينك كامل — مش الرئيسية ومش بدون لينك.

    (٣١ ديسمبر ٢٠٢٦) ٩ من ٥٩ كابشن كانوا بدون أي لينك، و٣٠ كانوا بيودّوا على
    الرئيسية بس. الزائر اللي بيقرا بوست على القناة محتاج يوصل للصفحة اللي
    الكلام عنها في دوسة واحدة.
    """
    bad = []
    queue = load(ROOT + '/data/post_queue.json')
    for slot in queue['slots']:
        if slot.get('telegram_state') in ('published', 'missed'):
            continue
        # (١ يناير ٢٠٢٧) التهنئة منشور بلا صفحة يدعو لها: كابشنها نص محمد بالحرف
        # وبينتهي بالرئيسية. الوسم صريح (`greeting: true`) — القاعدة نفسها
        # مابتتوسّعش، والسلوت اللي مش موسوم بيتفحص زي ما هو.
        if slot.get('greeting'):
            continue
        text = slot.get('description') or ''
        m = re.search(r'https://ezz-library\.pages\.dev/([^\s)]+)', text)
        if not m or not m.group(1).strip('/'):
            bad.append((slot.get('slot', '?')[:16], 'بدون لينك صفحة'))
        elif m.group(1).endswith('.html'):
            bad.append((slot.get('slot', '?')[:16], 'لينك .html مش مسار نظيف'))
    return bad


def main():
    verbose = '--verbose' in sys.argv
    stats = load(ROOT + '/data/stats.json')
    lib = stats['libraries']
    counts = section_counts()
    subs = section_subs()
    # the islamic library counts its sources in its own file, not in resources.json
    try:
        counts.setdefault('islamic', load(ROOT + '/data/islamic_sources.json')['totals']['verified'])
    except (OSError, KeyError, TypeError):
        pass
    opps_total, opps_kinds = opps_numbers()
    queue = load(ROOT + '/data/post_queue.json')
    problems, unchecked, historical = [], [], []

    for slot in queue['slots']:
        sp = []
        text = slot.get('description') or ''
        if not text:
            continue
        title = slot.get('title', slot.get('guid', '?'))
        # the link ends in `<section>.html`; without stripping it the slug never
        # matched a section id and both tools silently judged nothing.
        slug = (slot.get('link') or '').rstrip('/').split('/')[-1].replace('.html', '')

        # (٢ يناير ٢٠٢٧، محمد) السطر المعتمد لأرقام المكتبة:
        # «المكتبة: أكثر من 1,400 سجل في الفهرس الشامل · 34 قسمًا · 787 موردًا
        # في المكتبة الرئيسية.» — جملة واحدة بأرقام من الداتا. البوابة بتفحصها
        # هي بنفسها (٣ أرقام)، وبتشيلها من النص قبل بقية القواعد عشان ما تتقراش
        # على قسم الكابشن (اللي هو ٣٤ قسمًا في الفهرس، مش في القسم اللي اللينك
        # بيودي له) ولا على إجمالي ١٧ مكتبة.
        main_lib = stats['library']
        cat = stats['catalog']
        for m in re.finditer(APPROVED_LINE, text):
            rec = int(m.group(1).replace(',', '').replace('،', '').translate(AR2EN))
            sec = int(m.group(3).translate(AR2EN))
            res = int(m.group(5).translate(AR2EN))
            # (٢ يناير ٢٠٢٧) «أكثر من» مسموحة على الأقسام والموارد كمان: الحد
            # لازم يكون أصغر من الرقم الحقيقي وقريب منه (مضاعف واحد قبله).
            if not (rec < cat['records'] <= rec + 99):
                sp.append((title, 'السطر المعتمد: سجل في الفهرس', m.group(1), cat['records']))
            if m.group('sec_floor'):
                if not (sec < cat['sections'] <= sec + 10):
                    sp.append((title, 'السطر المعتمد: أقسام (أكثر من)', m.group(3), cat['sections']))
            elif sec != cat['sections']:
                sp.append((title, 'السطر المعتمد: أقسام', m.group(3), cat['sections']))
            if m.group('res_floor'):
                if not (res < main_lib['resources'] <= res + 100):
                    sp.append((title, 'السطر المعتمد: المكتبة الرئيسية (أكثر من)', m.group(5), main_lib['resources']))
            elif res != main_lib['resources']:
                sp.append((title, 'السطر المعتمد: المكتبة الرئيسية', m.group(5), main_lib['resources']))
        text = APPROVED_LINE.sub('', text)

        # one pass over every «N مورد» claim: the library total, a section, or a
        # bare «✅ N مورد.» line. A claim the tool cannot judge is a failure, not a
        # silent pass - a number that reaches a public post must be measured.
        # «إضافات أمس (YYYY-MM-DD) — N مورد»: الرقم ده عدد إضافات اليوم، مش
        # إجمالي المكتبة (٣٠ ديسمبر ٢٠٢٦ — الكابشن اليومي كان بيفشل البوابة).
        add = re.search(r'إضافات أمس \((\d{4}-\d{2}-\d{2})\)\s*[—\-–]\s*' + NUM + r'\s*مورد', text)
        if add:
            day, num = add.group(1), add.group(2)
            want = changelog_counts().get(day)
            if want is None:
                sp.append((title, 'إضافات يوم %s مش في changelog' % day, num, '-'))
            elif ar2int(num) != want:
                sp.append((title, 'إضافات %s' % day, num, want))
        for m in re.finditer(NUM + r'\s*مورد(?:ًا)?(?: موثقًا)?', text):
            num = m.group(1)
            if 'إضافات أمس' in text[max(0, m.start() - 40):m.start()]:
                continue          # اتحسب في القاعدة اللي فوق
            tail = text[m.end():m.end() + 60]
            if re.match(r'\s*في\s*[٠-٩0-9]+\s*تصنيف', tail):
                # (٣٠ ديسمبر) الكابشن الإسلامي: «١٢٨ مورد في ٢٠ تصنيف». الرقم ده
                # خاص بالقسم اللي اللينك بيوّدي له، مش إجمالي المكتبة — البوابة
                # كانت بتحسبه على الإجمالي وتفشل كابشن صح.
                want = counts.get(slug)
                if want is None:
                    sp.append((title, 'قسم غير معروف للكابشن (%s)' % (slug or '؟'), num, '-'))
                else:
                    if ar2int(num) != want:
                        sp.append((title, 'مكتبة %s' % section_name(slug), num, want))
                    mm = re.match(r'\s*في\s*([٠-٩0-9]+)\s*تصنيف', tail)
                    if mm:
                        wsub = subs.get(slug)
                        if wsub is None:
                            sp.append((title, 'تصنيف (قسم غير معروف %s)' % (slug or '؟'), mm.group(1), '-'))
                        elif ar2int(mm.group(1)) != wsub:
                            sp.append((title, 'تصنيف في %s' % section_name(slug), mm.group(1), wsub))
            elif re.match(r'\s*المكتبة كلها', tail):
                if ar2int(num) != lib['resources']:
                    sp.append((title, 'المكتبة كلها', num, lib['resources']))
            elif re.match(r'\s*في مكتبة عز كلها', tail):
                if ar2int(num) != lib['resources']:
                    sp.append((title, 'مورد في المكتبة كلها', num, lib['resources']))
            elif re.match(r'\s*في مكتبة', tail):
                want = counts.get(slug)
                if want is None:
                    sp.append((title, 'قسم غير معروف للكابشن (%s)' % (slug or '؟'), num, '-'))
                elif ar2int(num) != want:
                    sp.append((title, 'مكتبة %s' % section_name(slug), num, want))
            else:
                if ar2int(num) != lib['resources']:
                    sp.append((title, 'مورد (بلا قسم)', num, lib['resources']))
        for m in re.finditer(NUM + r'\s*أنواع من الفرص', text):
            if ar2int(m.group(1)) != opps_kinds:
                sp.append((title, 'أنواع الفرص', m.group(1), opps_kinds))
        # «N قسمًا» — the library page's own sub-sections. Judged against the
        # section the slot links to; a section we cannot resolve is a failure.
        for m in re.finditer(NUM + r'\s*قسم(?:ًا|ا)?\b', text):
            want = subs.get(slug)
            if want is None:
                sp.append((title, 'قسمًا (قسم غير معروف %s)' % (slug or '؟'), m.group(1), '-'))
            elif ar2int(m.group(1)) != want:
                sp.append((title, 'قسمًا في %s' % section_name(slug), m.group(1), want))
        # «N مصدرًا» — same idea, against that section's own resource count.
        for m in re.finditer(NUM + r'\s*مصدر(?:ًا|ا)?\b', text):
            want = counts.get(slug)
            if want is None:
                sp.append((title, 'مصدرًا (قسم غير معروف %s)' % (slug or '؟'), m.group(1), '-'))
            elif ar2int(m.group(1)) != want:
                sp.append((title, 'مصدرًا في %s' % section_name(slug), m.group(1), want))
        for m in re.finditer(NUM + r'\s*فرصة موثقة', text):
            if ar2int(m.group(1)) != opps_total:
                sp.append((title, 'فرصة موثقة', m.group(1), opps_total))

        # a published caption was right on its day: the data grows afterwards.
        # A mismatch on a published slot is history (reported), not a failure,
        # as long as the caption carries the date its figures belong to.
        try:
            slot_dt = datetime.fromisoformat(slot.get('slot', ''))
        except (TypeError, ValueError):
            slot_dt = None
        is_past = bool(slot_dt and slot_dt < datetime.now(timezone.utc))
        if is_past and "أرقام المكتبة بتاريخ" in text:
            historical.extend(sp)
        else:
            problems.extend(sp)

    # the site shows one "verified" number: the sum of the section numbers, which
    # counts the legal-library full texts. canonical.json's tier tally is a subset
    # (verified only) and must never be quoted to a visitor.
    cat = load(ROOT + '/catalog/data/catalog.json')
    sec_sum = sum(sec['verified'] for sec in cat['sections'])
    if sec_sum != stats['catalog']['verified']:
        problems.append(('الموقع', 'متحقق: مجموع الأقسام مقابل stats.json',
                         sec_sum, stats['catalog']['verified']))
    if cat['meta'].get('verified') != stats['catalog']['verified']:
        problems.append(('الموقع', 'meta.verified مقابل stats.json',
                         cat['meta'].get('verified'), stats['catalog']['verified']))

    if verbose and unchecked:
        print('numbers not judged (no data behind them):')
        for t, frag in unchecked[:10]:
            print('  %s → %s' % (t, frag))
    # a number without its date lies on its own after a week: every caption
    # that states a figure must say which day the figures belong to.
    CLAIM = re.compile(r'[٠-٩0-9]+\s*(?:مورد|مصدر|تصنيف|قسم|مكتبة|فرصة|خدمة)')
    for slot in queue['slots']:
        text = slot.get('description') or ''
        if CLAIM.search(text) and 'أرقام المكتبة بتاريخ' not in text:
            problems.append((slot.get('title', '?'), 'كابشن فيه رقم بلا تاريخ', '-', 'أرقام المكتبة بتاريخ …'))

    captions = [s for s in queue['slots'] if s.get('description')]
    if not captions:
        print('FAIL: مفيش كابشنات في الكيو — الفحص ماقاسش ولا رقم.', file=sys.stderr)
        return 1
    if problems:
        print('FAIL %d caption number(s) disagree with the data:' % len(problems), file=sys.stderr)
        for t, what, got, want in problems[:15]:
            print('  %s · %s: الكابشن %s والبيانات %s' % (t, what, got, want), file=sys.stderr)
        return 1
    if historical:
        print('تاريخ: %d رقم في كابشنات منشورة مش مطابق لبيانات النهاردة (صح وقتها — الكابشن بيحمل تاريخه):'
              % len(historical))
        for t, what, got, want in historical[:5]:
            print('  %s · %s: كان %s والنهاردة %s' % (t, what, got, want))
    links = link_claims()
    if links:
        print('FAIL: %d منشور مش بيودّي على صفحة محددة:' % len(links))
        for a, b in links[:6]:
            print('  %s: %s' % (a, b))
        return 1
    legacy = legacy_claims()
    if legacy:
        print('FAIL: %d رقم قديم لسه في نصوص بتتبعت:' % len(legacy))
        for f, n in legacy[:8]:
            print('  %s: %s' % (f, n))
        return 1
    stale = stale_counts()
    if stale:
        print('FAIL: %d رقم أقسام/سجلات مكتوب بالإيد في نص بينشر ومختلف عن stats.json:'
              % len(stale), file=sys.stderr)
        for f, what, got, want in stale[:12]:
            print('  %s · %s: النص %s والبيانات %s' % (f, what, got, want), file=sys.stderr)
        return 1
    print('OK كل أرقام الكابشنات مطابقة للبيانات (%d كابشن)' %
          len([s for s in queue['slots'] if s.get('description')]))
    return 0


if __name__ == '__main__':
    sys.exit(main())
