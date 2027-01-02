#!/usr/bin/env python3
"""يبني numbers.html — صفحة الأرقام الشفافة.

كل رقم معروض هنا بيتقرا من data/stats.json (اللي بيتولّد بدوره من
data/canonical.json وملفات البيانات)، ومعاه الملف اللي اتحسب منه.
مفيش رقم مكتوب بالإيد في الملف ده.

الشل (الهيدر/الفوتر/الـhead) بيتاخد من about.html عشان يفضل متطابق مع الموقع،
والمحتوى بس هو اللي بيتولّد.

Usage (repo root): python3 tools/gen_numbers.py [--check]
"""
import io
import json
import os
import re
import sys

TEMPLATE = 'about.html'
OUT = 'numbers.html'
TITLE = 'مكتبة عز للذكاء الاصطناعي — الأرقام الشفافة'
DESC = ('كل رقم في المكتبة ومصدره: عدد المكتبات والموارد والتصنيفات والمجاني بالكامل '
        'والعربي والمصادر الرسمية، وكل رقم معاه الملف اللي اتحسب منه.')
CANON = 'https://ezz-library.pages.dev/numbers'


NUM_CSS = ('<style>'
           '#main .stats{gap:var(--sp-6) var(--sp-7);margin-top:var(--sp-5)}'
           '#main .stat{max-width:220px}'
           '#main .num-src{display:block;margin-top:.4rem;font-size:var(--fs-12);'
           'font-weight:600;color:var(--c-ink-400);word-break:break-word;overflow-wrap:anywhere}'
           '#main .panel{overflow-x:auto}'
           '#main table.admin{margin-top:var(--sp-2);min-width:560px}'
           '#main .panel{-webkit-overflow-scrolling:touch}'
           '@media(max-width:600px){#main table.tbl-break{min-width:0}'
           '#main table.tbl-break th:last-child,#main table.tbl-break td:last-child{display:none}'
           '#main table.tbl-break td .num-src{margin-top:.15rem}}'
           '#main .num-why{list-style:none;margin:0;padding:0;display:grid;gap:var(--sp-3)}'
           '#main .num-why li{border-top:var(--bw-1) solid var(--c-ink-150);padding-top:var(--sp-3)}'
           '#main .num-why li:first-child{border-top:0;padding-top:0}'
           '#main .num-why b{color:var(--gold-2);font-size:var(--fs-20);font-weight:900}'
           '#main .num-why span{font-weight:800;margin-inline-start:.5rem;color:var(--c-ink-300)}'
           '#main .num-why p{margin:.35rem 0 0;font-size:var(--fs-13);line-height:1.7;color:var(--c-ink-400)}'
           '#main table.admin td,#main table.admin th{word-break:break-word;overflow-wrap:anywhere}'
           '</style>')

MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو',
          'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']


AR = '٠١٢٣٤٥٦٧٨٩'


def ar_digits(n):
    return ''.join(AR[int(c)] if c.isdigit() else c for c in str(n))


def ar_date(iso):
    """2026-12-27 -> ٢٧ ديسمبر ٢٠٢٦ (أرقام عربية — بوابة صيغة التاريخ بترفض اللاتينية)"""
    try:
        y, m, d = [int(x) for x in str(iso).split('-')]
        return '%s %s %s' % (ar_digits(d), MONTHS[m - 1], ar_digits(y))
    except (ValueError, IndexError):
        return str(iso)


def num(n):
    """أرقام لاتينية بفواصل آلاف."""
    try:
        return '{:,}'.format(int(n))
    except (TypeError, ValueError):
        return str(n)


def dec(n):
    """٢٠٫٢ — الكسر محفوظ: تقريب النسبة لعدد صحيح بيغيّر معناها."""
    try:
        f = float(n)
    except (TypeError, ValueError):
        return str(n)
    return ('%g' % f) if f != int(f) else str(int(f))


def load():
    with io.open('data/stats.json', encoding='utf-8') as f:
        return json.load(f)


