#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة النص الظاهر: أي حاجة الزائر بيقراها لازم تيجي من المولّد الموحّد.

اتبنيت على مصفوفة اختبار مسؤول الجودة (٢٩ ديسمبر). بتفشل على:

  ١) تاريخ ISO لاتيني في نص ظاهر        <span>تحقق: 2026-12-20</span>
  ٢) تاريخ ISO بأرقام هندية-عربية        <span>آخر فحص ٢٠٢٦-١٢-٢٣</span>
  ٣) «الفهرس الموحد» (الصح «الشامل»)
  ٤) رقم لاتيني في نص ظاهر (زي ar_digits، بس على كل الصفحات)

وبتعدّي:
  · «آخر فحص ٢٠ ديسمبر ٢٠٢٦» — الصيغة المعتمدة
  · أي تاريخ جوه <meta> أو <script> أو JSON-LD — ده ماركب مش نص للزائر

    python3 tools/check_visible_text.py [--selftest] [ملفات...]
"""
import json
import os
import re
import sys

AR = '٠١٢٣٤٥٦٧٨٩'
D = r'[\d٠-٩]'
ISO = re.compile(r'(?<![\d٠-٩])(?:20\d{2}|٢٠\d{2})-(?:%s{1,2})-(?:%s{1,2})(?![\d٠-٩])' % (D, D))
TASHKEEL = re.compile(r'[\u064B-\u0652\u0670]')
BAD_WORD = re.compile(r'الفهرس\s+الموحّ?د')
LATIN_NUM = re.compile(r'(?<![A-Za-z٠-٩])[0-9]+(?:\.[0-9]+)?(?![A-Za-z])')
SKIP_BLOCK = re.compile(r'<(script|style)\b[^>]*>.*?</\1>', re.S | re.I)
TAG = re.compile(r'<[^>]+>', re.S)


def visible_segments(html):
    """يقطّع الصفحة لقطع نص ظاهر مع رقم السطر، ويتجاهل الوسوم والسكربتات."""
    out = []
    pos = 0
    for m in SKIP_BLOCK.finditer(html):
        out += _split_tags(html[pos:m.start()], html)
        pos = m.end()
    out += _split_tags(html[pos:], html)
    return out


def _split_tags(chunk, whole):
    out, pos = [], 0
    base = whole.find(chunk)
    for m in TAG.finditer(chunk):
        out.append((chunk[pos:m.start()], whole, base + pos))
        pos = m.end()
    out.append((chunk[pos:], whole, base + pos))
    return out


def lineno(text, idx):
    return text.count('\n', 0, idx) + 1


DIGIT_SCOPE = ['numbers.html', 'about.html'] + ['opps/' + f for f in (
    'index.html', 'tracking.html', 'opportunity.html', 'finder.html', 'scholarships.html',
    'courses.html', 'careers.html', 'technical.html', 'search.html', 'alerts.html', 'admin.html')]


def in_digit_scope(name):
    n = os.path.normpath(name).replace(os.sep, '/').lstrip('./')
    return n in DIGIT_SCOPE


def check_html(html, name='(inline)', digits=True):
    bad = []
    for seg, whole, off in visible_segments(html):
        # كيانات HTML (&#101;) حرف واحد عند الزائر، مش رقم ولا تاريخ.
        seg = re.sub(r'&#(?:[0-9]+|x[0-9A-Fa-f]+);', ' ', seg)
        if not seg.strip():
            continue
        flat = TASHKEEL.sub('', seg)
        for m in ISO.finditer(seg):
            # لازم يكون تاريخ فعلاً: شهر ١-١٢ ويوم ١-٣١. من غير كده «2039-87-4»
            # (رقم إصدار/ISBN في نص قانون) كان بيتقرا تاريخ وهو مش تاريخ.
            parts = re.split(r'[-]', m.group(0))
            try:
                mon = int(parts[1].translate(str.maketrans(AR, '0123456789')))
                day = int(parts[2].translate(str.maketrans(AR, '0123456789')))
            except (IndexError, ValueError):
                continue
            if not (1 <= mon <= 12 and 1 <= day <= 31):
                continue
            bad.append((name, lineno(whole, off + m.start()), 'تاريخ ISO ظاهر', m.group(0)))
        for m in BAD_WORD.finditer(flat):
            bad.append((name, lineno(whole, off + m.start()), '«الفهرس الموحد»', 'الشامل'))
        if digits:
            for m in LATIN_NUM.finditer(seg):
                bad.append((name, lineno(whole, off + m.start()), 'رقم لاتيني ظاهر', m.group(0)))
    return bad


CASES = [
    # (اسم الحالة, HTML, متوقع يفشل؟, الوسم اللي لازم يظهر)
    ('١ ISO لاتيني ظاهر', '<p><span>تحقق: 2026-12-20</span></p>', True, '2026-12-20'),
    ('٢ ISO هندي ظاهر', '<p><span>آخر فحص ٢٠٢٦-١٢-٢٣</span></p>', True, '٢٠٢٦-١٢-٢٣'),
    ('٣ الفهرس الموحد', '<p>العدد من الفهرس الموحد النهاردة</p>', True, 'الفهرس الموحد'),
    ('٤ صيغة معتمدة', '<p>آخر فحص ٢٠ ديسمبر ٢٠٢٦</p>', False, ''),
    ('٥ ماركب', ('<head><meta property="article:published_time" content="2026-12-20">'
                 '<script type="application/ld+json">{"datePublished":"2026-12-20"}</script>'
                 '<script>var d="2026-12-20";</script></head><p>نص سليم</p>'), False, ''),
    ('٥ب رقم لاتيني في ماركب', '<meta name="x" content="v2">', False, ''),
]


def selftest():
    ok = True
    for name, html, should_fail, tag in CASES:
        found = check_html(html, name)
        failed = bool(found)
        verdict = 'PASS' if failed == should_fail else 'FAIL'
        if verdict == 'FAIL':
            ok = False
        detail = ''
        if found:
            detail = ' · %s سطر %d: %s' % (found[0][2], found[0][1], found[0][3])
        print('%s — %s: المتوقع %s والنتيجة %s%s'
              % (verdict, name, 'فشل' if should_fail else 'تعدّي',
                 'فشل' if failed else 'تعدّي', detail))
        if should_fail and tag and not any(tag in f[3] or tag in f[2] for f in found):
            print('   FAIL — الوسم المتوقع «%s» مش في المخرجات' % tag)
            ok = False
    print('الخلاصة: %s' % ('كل الحالات الخمس زي المتوقع' if ok else 'فيه حالة مش مطابقة'))
    return 0 if ok else 1


def main(argv):
    if '--selftest' in argv:
        return selftest()
    roots = [a for a in argv[1:] if not a.startswith('--')] or ['.']
    files = []
    for r in roots:
        if os.path.isdir(r):
            for base, dirs, names in os.walk(r):
                # data/ مقصود: ملفات HTML تحت data/downloads بتترفع للموقع وبتتخدم للزائر،
                # فلو استثنيناها البوابة بتقول «سليم» وفيه صفحة منشورة مش مفحوصة.
                dirs[:] = [d for d in dirs if d not in ('.git', 'node_modules', 'pagefind', 'tools')]
                files += [os.path.join(base, n) for n in names if n.endswith('.html')]
        elif r.endswith('.html'):
            files.append(r)
    bad = []
    digits_all = '--digits-all' in argv
    for f in files:
        try:
            s = open(f, encoding='utf-8').read()
        except (OSError, UnicodeDecodeError):
            continue
        # الأرقام: كل الصفحات اللي المفروض تتكلم عربي-هندي (--digits-all يوسّعها
        # لكل الموقع). ISO و«الفهرس الموحد» على كل الصفحات دايمًا.
        bad += check_html(s, f, digits=digits_all or in_digit_scope(f))
    if bad:
        print('FAIL — %d مخالفة في %d صفحة (أول ٢٥):' % (len(bad), len({b[0] for b in bad})))
        for f, ln, kind, tok in bad[:25]:
            print('  %s:%d · %s · %s' % (f, ln, kind, tok))
        return 1
    print('OK — النص الظاهر سليم في %d صفحة (مفيش ISO، مفيش «الفهرس الموحد»، مفيش رقم لاتيني)' % len(files))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
