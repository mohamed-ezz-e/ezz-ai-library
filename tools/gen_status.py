#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""صفحة حالة المكتبة /status — كل رقم فيها من data/stats.json وdata/changelog.json.

الصفحة دي بتجاوب سؤال الزائر «المكتبة شغالة ولا لأ، وآخر تحديث إمتى» من غير ما
يفتح صفحة الأرقام. القالب بتاعها هو قالب numbers.html نفسه (نفس الهيدر والفوتر
والـCSP) عشان تفضل جزء من هوية المكتبة، والمحتوى بيتولّد من البيانات.

  python3 tools/gen_status.py           # يكتب status.html
  python3 tools/gen_status.py --check   # يفشل لو الملف مش مطابق للبيانات
"""
import json
import os
import re
import sys

AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
TEMPLATE = 'numbers.html'
OUT = 'status.html'
URL = 'https://ezz-library.pages.dev/status'


def ar(n):
    return ('{:,}'.format(int(n))).translate(AR)


def ar_date(iso):
    """2026-12-30 -> ٣٠ ديسمبر ٢٠٢٦"""
    months = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو',
              'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
    y, m, d = iso.split('-')
    return '%s %s %s' % (str(int(d)).translate(AR), months[int(m) - 1], str(y).translate(AR))


def build():
    st = json.load(open('data/stats.json', encoding='utf-8'))
    ch = json.load(open('data/changelog.json', encoding='utf-8'))
    cat = st['catalog']
    pulse = st.get('pulse', {})
    days = [d for d in ch.get('days', []) if d.get('count')]
    days = sorted(days, key=lambda d: d['date'], reverse=True)[:7]

    cards = [
        (ar(cat['records']), 'سجلًا في الفهرس الشامل'),
        # (٣١ ديسمبر) «سجل متحقق» كان رقم بلا تعريف — متحقق إيه؟ اللي بيتقاس
        # فعلًا هو إن الرابط بيفتح، ومستوى المراجعة البشرية منفصل (review_level).
        # رقم بلا تعريف = ادعاء (main).
        # (١ يناير ٢٠٢٧، main) الرقم ده عدّاد **دليل** مش عدّاد رابط: رابط + مقتطف
        # + تاريخ فحص. الوصف القديم كان بيوصفه كفحص رابط، وده اللي خلّى الاسم
        # «متحقق» يبان أكبر من اللي في البيانات.
        (ar(cat['verified']), 'سجلًا عنده دليل: رابط + مقتطف + تاريخ'),
        (ar(cat['link_works']), 'رابطًا يعمل من %s قياسًا' % ar(cat.get('links_measured', cat['link_works']))),
        # (٣١ ديسمبر، main) النسبة جانب العدد، محسوبة من cost_free/records —
        # مفيش رقم مكتوب بالإيد. لو المقام صفر بنكتب العدد بلا نسبة.
        # (١ يناير ٢٠٢٧، main) العدد فضل عدد «مجاني بالكامل» زي ما هو؛ النسبة
        # بقت من `free_share` في stats — قاعدة حساب واحدة تشمل اللي فيه أي
        # استخدام مجاني واللي لسه غير محدد، من غير ما نغيّر وصف أي سجل.
        # (٢ يناير ٢٠٢٧، main) الإكسل اتصلّح: العدد بقى «مجاني بنص موثّق» مش
        # «مجاني بالكامل»، وجنبه عدد «غير مقيس» صريح بدل ما يتسرب في النسبة.
        (ar(cat.get('free_documented', 0)), 'سجلًا مجاني بنص موثّق (٪%s من الفهرس)' % ar(cat.get('free_share') or 0)),
        (ar(cat.get('cost_unmeasured', 0)), 'سجلًا مجانيته غير مقيسة — مش محسوبة مجاني'),
        (ar(pulse.get('added_7d', 0)), 'سجلًا جديدًا في آخر ٧ أيام'),
    ]
    stats_html = '\n'.join(
        '<div class="stat"><b>%s</b><span>%s</span><small class="num-src">بيانات المكتبة</small></div>' % (n, t)
        for n, t in cards)

    rows = '\n'.join(
        '<tr><td>%s</td><td>%s</td><td><a href="catalog/">%s</a></td></tr>'
        % (ar_date(d['date']), ar(d['count']), 'افتح الفهرس')
        for d in days)

    main = '''<main id="main">
<section class="block"><div class="wrap">
<h1>حالة المكتبة</h1>
<p class="lede">صفحة واحدة بتقول المكتبة شغالة ولا لأ: آخر تحديث للبيانات، وحالة الروابط، وآخر اللي دخل الفهرس. كل رقم هنا محسوب من بيانات المكتبة نفسها، ومفيش رقم مكتوب بالإيد.</p>
<p class="muted">آخر تحديث للبيانات: %(as_of)s · آخر فحص جماعي للروابط: %(last_check)s</p>
</div></section>
<section class="block alt"><div class="wrap">
<div class="sec-head"><h2>الأرقام دلوقتي</h2></div>
<div class="stats">
%(stats)s
</div>
<p class="muted">التفصيل الكامل لكل رقم ومصدره في <a href="numbers">صفحة الأرقام</a>، والشرح في <a href="why">ليه الأرقام مختلفة</a>.</p>
</div></section>
<section class="block"><div class="wrap">
<div class="sec-head"><h2>آخر سبعة أيام فيها إضافات</h2></div>
<table class="tbl"><thead><tr><th>اليوم</th><th>سجلات جديدة</th><th>الفهرس</th></tr></thead>
<tbody>
%(rows)s
</tbody></table>
<p class="muted">سجل التحديثات الكامل في <a href="data/changelog.json">data/changelog.json</a>.</p>
</div></section>
</main>''' % {
        'as_of': ar_date(st['as_of']) if re.match(r'^\d{4}-\d{2}-\d{2}$', str(st.get('as_of', ''))) else 'غير محدد',
        'last_check': cat.get('last_check_ar') or 'غير محدد',
        'stats': stats_html,
        'rows': rows,
    }

    tpl = open(TEMPLATE, encoding='utf-8').read()
    head_end = tpl.index('<main id="main">')
    tail_start = tpl.index('</main>') + len('</main>')
    head, tail = tpl[:head_end], tpl[tail_start:]

    title = 'حالة المكتبة — مكتبة عز للذكاء الاصطناعي'
    desc = 'حالة مكتبة عز في صفحة واحدة: آخر تحديث للبيانات، وحالة الروابط، وعدد السجلات، وآخر الإضافات — كلها محسوبة من بيانات المكتبة.'
    head = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % title, head, count=1)
    head = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + desc + m.group(2), head, count=1)
    head = re.sub(r'(<link rel="canonical" href=")[^"]*(")', lambda m: m.group(1) + URL + m.group(2), head, count=1)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*(")', lambda m: m.group(1) + title + m.group(2), head, count=1)
    head = re.sub(r'(<meta property="og:description" content=")[^"]*(")', lambda m: m.group(1) + desc + m.group(2), head, count=1)
    # شيل أي JSON-LD قديم جاي من القالب، وبعدين اكتب بلوك الصفحة بنفسه بعد
    # العلامة اللي gen_schema بيدور عليها، عشان الصفحة تفضل مفهومة لجوجل.
    head = re.sub(r'<script type="application/ld\+json">.*?</script>', '', head, flags=re.S)
    # بلوك الـJSON-LD بيتكتب بـgen_schema (المصدر الوحيد لأنواع الصفحات)، فلو
    # الصفحة موجودة عندنا بننقل بلوكها زي ما هو بدل ما نولّد بلوك تاني بيختلف عنه
    # ويخلّي بوابة gen_schema --check تفشل.
    if os.path.exists(OUT):
        cur = open(OUT, encoding='utf-8').read()
        m = re.search(r'<!-- ezz-schema --><script type="application/ld\+json">.*?</script>', cur, flags=re.S)
        if m:
            head = head.replace('<!-- ezz-schema -->', m.group(0), 1)

    return head + main + tail


def main():
    out = build()
    check = '--check' in sys.argv
    if check:
        cur = open(OUT, encoding='utf-8').read() if os.path.exists(OUT) else ''
        if cur != out:
            print('STALE: %s does not match the data - run python3 tools/gen_status.py' % OUT)
            return 1
        print('PASS  %s is up to date' % OUT)
        return 0
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s — %d bytes' % (OUT, len(out)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