def rows_for(st, key):
    """(عنوان القسم، [(التسمية، القيمة، الملف المصدر)]) لكل قسم."""
    out = []

    lib = st.get('library') or {}
    out.append(('المكتبة الرئيسية', [
        ('موردًا في المكتبة الرئيسية', num(lib.get('resources')), 'data/canonical.json'),
        ('مكتبة متخصصة', num(lib.get('sections')), 'data/canonical.json'),
        ('تصنيفًا فرعيًا', num(lib.get('subcategories')), 'data/canonical.json'),
        ('مجاني بالكامل', num(lib.get('free_count')), 'تصنيف التكلفة على كل بطاقة'),
        ('مدفوع', num(lib.get('paid_count')), 'تصنيف التكلفة على كل بطاقة'),
        # (١ يناير ٢٠٢٧، main) النطاق لازم يبان في السطر: «٩٩٪» لوحدها كانت
        # بتتقري على الفهرس كله، وهي محسوبة على المكتبة الرئيسية بس.
        # (٢ يناير ٢٠٢٧، main) ممنوع نسبة مجاني — أعداد بس
        ('مدفوع في المكتبة الرئيسية', num(lib.get('paid_count')), 'تصنيف التكلفة على البطاقات'),
    ]))

    cat = st.get('catalog') or {}
    out.append(('الفهرس الشامل', [
        ('سجلًا في الفهرس', num(cat.get('records')), 'data/canonical.json'),
        ('قسمًا في الفهرس', num(cat.get('sections')), 'data/canonical.json'),
        ('رابطًا شغال', num(cat.get('link_works')), 'data/stats.json'),
        ('رابطًا شغّال', num(cat.get('link_works')), 'فحص الروابط'),
        ('رابطًا محتاج مراجعة', num(cat.get('link_review')), 'فحص الروابط'),
        ('مجاني بنص موثّق', num(cat.get('free_documented')), 'تصنيف التكلفة free أو free_partial بس'),
        ('غير مقيس', num(cat.get('cost_unmeasured')), 'الباقي: مجانيته مش موثّقة — مش محسوب مجاني'),
        # (٢ يناير ٢٠٢٧، main) ممنوع نسبة مجاني — «٠ مدفوع» بدل النسبة
        ('مدفوع في الفهرس الشامل', num(cat.get('cost_paid')), 'تصنيف التكلفة على السجلات'),
        ('رابطًا متوقف', num(cat.get('link_down')), 'فحص الروابط'),
    ]))

    libs = st.get('libraries') or {}
    out.append(('المكتبات كلها', [
        ('مكتبة داخلية', num(libs.get('count')), 'data/library_shell.json'),
        ('موردًا في كل المكتبات', num(libs.get('resources')), 'مجموع سجلات كل مكتبة'),
        ('تصنيفًا فرعيًا في كل المكتبات', num(libs.get('subcategories')), 'بيانات كل مكتبة'),
    ]))

    lit = st.get('lit') or {}
    out.append(('مكتبة الأدب والفكر والثقافة', [
        ('موردًا', num(lit.get('resources')), 'data/lit_sources.json'),
        ('قسمًا', num(lit.get('sections')), 'data/lit_sources.json'),
        ('دولة', num(lit.get('countries')), 'بيانات المكتبة'),
        ('لغة', num(lit.get('languages')), 'بيانات المكتبة'),
        ('متاح للتحميل', num(lit.get('downloadable')), 'بيانات المكتبة'),
    ]))

    laws = st.get('laws') or {}
    out.append(('المكتبة القانونية', [
        ('نصًا قانونيًا', num(laws.get('texts')), laws.get('derived_from') or 'laws/index.html'),
        ('مادة', num(laws.get('articles')), laws.get('derived_from') or 'laws/index.html'),
        ('رابطًا رسميًا', num(laws.get('official_links')), laws.get('derived_from') or 'laws/index.html'),
    ]))

    sts = st.get('studies') or {}
    out.append(('الدراسات', [
        ('مصدرًا', num(sts.get('sources')), 'studies/*.html'),
        ('مجالًا', num(sts.get('fields')), 'studies/*.html'),
        ('أداة', num(sts.get('tools')), 'studies/*.html'),
        ('أمرًا جاهزًا (prompt)', num(sts.get('prompts')), 'studies/*.html'),
    ]))

    edu = st.get('edu') or {}
    out.append(('مسارات التعليم', [
        ('مسارًا', num(edu.get('paths')), edu.get('source') or 'catalog/paths/*'),
    ]))

    return out


def breakdown_table(st):
    libs = st.get('libraries') or {}
    rows = []
    for b in libs.get('breakdown') or []:
        rows.append('<tr><td>%s<small class="num-src">%s</small></td>'
                    '<td>%s</td><td>%s</td><td>%s</td></tr>' % (
                        b.get('name_ar') or '', src_label(b.get('source')),
                        num(b.get('libraries')), num(b.get('resources')),
                        src_label(b.get('source'))))
    if not rows:
        return ''
    return ('<div class="panel" style="margin-top:var(--sp-4)">'
            '<table class="admin tbl-break"><thead><tr><th>المكتبة</th><th>عدد المكتبات</th>'
            '<th>الموارد</th><th>الملف</th></tr></thead><tbody>%s</tbody></table></div>'
            % ''.join(rows))


