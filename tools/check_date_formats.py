#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة صيغة التاريخ: أي تاريخ ظاهر للزائر لازم يكون بصيغة الموقع.

  python3 tools/check_date_formats.py .           # فحص (FAIL لو فيه مخالفة)
  python3 tools/check_date_formats.py . --report  # سرد بلا فشل

الصيغة المعتمدة واحدة: **٢٨ ديسمبر ٢٠٢٦** (أرقام عربية + شهر عربي + سنة).

السبب (٢٨ ديسمبر ٢٠٢٦): صفحة «الكتب المجانية» الجديدة طلعت بتاريخ خام
«28-12-2026» — صيغة خامسة بعد ما نضّفنا الأربعة القديمة. المشكلة مش الشكل:
كل صفحة جديدة بتخترع صيغتها، والاتساق بيتكسر بصمت ومحدش بياخد باله.

الصيغ الممنوعة في **النص الظاهر**: 2026-12-28 · 28-12-2026 · 2026/12/28 ·
28/12/2026 · Dec 28, 2026.

مش بنلمس الـattributes: datetime="…" وcontent="…" وJSON-LD لازم يفضلوا ISO
عشان الماكينات — بنفحص النص الظاهر بس.
"""
import json
import os
import re
import sys

BASELINE = 'data/date_format_baseline.json'

SKIP_DIRS = {'.git', 'node_modules', 'pagefind', 'tools', 'img', 'fonts', 'data'}
RAW = [
    (re.compile(r'\b20\d{2}-\d{1,2}-\d{1,2}\b'), 'YYYY-MM-DD'),
    (re.compile(r'\b\d{1,2}-\d{1,2}-20\d{2}\b'), 'DD-MM-YYYY'),
    (re.compile(r'\b20\d{2}/\d{1,2}/\d{1,2}\b'), 'YYYY/MM/DD'),
    (re.compile(r'\b\d{1,2}/\d{1,2}/20\d{2}\b'), 'DD/MM/YYYY'),
    # أرقام عربية: نفس الأشكال الخام — البوابة ماكانتش بتشوفها
    (re.compile(r'[٠-٩]{4}-[٠-٩]{1,2}-[٠-٩]{1,2}'), 'YYYY-MM-DD (أرقام عربية)'),
    (re.compile(r'[٠-٩]{1,2}-[٠-٩]{1,2}-[٠-٩]{4}'), 'DD-MM-YYYY (أرقام عربية)'),
    (re.compile(r'[٠-٩]{4}/[٠-٩]{1,2}/[٠-٩]{1,2}'), 'YYYY/MM/DD (أرقام عربية)'),
    (re.compile(r'[٠-٩]{1,2}/[٠-٩]{1,2}/[٠-٩]{4}'), 'DD/MM/YYYY (أرقام عربية)'),
    (re.compile(r'\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{1,2},\s*20\d{2}\b'),
     'Mon DD, YYYY'),
    # «28 ديسمبر 2026» — شهر عربي وأرقام لاتينية: مش الصيغة المعتمدة

]
TAG = re.compile(r'<[^>]+>')

# (٢ يناير ٢٠٢٧، main) استثناء ضيّق: الاقتباس الحرفي في بلوك «من المصدر» على
# صفحة السجل هو نص المصدر مش نصنا، فتاريخه مايتغيّرش ولا يتصلّح. الاستثناء
# على `blockquote` **جوه `section.from-src` في صفحات /r/ بس** — أي blockquote
# تاني أو أي تاريخ خام في نصنا بيفضل FAIL زي ما هو.
SRC_SECTION = re.compile(r'<section class="from-src".*?</section>', re.S)
SRC_QUOTE = re.compile(r'<blockquote>.*?</blockquote>', re.S)


def strip_source_quotes(html):
    def _sec(m):
        return SRC_QUOTE.sub('<blockquote></blockquote>', m.group(0))
    return SRC_SECTION.sub(_sec, html)
# محتوى مش ظاهر للزائر: سكربتات وأنماط
HIDDEN = re.compile(r'<(script|style)\b[^>]*>.*?</\1>', re.S | re.I)


def visible(html):
    html = HIDDEN.sub(' ', html)
    return TAG.sub(' ', html)


def load_baseline(root):
    try:
        d = json.load(open(os.path.join(root, BASELINE), encoding='utf-8'))
        return set(d.get('pages') or [])
    except (OSError, ValueError):
        return set()


QUOTED = 'كما ورد في الأصل'
_MONTHS = r'(يناير|فبراير|مارس|أبريل|ابريل|مايو|يونيو|يوليو|أغسطس|اغسطس|سبتمبر|أكتوبر|اكتوبر|نوفمبر|ديسمبر)'
_SEP = r'[\s\u200e\u200f\u00a0]+'
# لاتيني
LAT_MONTH = re.compile(r'\b\d{1,2}' + _SEP + _MONTHS + _SEP + r'20\d{2}\b')
# أرقام عربية — البوابة كانت عميا عليها، فكانت بتقول OK وهي مش شايفة
AR_MONTH = re.compile(r'[٠-٩]{1,2}' + _SEP + _MONTHS + _SEP + r'(?:٢٠[٠-٩]{2}|20\d{2})')
THIS_YEAR = 2026


def plausible(raw):
    """السنة لازم تكون معقولة. «2039-87-4» رقم تسجيل كيماوي (CAS) مش تاريخ،
    و«2039» مستحيل يبقى سنة نشر — فبنستبعد أي مرشح سنته بره ١٩٠٠..السنة الحالية."""
    years = [int(y) for y in re.findall(r'\b(\d{4})\b', raw)]
    return all(1900 <= y <= THIS_YEAR for y in years)


def annotated(txt, end):
    """تاريخ مقتبس من نص قانوني منقول: مسموح بصيغته الأصلية لو جنبه
    «(كما ورد في الأصل)» — القرار: التاريخ مايتغيّرش، والتسمية هي اللي تحمي القارئ."""
    return QUOTED in txt[end:end + 80]


AR2LAT = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')


def first_bad(txt):
    # الأنماط كانت لاتينية بس، فأي تاريخ «٢٠٢٦-١٢-٢٠» كان بيعدّي والبواية تقول OK.
    # «28 ديسمبر 2026» بأرقام لاتينية = مخالفة؛ «٢٨ ديسمبر ٢٠٢٦» = الصيغة المعتمدة
    for m in LAT_MONTH.finditer(txt):
        if not annotated(txt, m.end()):
            return 'WARN:DD month YYYY', m.group(0)
    txt = txt.translate(AR2LAT)
    for rx, name in RAW:
        for m in rx.finditer(txt):
            if not plausible(m.group(0)):
                continue
            if annotated(txt, m.end()):
                continue
            return name, m.group(0)
    return None


def live(url, cb=True):
    """فحص صفحة على اللايف — بهيدر no-cache وcache-buster إجباريًا.

    السبب (٢٩ ديسمبر ٢٠٢٦): أي فحص بيقرأ اللايف من غير الهيدر ده بيقيس نسخة
    الكاش، فبيطلع «صفر» في مرة و«٥٣» في مرة تانية على نفس الصفحة. الفحص مش
    حجّة إلا لو قرأ نفس اللي الزائر بيشوفه الآن.
    """
    import random
    import urllib.request
    full = url
    if cb:
        full = url + ('&' if '?' in url else '?') + 'cb=%d' % random.randrange(10 ** 9)
    req = urllib.request.Request(full, headers={
        'Cache-Control': 'no-cache', 'Pragma': 'no-cache',
        'User-Agent': 'ezz-date-gate/1.0'})
    with urllib.request.urlopen(req, timeout=30) as r:
        body = r.read().decode('utf-8', 'ignore')
    txt = visible(body)
    hit = first_bad(txt)
    print('live: %s (%d حرف ظاهر)' % (full, len(txt)))
    if hit:
        print('FAIL %s — مثال: %s' % (hit[0], hit[1]))
        return 1
    print('OK: مفيش تاريخ بصيغة ممنوعة في النص الظاهر')
    return 0


def main(root, argv):
    if '--live' in argv:
        i = argv.index('--live')
        if i + 1 >= len(argv):
            print('استخدم: --live <url>')
            return 1
        return live(argv[i + 1])
    report = '--report' in argv
    freeze = '--freeze' in argv
    baseline = load_baseline(root)
    fails, known, warns = [], [], []
    scanned = 0
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            if not f.endswith('.html'):
                continue
            p = os.path.join(base, f)
            rel = os.path.relpath(p, root).replace(os.sep, '/')
            try:
                _html = open(p, encoding='utf-8', errors='ignore').read()
                if rel.startswith('r/'):
                    _html = strip_source_quotes(_html)
                txt = visible(_html)
            except OSError:
                continue
            scanned += 1
            hit = first_bad(txt)
            if hit:
                kind, sample = hit
                line = '%s: تاريخ بصيغة %s — «%s»' % (rel, kind.replace('WARN:', ''), sample)
                if kind.startswith('WARN:'):
                    warns.append(line)
                else:
                    (known if rel in baseline else fails).append(line)
    print('اتفحص %d صفحة HTML' % scanned)
    if freeze:
        pages = sorted(set(l.split(':')[0] for l in fails))
        json.dump({'note': 'صفحات فيها تاريخ بصيغة خام — قائمة مجمّدة، لازم تنزل. '
                           'أي صفحة جديدة بصيغة خام = FAIL.',
                   'frozen_at': '2026-12-28', 'count': len(pages), 'pages': pages},
                  open(os.path.join(root, BASELINE), 'w', encoding='utf-8'),
                  ensure_ascii=False, indent=1)
        print('اتجمّد %d صفحة في %s' % (len(pages), BASELINE))
        return 0
    if known:
        print('  (قائمة مجمّدة: %d صفحة قديمة — الرقم لازم ينزل)' % len(known))
    if fails:
        print('FAIL — %d صفحة **جديدة** فيها تاريخ بصيغة خام (المعتمد: ٢٨ ديسمبر ٢٠٢٦):' % len(fails))
        for f in fails[:30]:
            print('  ' + f)
        if len(fails) > 30:
            print('  ... و%d كمان' % (len(fails) - 30))
        return 1
    if warns:
        print('WARN — %d صفحة فيها أرقام لاتينية جوه تاريخ عربي (بتتسجل، مبتوقفش النشر)' % len(warns))
    if not report:
        print('OK: مفيش تاريخ ISO خام ظاهر للزائر')
    return 0


if __name__ == '__main__':
    root = [a for a in sys.argv[1:] if not a.startswith('--')]
    sys.exit(main(root[0] if root else '.', sys.argv))
