#!/usr/bin/env python3
"""Wire the site's displayed numbers to data/stats.json (idempotent)."""
import re
import sys, os, json, re

def ar(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))

def ar_date(iso):
    """2026-12-16 -> ١٦ ديسمبر ٢٠٢٦"""
    months = ['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر']
    y, m, d = iso.split('-')
    return '%s %s %s' % (ar(int(d)), months[int(m) - 1], ar(y))

def pick(obj, path):
    v = obj
    for k in path.split('.'):
        if not isinstance(v, dict):
            return None
        v = v.get(k)
    return v


def refresh_fallbacks(path, stats):
    """Keep the no-JS text of every [data-stat] element equal to stats.json."""
    h = open(path, encoding='utf-8').read()

    def rep(tag):
        def _rep(m):
            attrs, val = m.group(1), m.group(2)
            if 'data-ui-count' in attrs:
                return m.group(0)
            key = re.search(r'data-stat="([^"]+)"', attrs).group(1)
            v = pick(stats, key)
            if v is None or isinstance(v, (dict, list)):
                return m.group(0)
            txt = str(v)   # أرقام الإحصاءات لاتينية بفاصل آلاف (سبيك 3.0، قاعدة ٣)
            attrs = attrs.replace('', '')
            return '<%s%s>%s</%s>' % (tag, attrs, txt, tag)
        return _rep

    for tag in ('b', 'strong'):
        h = re.sub(r'<%s([^>]*data-stat="[^"]+"[^>]*)>([^<]*)</%s>' % (tag, tag), rep(tag), h)
    open(path, 'w', encoding='utf-8').write(h)