def explain(st):
    """بلوك «ليه الأرقام مختلفة؟» — كل سطر بيقول نطاقه، والأرقام كلها من stats.json."""
    lib = st.get('library') or {}
    cat = st.get('catalog') or {}
    libs = st.get('libraries') or {}
    rec = st.get('reconcile') or {}
    bd = {b.get('id'): b for b in (libs.get('breakdown') or [])}
    rows = [
        ('المكتبة الرئيسية', num(lib.get('resources')),
         'الموارد المنشورة في الصفحة الرئيسية وصفحات المكتبات الـ13. '
         'كلها موجودة في الفهرس (سجلات المكتبة اللي برّه الفهرس: %s).'
         % num(rec.get('library_only', 0))),
        ('الفهرس الشامل', num(cat.get('records')),
         'كل سجلات المكتبة. فيه %s سجل زيادة على المكتبة الرئيسية '
         '(مصادر تعليم ومنح ووظائف وقانون)، و%s سجل مشترك معاها.'
         % (num(rec.get('catalog_only', 0)), num(rec.get('exact_link_matches', 0)))),
        ('المكتبات الـ17', num(libs.get('resources')),
         'مجموع سجلات ملفات كل مكتبة: الرئيسية %s + الإسلامية %s + دليل الخدمات %s '
         '+ القانونية %s + الفرص %s.'
         % (num(bd.get('core', {}).get('resources', 0)),
            num(bd.get('islamic', {}).get('resources', 0)),
            num(bd.get('life', {}).get('resources', 0)),
            num(bd.get('laws', {}).get('resources', 0)),
            num(bd.get('opps', {}).get('resources', 0)))),
        ('مفيش إجمالي واحد', '—',
         'المجموعات دي بتتراكب: نفس المورد ممكن يكون في المكتبة الرئيسية وفي الفهرس '
         'وفي مكتبته في نفس الوقت. عشان كده بنعرض نطاق كل رقم بدل ما نجمعهم في رقم واحد.'),
    ]
    out = ['<div class="panel num-explain">',
           '<h2 style="margin:0 0 var(--sp-3)">ليه الأرقام مختلفة؟</h2>',
           '<ul class="num-why">']
    for name, value, note in rows:
        out.append('<li><b>%s</b><span>%s</span><p>%s</p></li>' % (value, name, note))
    out.append('</ul></div>')
    return ''.join(out)


SRC_LABEL = {
    'data/canonical.json': 'قاعدة بيانات المكتبة',
    'data/stats.json': 'إحصاءات المكتبة',
    'resources.json': 'ملف المكتبة الرئيسية',
}


def src_label(x):
    """الزائر مش محتاج يعرف مسار الملف الداخلي — محتاج يعرف الرقم جاي من فين."""
    if not x:
        return ''
    return SRC_LABEL.get(x, 'بيانات المكتبة')


