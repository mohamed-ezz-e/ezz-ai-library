#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""توحيد الأرقام الظاهرة للزائر على الهندية-العربية (١٢٣) زي /islamic.

قرار main ٢٩ ديسمبر: اللغة البصرية للموقع أرقام هندية-عربية. الملف ده بيحوّل
أي رقم لاتيني في **نص ظاهر** (مش جوه وسم ولا attribute ولا script/style) في
الصفحات المحددة، وبيسيب اللاتيني اللي لازم يفضل لاتيني:

  · أي توكن فيه حروف لاتينية (AI-211، v43، PWA، HTTP/2، ISO-8601)
  · روابط ومسارات ومعرّفات (بتكون جوه وسم أصلاً فمش بتتلمس)
  · النسب المئوية بتتحول عادي (٪٥٥)

    python3 tools/ar_digits.py [--check] [ملفات أو مجلدات...]

افتراضي: numbers.html و opps/*.html — النطاق اللي main حدده.
"""
import os
import re
import sys

AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
DEFAULT = ['numbers.html', 'about.html', 'laws/index.html'] + ['opps/' + f for f in
                              ('index.html', 'tracking.html', 'opportunity.html', 'finder.html',
                               'scholarships.html', 'courses.html', 'careers.html', 'technical.html',
                               'search.html', 'alerts.html', 'admin.html')]
SKIP_TAGS = re.compile(r'<(script|style)\b[^>]*>.*?</\1>', re.S | re.I)
TOKEN = re.compile(r'[A-Za-z0-9][A-Za-z0-9._/:%+-]*')
NUM = re.compile(r'\d+')


ENTITY = re.compile(r'&#(?:[0-9]+|x[0-9A-Fa-f]+);')


def arify_text(t):
    # كيانات HTML الرقمية (&#101;) مش أرقام للزائر: تحويلها بيكسرها وبيطلع نص
    # غريب أو عرض زايد (حصل ٢٩ ديسمبر على بريد about.html: &#١٠١;zz&#٤٦;...).
    keep = []
    def stash(m):
        keep.append(m.group(0))
        return '\x00%d\x00' % (len(keep) - 1)
    t = ENTITY.sub(stash, t)

    def rep(m):
        tok = m.group(0)
        if re.search(r'[A-Za-z]', tok):      # معرّف/كود/إصدار — يفضل لاتيني
            return tok
        return NUM.sub(lambda n: n.group(0).translate(AR), tok)
    t = TOKEN.sub(rep, t)
    return re.sub(r'\x00(\d+)\x00', lambda m: keep[int(m.group(1))], t)


LATIN_KEEP = re.compile(r'<(\w+)\b[^>]*\bdata-num\b[^>]*>.*?</\1>', re.S | re.I)


def process(html):
    # (٢ يناير ٢٠٢٧) أي عنصر عليه data-num بيفضل لاتيني: كروت الإحصائيات في
    # هيرو المكتبات بقت لاتينية بقرار محمد، والتحويل هنا كان بيرجّعها هندية.
    keep = []

    def stash(m):
        keep.append(m.group(0))
        return '\x00L%d\x00' % (len(keep) - 1)

    html = LATIN_KEEP.sub(stash, html)
    out, pos = [], 0
    for m in SKIP_TAGS.finditer(html):
        out.append(_text_and_tags(html[pos:m.start()]))
        out.append(m.group(0))
        pos = m.end()
    out.append(_text_and_tags(html[pos:]))
    res = ''.join(out)
    return re.sub(r'\x00L(\d+)\x00', lambda m: keep[int(m.group(1))], res)


def _text_and_tags(chunk):
    out, pos = [], 0
    for m in re.finditer(r'<[^>]+>', chunk, re.S):
        out.append(arify_text(chunk[pos:m.start()]))
        out.append(m.group(0))
        pos = m.end()
    out.append(arify_text(chunk[pos:]))
    return ''.join(out)


def latin_left(html):
    # عناصر data-num لاتينية بقرار — مش مخالفة (كروت إحصائيات المكتبات)
    html = LATIN_KEEP.sub(' ', html)
    plain = re.sub(r'<[^>]+>', ' ', SKIP_TAGS.sub(' ', html))
    # كيانات HTML (&#101;) بتتعرض حرف واحد للزائر، مش رقم — مش مخالفة.
    plain = re.sub(r'&#(?:[0-9]+|x[0-9A-Fa-f]+);', ' ', plain)
    left = []
    for m in TOKEN.finditer(plain):
        tok = m.group(0)
        if re.search(r'\d', tok) and not re.search(r'[A-Za-z]', tok):
            left.append(tok)
    return left


def main(argv):
    check = '--check' in argv
    args = [a for a in argv[1:] if not a.startswith('--')]
    files = []
    for a in args or DEFAULT:
        if os.path.isdir(a):
            files += [os.path.join(a, f) for f in sorted(os.listdir(a)) if f.endswith('.html')]
        elif os.path.exists(a):
            files.append(a)
    changed = 0
    bad = []
    for f in files:
        try:
            s = open(f, encoding='utf-8').read()
        except OSError:
            continue
        new = process(s)
        if check:
            # الفحص على الأصل مش على المحوَّل: ناقص كده كان بيعدّي دايمًا.
            left = latin_left(s)
            if left:
                bad.append((f, left[:6]))
            continue
        if new != s:
            open(f, 'w', encoding='utf-8').write(new)
            changed += 1
    if check:
        if bad:
            print('FAIL — أرقام لاتينية ظاهرة في %d صفحة:' % len(bad))
            for f, l in bad[:10]:
                print('  %s · %s' % (f, ' '.join(l)))
            return 1
        print('OK — مفيش أرقام لاتينية ظاهرة (%d صفحة)' % len(files))
        return 0
    print('ar_digits: %d صفحة اتغيرت من %d' % (changed, len(files)))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