def main(root):
    os.chdir(root)
    stats = json.load(open('data/stats.json', encoding='utf-8'))
    changed = []
    def edit(path, pairs, must=True):
        h = open(path, encoding='utf-8').read()
        before = h
        for old, new in pairs:
            if new in h and old not in h:
                continue  # already applied
            if old not in h:
                if must:
                    raise SystemExit('PATTERN MISSING in %s: %r' % (path, old[:90]))
                continue
            h = h.replace(old, new)
        if h != before:
            open(path, 'w', encoding='utf-8').write(h)
            changed.append(path)

    def add_script(path, src):
        h = open(path, encoding='utf-8').read()
        if 'stats.js' in h:
            return
        if '</body>' not in h:
            raise SystemExit('no </body> in ' + path)
        h = h.replace('</body>', '<script src="%s" defer></script>\n</body>' % src, 1)
        open(path, 'w', encoding='utf-8').write(h)
        changed.append(path)

    L = stats['library']; C = stats['catalog']; S = stats['studies']; W = stats.get('laws', {})

    # ---------- home ----------
    edit('index.html', [
        ('<b id="totalCount">435</b>',
         '<b id="totalCount" data-stat="library.resources">%d</b>' % L['resources']),
        ('<b>11</b><span data-i18n="statSec">',
         '<b data-stat="library.sections">%d</b><span data-i18n="statSec">' % L['sections']),
        ('<b>89</b><span data-i18n="statSub">',
         '<b data-stat="library.subcategories">%d</b><span data-i18n="statSub">' % L['subcategories']),
    ], must=False)
    add_script('index.html', 'stats.js')

    # ---------- about: one place that explains what each number means ----------
    old_block = """        <h2>الأرقام</h2>
        <ul>
          <li><strong>435</strong> موردًا موثقًا.</li>
          <li><strong>11</strong> أقسام رئيسية، كل قسم صفحة مستقلة.</li>
          <li><strong>89</strong> تصنيفًا فرعيًا.</li>
          <li>آخر مراجعة جماعية للروابط: 15 ديسمبر 2026.</li>
        </ul>"""
    new_block = """        <h2>الأرقام ومعانيها</h2>
        <p>كل رقم معروض في الموقع بيتقرأ من مصدر واحد: <a href="data/stats.json"><code>data/stats.json</code></a>، بيتولّد آليًا من ملفات البيانات مع كل دفعة. عشان كده ممكن تلاقي أرقام مختلفة في صفحات مختلفة وهي مش متضاربة: كل رقم ليه نطاق واضح.</p>
        <ul>
          <li><strong data-stat="library.resources">%d</strong> موردًا في المكتبة الرئيسية: <strong data-stat="library.sections">%d</strong> قسمًا، و<strong data-stat="library.subcategories">%d</strong> تصنيفًا فرعيًا. دي القائمة الأساسية، كلها أدوات ومراجع مجانية.</li>
          <li><strong data-stat="catalog.records">%d</strong> سجلًا في الفهرس الشامل: <strong data-stat="catalog.sections">%d</strong> قسمًا، منها <strong data-stat="catalog.verified">%d</strong> بطاقة موثّقة بالدليل، و<strong data-stat="catalog.no_evidence">%d</strong> بانتظار التوثيق، و<strong data-stat="catalog.checked">%d</strong> قيد التوثيق. الفهرس أوسع لأنه بيضم التعليم والمنح والوظائف والقانون والاستثمار، مش المكتبة الرئيسية بس.</li>
          <li><strong data-stat="studies.sources">%d</strong> مصدرًا في مكتبة الدراسات، و<strong data-stat="studies.prompts">%d</strong> برومبتًا جاهزًا، و<strong data-stat="studies.tools">%d</strong> أداة بحث.</li>""" % (
            L['resources'], L['sections'], L['subcategories'],
            C['records'], C['sections'], C['verified'], C.get('no_evidence', 0), C['checked'],
            S['sources'], S['prompts'], S['tools'])
    if W:
        new_block += """
          <li><strong data-stat="laws.texts">%d</strong> نصًا قانونيًا في مكتبة القوانين، بإجمالي <strong data-stat="laws.articles">%d</strong> مادة، منها <strong data-stat="laws.official_links">%d</strong> برابط رسمي متحقق.</li>""" % (
            W['texts'], W['articles'], W['official_links'])
    new_block += """
          <li>آخر مراجعة جماعية للروابط: 15 ديسمبر 2026.</li>
        </ul>
        <p>القاعدة: ممنوع يتكتب رقم في صفحة باليد. أي رقم جديد يتضاف لـ<code>stats.json</code> الأول، والصفحة بتقراه من هناك.</p>"""
    edit('about.html', [(old_block, new_block)], must=False)
    add_script('about.html', 'stats.js')

    # ---------- catalog index: label was wrong (all 25 sections have sources) ----------
    edit('catalog/index.html', [
        ('<span>قسمًا فيه مصادر</span>',
         '<span>قسمًا مكتملًا</span>'),
        ('<span>قسمًا مكتملًا من ٢٥</span>',
         '<span>قسمًا مكتملًا</span>'),
    ], must=False)

    # ---------- catalog hero: exactly one scope note, rebuilt every run ----------
    R = stats.get('reconcile', {})
    if R:
        h = open('catalog/index.html', encoding='utf-8').read()
        h = re.sub(r'\s*<p class="srcscope">.*?</p>', '', h, flags=re.S)
        h = re.sub(r'\s*<p class="src">الفهرس ده أوسع.*?</p>', '', h, flags=re.S)
        note = ('<p class="srcscope">الفهرس أوسع من المكتبة الرئيسية، والرقمين مش بديلين لبعض: '
                '<b data-stat="reconcile.exact_link_matches">%d</b> من '
                '<b data-stat="reconcile.library_resources">%d</b> موردًا في المكتبة الرئيسية موجودين في الفهرس بنفس الرابط، '
                'والأربعة الباقيين نفس المصدر برابط مختلف، والفهرس فيه '
                '<b data-stat="reconcile.catalog_only">%d</b> رابط زيادة مش في المكتبة الرئيسية '
                '(تعليم وتدريب ومنح ووظائف وقانون واستثمار).</p>') % (
            R['exact_link_matches'], R['library_resources'], R['catalog_only'])
        anchor = '<span>مصدر لم يُتحقق بعد</span></div>\n    </div>'
        if anchor not in h:
            raise SystemExit('catalog hero stats anchor missing')
        h = h.replace(anchor, anchor + '\n    ' + note, 1)
        open('catalog/index.html', 'w', encoding='utf-8').write(h)
        changed.append('catalog/index.html')

    # catalog.js: don't hardcode 25
    h = open('catalog/assets/catalog.js', encoding='utf-8').read()
    if "fmt(s.sections_live)+' / '+fmt(25)" in h:
        h = h.replace("fmt(s.sections_live)+' / '+fmt(25)",
                      "fmt(s.sections_live)+' / '+fmt((DATA.sections||[]).length||s.sections_total||25)")
        open('catalog/assets/catalog.js', 'w', encoding='utf-8').write(h)
        changed.append('catalog/assets/catalog.js')

    # ---------- catalog: pulse panel + seed note, all from stats ----------
    P = stats.get('pulse', {})
    if P:
        h = open('catalog/index.html', encoding='utf-8').read()
        new_stats = (
            '      <div class="stat"><b data-stat="catalog.link_works">%s</b><span>رابط يعمل</span></div>\n'
            '      <div class="stat"><b data-stat="catalog.link_review">%s</b><span>رابط يحتاج مراجعة</span></div>\n'
            '      <div class="stat"><b data-stat="catalog.link_down">%s</b><span>رابط متوقف</span></div>\n'
            '      <div class="stat"><b data-stat="pulse.added_7d">%s</b><span>بطاقة دخلت الفهرس في آخر ٧ أيام</span></div>'
        ) % (ar(C['link_works']), ar(C['link_review']), ar(C['link_down']), ar(P['added_7d']))
        pat = re.compile(r'(<section class="block" id="pulse">.*?<div class="stats">)(.*?)(\n    </div>)', re.S)
        h2, n = pat.subn(lambda m: m.group(1) + '\n' + new_stats + m.group(3), h, count=1)
        if n:
            h = h2
        note = ('    <p class="statusnote" style="margin-top:.9rem">نافذة السبعة أيام من %s إلى %s. '
                '«يعمل» رابط اتفتح واتأكد إنه شغال، «يحتاج مراجعة» رابط محتاج فحص بشري قبل الحكم عليه، '
                'و«متوقف» رابط اتأكد إنه مش شغال — والتلاتة مكتوبين على البطاقة نفسها بسبب واضح. '
                'و<b data-stat="catalog.link_no_url">15</b> سجل نصّه جوّه المكتبة بلا رابط خارجي، '
                'فمش داخل في حساب التلاتة دول (حساب الروابط على ' + ar((C.get('records') or 0) - (C.get('link_no_url') or 0)) + ' سجل بس). ' +
                '«بطاقة دخلت في آخر ٧ أيام» معناها إن تاريخ الإضافة المسجل على البطاقة جوه النافذة. '
                'الأرقام دي محسوبة من سجلات الفهرس نفسها، ومفيش رقم منها مكتوب باليد. '
                '<a href="about.html" style="color:#1D4E89;font-weight:700">طريقة الفحص</a></p>') % (ar_date(P['window_start']), ar_date(P['window_end']))
        h3, n2 = re.subn(r'    <p class="statusnote"[^>]*>.*?</p>', note, h, count=1, flags=re.S)
        if n2:
            h = h3
        open('catalog/index.html', 'w', encoding='utf-8').write(h)
        changed.append('catalog/index.html')

    # catalog: wording still said 24 sections; seed note numbers hardcoded
    edit('catalog/index.html', [
        ('<p>الأربعة والعشرون قسمًا كما وردت', '<p>الخمسة والعشرون قسمًا كما وردت'),
        ('وبُذرت بـ٥٧١ بطاقة متحققة',
         'وبُذرت بـ<b data-stat="catalog.verified">%s</b> بطاقة موثّقة بالدليل' % ar(C['verified'])),
        ('وأُضيفت ٢٣٦ بطاقة',
         'وأُضيفت <b data-stat="catalog.checked">%s</b> بطاقة' % ar(C['checked'])),
    ], must=False)

    # ---------- studies ----------
    edit('studies/index.html', [
        ('<b>63</b><span>مصدرًا موثقًا</span>',
         '<b data-stat="studies.sources">%d</b><span>مصدرًا موثقًا</span>' % S['sources']),
        ('<b>71</b><span>برومبتًا جاهزًا</span>',
         '<b data-stat="studies.prompts">%d</b><span>برومبتًا جاهزًا</span>' % S['prompts']),
        ('<b>5</b><span>مجالات دراسية</span>',
         '<b data-stat="studies.fields">%d</b><span>مجالات دراسية</span>' % S['fields']),
        ('<b>14</b><span>أداة بحث</span>',
         '<b data-stat="studies.tools">%d</b><span>أداة بحث</span>' % S['tools']),
        ('14 أداة بحث من أول', '%d أداة بحث من أول' % S['tools']),
    ], must=False)
    add_script('studies/index.html', '../stats.js')

    # tools page said 14 while it lists 15
    h = open('studies/tools.html', encoding='utf-8').read()
    if '14 أداة' in h:
        h = h.replace('14 أداة', '%d أداة' % S['tools'])
        open('studies/tools.html', 'w', encoding='utf-8').write(h)
        changed.append('studies/tools.html')

    # ---------- about: reconciliation sentence + ltr code paths ----------
    if stats.get('reconcile'):
        R = stats['reconcile']
        edit('about.html', [
            ('مش المكتبة الرئيسية بس.</li>',
             'مش المكتبة الرئيسية بس: <b data-stat="reconcile.exact_link_matches">%d</b> من <b data-stat="reconcile.library_resources">%d</b> '
             'موردًا موجودين في الفهرس بنفس الرابط، والأربعة الباقيين نفس المصدر برابط مختلف، والفهرس فيه '
             '<b data-stat="reconcile.catalog_only">%d</b> رابط زيادة.</li>' % (
                 R['exact_link_matches'], R['library_resources'], R['catalog_only'])),
            ('<code>data/stats.json</code>', '<code dir="ltr">data/stats.json</code>'),
            ('<code>stats.json</code>', '<code dir="ltr">stats.json</code>'),
        ], must=False)

    # سجلات نصّها جوّه المكتبة بلا رابط خارجي: تتقال صريحة عشان الأرقام تتقفل مع الإجمالي
    noun = ar(C.get('link_no_url', 0))
    edit('why.html', [
        ('متوقف. البطاقة اللي',
         'متوقف. و<strong data-stat="catalog.link_no_url">%s</strong> سجل نصّه جوّه المكتبة '
         'بلا رابط خارجي، فمش داخل في حساب التلاتة دول. البطاقة اللي' % noun),
    ], must=False)
    # الحارس: الجملة نفسها بتفضل موجودة في النص بعد الإضافة، فكل تشغيل كان
    # بيضيفها تاني — ٥٧ تكرار على /compare حيّ. لو العلامة موجودة، مفيش إضافة.
    def _once(path):
        try:
            with open(path, encoding='utf-8') as f:
                return 'data-stat="catalog.link_no_url"' in f.read()
        except OSError:
            return True

    if not _once('compare.html'):
        edit('compare.html', [
            ('متوقف، وكل حالة بسببها.',
             'متوقف، وكل حالة بسببها. و<strong data-stat="catalog.link_no_url">%s</strong> '
             'سجل نصّه جوّه المكتبة بلا رابط خارجي، فمش داخل في حساب نسبة الروابط.' % noun),
        ], must=False)

    for page in ('index.html', 'about.html', 'catalog/index.html',
                 'studies/index.html', 'studies/tools.html',
                 'why.html', 'compare.html'):
        if os.path.exists(page):
            refresh_fallbacks(page, stats)

    print('changed:', changed if changed else 'none')

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.')