def score_section():
    """منهجية التقييم الداخلي وتوزيعه — الوزنات من برومبت المكتبة.

    التقييم نفسه داخلي (data/record_scores.json) ومش بيتعرض على بطاقة المورد؛
    اللي بيتعرض هنا: المنهجية، وتوزيع السجلات على النطاقات، وكام وزن اتقاس
    فعلًا من ١٠٠. المعيار اللي مالهوش حقل بيانات مكتوب «غير مقيمة» ومش محسوب
    بصفر (قرار main ٣١ ديسمبر).
    """
    # (٢ يناير ٢٠٢٧، main) اتجاه واحد: record_scores.json ← stats.json ← الصفحة.
    # الصفحة كانت بتقرا record_scores مباشرة، والبوابة بتقارن بـstats.json، فأي
    # تغيير في التقييم كان بيعمل تعارض بينهم. القسم ده بقى بياخد أرقامه من
    # stats.json زي باقي أقسام الصفحة.
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        'data', 'stats.json')
    if not os.path.exists(path):
        return ''
    with open(path, encoding='utf-8') as fh:
        d = (json.load(fh) or {}).get('scores') or {}
    if not d:
        return ''
    out = ['<section class="block"><div class="wrap">']
    out.append('<div class="sec-head"><h2>تقييم الموارد: المنهجية والتوزيع</h2></div>')
    out.append('<p class="lede">كل مورد في المكتبة ليه تقييم داخلي من ١٠٠ نقطة '
               'بالوزنات المنصوصة في برومبت المكتبة. التقييم داخلي — مش معروض '
               'على بطاقة المورد — واللي هنا هو المنهجية وتوزيع النتائج.</p>')
    out.append('<p class="muted">الوزن اللي اتقاس فعلًا: %s من ١٠٠. '
               'المعايير اللي مالهاش حقل بيانات مكتوب عليها «غير مقيمة» '
               'ومش محسوبة بصفر، والنتيجة متطبّعة على اللي اتقاس.</p>'
               % num(d.get('max_possible_measured', 0)))
    out.append('<table class="num-table"><thead><tr><th>المعيار</th><th>الوزن</th>'
               '<th>الحالة</th></tr></thead><tbody>')
    for c in d.get('criteria', []):
        state = 'مقيس' if c.get('measured') else 'غير مقيمة'
        out.append('<tr><td>%s</td><td>%s</td><td>%s</td></tr>'
                   % (c['name'], num(c['weight']), state))
    out.append('</tbody></table>')
    b = d.get('bands', {})
    out.append('<div class="stats">')
    # النطاق بكلام مش بشرطة: «٩٠–١٠٠» في سياق RTL بيتقري «١٠٠–٩٠» أو بالمقلوب
    # تمامًا (main ٣١ ديسمبر). «من ٩٠ إلى ١٠٠» ملهاش اتجاه.
    for label, key in (('من ٩٠ إلى ١٠٠', '90-100'), ('من ٧٥ إلى ٨٩', '75-89'),
                       ('من ٦٠ إلى ٧٤', '60-74'), ('أقل من ٦٠', '0-59')):
        out.append('<div class="stat"><b>%s</b><span>%s</span>'
                   '<small class="num-src">%s</small></div>'
                   % (num(b.get(key, 0)), label, src_label('data/stats.json')))
    out.append('</div>')
    out.append('<p class="muted">سجلات اتقيّمت: %s · بلا تقييم: %s</p>'
               % (num(d.get('scored', 0)), num(d.get('unscored', 0))))
    out.append('</div></section>')
    return ''.join(out)


def content(st):
    parts = []
    parts.append('<section class="block"><div class="wrap">')
    parts.append(NUM_CSS)
    parts.append('<h1>الأرقام الشفافة</h1>')
    # أسماء الملفات والسكربتات الداخلية متعرضة للزائر (٢٨ ديسمبر): الزائر
    # محتاج يعرف إن الرقم محسوب، مش يعرف إحنا بنولّده بأي أداة.
    parts.append('<p class="lede">كل رقم في الموقع، ومعاه مصدره: القسم اللي '
                 'اتحسب منه. مفيش رقم مكتوب بالإيد — كل الأرقام بتتحسب من '
                 'بيانات المكتبة نفسها، وبتتحدّث معاها.</p>')
    as_of = st.get('as_of')
    if as_of:
        parts.append('<p class="muted">آخر تحديث للأرقام: %s</p>' % ar_date(as_of))
    parts.append('</div></section>')

    parts.append('<section class="block alt"><div class="wrap">')
    parts.append(explain(st))
    parts.append('</div></section>')
    parts.append(score_section())

    for title, rows in rows_for(st, None):
        parts.append('<section class="block alt"><div class="wrap">')
        parts.append('<div class="sec-head"><h2>%s</h2></div>' % title)
        parts.append('<div class="stats">')
        for label, value, src in rows:
            parts.append('<div class="stat"><b>%s</b><span>%s</span>'
                         '<small class="num-src">%s</small></div>'
                         % (value, label, src_label(src)))
        parts.append('</div>')
        if title == 'المكتبات كلها':
            parts.append(breakdown_table(st))
        parts.append('</div></section>')

    parts.append('<section class="block"><div class="wrap">')
    parts.append('<p class="muted">الأرقام دي بتتحسب آليًا من بيانات المكتبة '
                 'نفسها، مش مكتوبة بالإيد. أي رقم مايتحسبش من مصدره مش بينشر.</p>')
    parts.append('</div></section>')
    return '\n'.join(parts)


