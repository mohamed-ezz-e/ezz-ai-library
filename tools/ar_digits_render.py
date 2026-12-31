#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يحوّل الأرقام اللي الزائر بيشوفها لأرقام عربية-هندية — في مكان واحد، وقت البناء.

قرار main ٣١ ديسمبر: «تحويل واحد مركزي وقت الرندر، مش تحويل في مكانين». السبب:
التحويل كان في مولّد واحد (`unify_library_shell`) فطلع هيرو فيه رقم لاتيني ورقم
عربي في نفس السطر، وتليجرام وقف ٣ مرات على البوابة.

**اللي بيتحوّل:** النص الظاهر بين الوسوم — الأعداد والتواريخ والنسب.
**اللي ميتحوّلش (بيانات مش نص):** المعرّفات (`AI-0099` · `BOOK-136`) · الأسماء
اللي فيها أرقام ملزوقة بحروف (`mp3` · `GPT-4`) · أي حاجة جوه `<code>` ·
`<script>` · `<style>` · `<pre>` · القيم في الخصائص (`id` · `href` · `class`).

    python3 tools/ar_digits_render.py .            # حوّل كل صفحات HTML
    python3 tools/ar_digits_render.py . --check    # فشل لو فيه صفحة فيها رقم لاتيني ظاهر
"""
import io
import os
import re
import sys

AR = '٠١٢٣٤٥٦٧٨٩'
SKIP_TAGS = ('script', 'style', 'code', 'pre', 'kbd', 'samp', 'textarea')

# كتلة محتوى ما بين وسمين: بنقسّم الصفحة لوسوم ونصوص، وبنعدّل النصوص بس.
SPLIT = re.compile(r'(<[^>]+>)', re.S)
TEXT_TAIL = re.compile(r'>([^<]*)')
IDENT = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.-]*[A-Za-z0-9]')


def to_ar(digits):
    return ''.join(AR[int(c)] if c.isdigit() else c for c in digits)


def convert_text(text):
    """يحوّل الأرقام المستقلة بس. المعرّفات (حروف وأرقام ملزوقة) بتفضل زي ما هي."""
    out, i = [], 0
    for m in re.finditer(r'\d[\d,\.]*', text):
        start, end = m.span()
        before = text[start - 1] if start else ''
        after = text[end] if end < len(text) else ''
        token = m.group(0)
        # جوه كيان HTML (`&#101;` · `&#x66;`): ده مش نص ظاهر، ده ترميز حرف.
        # تحويله بيكسر الكيان ويطلع نص طويل مالوش مسافات (حصل مع إيميل
        # `&#101;zz...@gmail.com` وخلّى about.html فيها تمرير أفقي ١٢px).
        if start >= 2 and text[start - 2:start] == '&#':
            continue
        if start >= 1 and text[start - 1] == '&' and end < len(text) and text[end] == ';':
            continue
        # ملزوق بحرف **لاتيني** = معرّف أو اسم منتج (AI-0099 · GPT-4 · mp3).
        # الحرف العربي مش سبب تخطي: «29 مصدرًا» رقم ظاهر لازم يتحوّل.
        if re.match(r'[A-Za-z]', before or '') or re.match(r'[A-Za-z]', after or ''):
            continue
        # جوه معرّف فيه شرطة وحروف (BOOK-136) — الحرف قبل الشرطة مش ملزوق بالرقم
        if before in '-_' and start >= 2 and text[start - 2].isalpha():
            continue
        if after in '-_' and end + 1 < len(text) and text[end + 1].isdigit():
            # تاريخ 2026-12-31 بيتحوّل عادي؛ المعرّف بيتشال فوق
            pass
        out.append((start, end, to_ar(token)))
    if not out:
        return text
    res, last = [], 0
    for start, end, rep in out:
        res.append(text[last:start]); res.append(rep); last = end
    res.append(text[last:])
    return ''.join(res)


def convert_html(html):
    parts = SPLIT.split(html)
    out = []
    depth = 0
    skip = []
    for part in parts:
        if part.startswith('<'):
            tag = re.match(r'<\s*/?\s*([a-zA-Z0-9]+)', part)
            name = (tag.group(1).lower() if tag else '')
            if part.startswith('</'):
                if skip and name == skip[-1]:
                    skip.pop()
            elif name in SKIP_TAGS and not part.endswith('/>'):
                skip.append(name)
            out.append(part)
            continue
        out.append(part if skip else convert_text(part))
    return ''.join(out)


def pages(root):
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in ('.git', 'node_modules', 'pagefind', 'tools', '.github')]
        for f in files:
            if f.endswith('.html'):
                yield os.path.join(base, f)


def main(argv):
    root = '.'
    check = '--check' in argv
    changed, leftovers = [], []
    for p in pages(root):
        try:
            src = io.open(p, encoding='utf-8').read()
        except (OSError, UnicodeDecodeError):
            continue
        new = convert_html(src)
        if new != src:
            changed.append(p)
            if not check:
                io.open(p, 'w', encoding='utf-8').write(new)
        elif check:
            leftovers.append(p)
    if check:
        if changed:
            print('FAIL %d صفحة فيها أرقام لاتينية ظاهرة للزائر (أول 5: %s)' % (len(changed), changed[:5]))
            return 1
        print('PASS كل الأرقام الظاهرة عربية-هندية (%d صفحة)' % len(leftovers))
        return 0
    print('ar_digits: %d صفحة اتحوّلت' % len(changed))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
