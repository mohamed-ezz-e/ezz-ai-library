#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يترجم أي تاريخ ظاهر باللاتيني في صفحات HTML لصيغة الموقع (أرقام عربية).

  python3 tools/localize_dates.py .          # يصلّح
  python3 tools/localize_dates.py . --check  # يفشل لو فيه تاريخ لاتيني ظاهر

السبب (٢٨ ديسمبر ٢٠٢٦): المولّدات (gen_islamic / gen_life / gen_lit /
gen_team_page) بتطبع الحقل زي ما هو في الداتا، والداتا بقت ISO لاتيني
(2026-12-18) بعد دفعة البيانات اليومية — فـ٤٠ صفحة رجعت لتاريخ لاتيني مع كل
chain، والبوابة check_date_formats.py كانت بتمسكها **بعد** ما المخرج يبوظ.

القاعدة: الداتا تفضل ISO (للماكينات)، والعرض يتترجم. الملف ده خطوة في
السلسلة بعد كل المولّدات، وقبل بوابة الصيغة — فمفيش مولّد جديد يقدر يفلت.

مش بنلمس: attributes (datetime=/content=) · <script> · <style> · JSON-LD ·
ولا نص جنبه «كما ورد في الأصل» (تاريخ مقتبس من نص قانوني بيفضل زي ما هو).
"""
import os
import re
import sys

AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو',
          'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']


def human(y, m, d):
    """2026-12-20 → «٢٠ ديسمبر ٢٠٢٦» — الصيغة المعتمدة الوحيدة للزائر."""
    return '%s %s %s' % (str(int(d)).translate(AR), MONTHS[int(m) - 1], str(int(y)).translate(AR))
ISO = re.compile(r'(?<![\d٠-٩])(20\d{2}|٢٠\d{2})-(\d{1,2}|[٠-٩]{1,2})-(\d{1,2}|[٠-٩]{1,2})(?![\d٠-٩])')
LAT = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
# «15 ديسمبر 2026» — الشكل صح والأرقام لاتينية: نحوّلها عربي
LATMON = re.compile(r'(?<![\d٠-٩])(\d{1,2})[\s\u200e\u200f\u00a0]+(يناير|فبراير|مارس|أبريل|ابريل|مايو|يونيو|يوليو|أغسطس|اغسطس|سبتمبر|أكتوبر|اكتوبر|نوفمبر|ديسمبر)[\s\u200e\u200f\u00a0]+(20\d{2})(?![\d])')
# «يناير 2025» — شهر وسنة بلا يوم (تواريخ إطلاق الخدمات في الكتالوج).
# كان بيفضل لاتيني في ٧ صفحات كتالوج مع كل chain (اتكشف ٢٩ ديسمبر).
MONYEAR = re.compile(r'(يناير|فبراير|مارس|أبريل|ابريل|مايو|يونيو|يوليو|أغسطس|اغسطس|سبتمبر|أكتوبر|اكتوبر|نوفمبر|ديسمبر)'
                     r'([\s\u200e\u200f\u00a0]+)(20\d{2})(?![\d٠-٩])')
# 1/5/2012 و 1-5-2012 (يوم/شهر/سنة) — تواريخ نشر قوانين
DMY = re.compile(r'(?<![\d٠-٩])(\d{1,2}|[٠-٩]{1,2})[/\-.](\d{1,2}|[٠-٩]{1,2})[/\-.](20\d{2}|٢٠\d{2})(?![\d٠-٩])')
SKIP_DIRS = {'.git', 'node_modules', 'pagefind', 'tools', 'img', 'fonts', 'data'}
HIDDEN = re.compile(r'<(script|style)\b[^>]*>.*?</\1>', re.S | re.I)
TAG = re.compile(r'<[^>]+>')
QUOTED = 'كما ورد في الأصل'


def translate_text(txt):
    if QUOTED in txt:
        return txt, 0
    n = 0

    def rep(m):
        nonlocal n
        # (١ يناير ٢٠٢٧) كان هنا سقف سنة مكتوب بالحرف: `1900 <= y <= 2026`.
        # أول يوم في ٢٠٢٧ كل تاريخ بقى 2027-01-01، فالسقف رفضه، فالتاريخ فضل
        # لاتيني في team.html، فـcheck_visible_text فشل، فـchain.py خرج ١،
        # فـ«Post queue» فشل في كل تشغيل من ٠٤:٢٢، فـaxe اتخطّى لأن شرطه
        # نجاح Post queue. سقف سنة ثابت في أداة نص متكرر = فشل مضمون في أول
        # يوم من السنة الجديدة. الفحص الصح هو صحة الشهر واليوم، مش السنة.
        y = m.group(1).translate(LAT)
        mo = int(m.group(2).translate(LAT))
        d = int(m.group(3).translate(LAT))
        if not (1900 <= int(y) <= 2999 and 1 <= mo <= 12 and 1 <= d <= 31):
            return m.group(0)
        n += 1
        return human(y, str(mo), str(d))

    txt, n = ISO.sub(rep, txt), n
    m = DMY.search(txt)
    if m:
        d = int(m.group(1).translate(LAT)); mo = int(m.group(2).translate(LAT)); y = m.group(3)
        if 1 <= d <= 31 and 1 <= mo <= 12:
            txt = txt[:m.start()] + human(y, str(mo), str(d)) + txt[m.end():]
            n += 1
    # العدّاد: قبل كده كان التحويل بيحصل والعدّاد بيفضل صفر، فالصفحة مش بتتكتب
    # أصلاً — يعني «15 ديسمبر 2026» كانت بتتحول في الذاكرة وتضيع (اتكشف ٢٩ ديسمبر
    # على ٧ صفحات كتالوج رجعت لاتيني مع كل chain).
    txt, k = LATMON.subn(lambda m: m.group(1).translate(AR) + ' ' + m.group(2) + ' ' + m.group(3).translate(AR), txt)
    n += k
    txt, k = MONYEAR.subn(lambda m: m.group(1) + m.group(2) + m.group(3).translate(AR), txt)
    n += k
    return txt, n


def process(html):
    """يشتغل على أجزاء النص الظاهر بس (بره الوسوم والسكربتات)."""
    total = 0
    out = []
    pos = 0
    # نقسّم لـ: وسم / سكربت / نص
    for m in re.finditer(r'<(script|style)\b[^>]*>.*?</\1>|<[^>]+>', html, re.S | re.I):
        chunk = html[pos:m.start()]
        new, n = translate_text(chunk)
        total += n
        out.append(new)
        out.append(m.group(0))
        pos = m.end()
    tail, n = translate_text(html[pos:])
    total += n
    out.append(tail)
    return ''.join(out), total


def main(argv):
    root = argv[1] if len(argv) > 1 and not argv[1].startswith('--') else '.'
    check = '--check' in argv
    changed = files = 0
    for base, dirs, names in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in names:
            if not name.endswith('.html'):
                continue
            p = os.path.join(base, name)
            try:
                s = open(p, encoding='utf-8').read()
            except (OSError, UnicodeDecodeError):
                continue
            new, n = process(s)
            if not n:
                continue
            files += 1
            changed += n
            if check:
                print('DATE %s: %d تاريخ لاتيني ظاهر' % (os.path.relpath(p, root), n))
            else:
                open(p, 'w', encoding='utf-8').write(new)
    if check:
        if files:
            print('FAIL: %d صفحة فيها تاريخ لاتيني ظاهر — شغّل: python3 tools/localize_dates.py .' % files)
            return 1
        print('OK: مفيش تاريخ لاتيني ظاهر في أي صفحة')
        return 0
    print('localize_dates: %d تاريخ في %d صفحة' % (changed, files))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