def build():
    html = io.open(TEMPLATE, encoding='utf-8').read()
    # القالب جاي من about.html، فكان بيحمل JSON-LD بتاع «عن المكتبة» (AboutPage)
    # على صفحة الأرقام. gen_schema كان بيصلّحه، والمولّد بيعيده — فالبوابتين
    # بيتخانقوا. الوسم الصح بقى جزء من التوليد نفسه.
    _GOOD_LD = '<script type="application/ld+json">{"@context":"https://schema.org","@type":"WebPage","name":"الأرقام الشفافة","description":"كل رقم في المكتبة ومصدره: عدد المكتبات والموارد والتصنيفات والمجاني بالكامل والعربي والمصادر الرسمية، وكل رقم معاه الملف اللي اتحسب منه.","url":"https://ezz-library.pages.dev/numbers"}</script>'
    html = re.sub(r'<script type="application/ld\+json">.*?</script>', _GOOD_LD, html, count=1, flags=re.S)
    st = load()

    html = re.sub(r'<title>.*?</title>', '<title>%s</title>' % TITLE, html, count=1, flags=re.S)
    html = re.sub(r'(<meta name="description" content=")[^"]*(")',
                  lambda m: m.group(1) + DESC + m.group(2), html, count=1)
    html = re.sub(r'(<link rel="canonical" href=")[^"]*(")',
                  lambda m: m.group(1) + CANON + m.group(2), html, count=1)
    # (٣١ ديسمبر ٢٠٢٦) القالب about.html بيحمل og:title/og:description بتوع
    # «عن المكتبة»، والصفحة كانت بتورّثهم: أي مشاركة للينك /numbers على واتساب
    # أو تليجرام كانت بتظهر بعنوان صفحة تانية. الوسمين بقوا جزء من التوليد.
    html = re.sub(r'(<meta property="og:title" content=")[^"]*(")',
                  lambda m: m.group(1) + TITLE + m.group(2), html, count=1)
    html = re.sub(r'(<meta property="og:description" content=")[^"]*(")',
                  lambda m: m.group(1) + DESC + m.group(2), html, count=1)

    # (٢ يناير ٢٠٢٧) نفس قصة og/JSON-LD: القالب about.html بيحمل وسوم Dublin Core
    # بتوع «عن المكتبة»، وgen_dublin_core بيصلّحها قبل المولّد ده في السلسلة،
    # والمولّد كان بيرجّعها غلط تاني — فبوابة numbers --check تفضل حمرا.
    html = re.sub(r'(<meta name="DC\.title" content=")[^"]*(")',
                  lambda m: m.group(1) + TITLE + m.group(2),
                  html, count=1)
    html = re.sub(r'(<meta name="DC\.description" content=")[^"]*(")',
                  lambda m: m.group(1) + DESC + m.group(2), html, count=1)
    html = re.sub(r'(<meta name="DC\.identifier" content=")[^"]*(")',
                  lambda m: m.group(1) + CANON + m.group(2), html, count=1)

    start = html.index('<main id="main">') + len('<main id="main">')
    end = html.index('</main>')
    body = content(st)
    html = html[:start] + '\n' + body + '\n' + html[end:]
    return html


def main():
    check = '--check' in sys.argv
    html = build()
    # أرقام الصفحة كلها هندية-عربية زي /islamic (قرار main ٢٩ ديسمبر). التحويل
    # جوه المولّد مش بعده، وإلا --check كان هيفشل على صفحة محوَّلة بالخارج.
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from ar_digits import process as _arify
    html = _arify(html)
    cur = io.open(OUT, encoding='utf-8').read() if os.path.exists(OUT) else ''
    # gen_schema بيضيف JSON-LD بعد ما الصفحة تتولد. قبل كده كان كل تشغيل
    # لأرقام الصفحة بيشيل الوسم، وبوابتين بيتخانقوا: numbers --check يفشل بعد
    # schema، وschema --check يفشل بعد numbers. الحفظ هنا بيقطع الدايرة.
    if 'application/ld+json' not in html:
        m = re.search(r'<script type="application/ld\+json">.*?</script>\s*', cur, re.S)
        if m:
            html = html.replace('</head>', m.group(0) + '</head>', 1)
    if check:
        if cur != html:
            print('FAIL  %s مش مطابق للأرقام' % OUT)
            return 1
        print('OK: %s مطابق' % OUT)
        return 0
    io.open(OUT, 'w', encoding='utf-8').write(html)
    print('wrote %s — %d bytes' % (OUT, len(html.encode('utf-8'))))
    return 0


if __name__ == '__main__':
    sys.exit(main())
