#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""روابط ثابتة في HTML — عشان الزاحف يوصل لكل صفحة من غير جافاسكريبت.

ليه (١ يناير ٢٠٢٧): جوجل بيشوف الـHTML الخام. الفهرس بيرسم الأقسام بـJS من
catalog.json، وصفحات القوانين والتعليم قوايمها بتترسم بـJS كمان — فالزاحف
بيشوف صفحة فيها صفر لينك داخلي، و٧٢ صفحة (٥٧ قانون + ١٣ تعليم + المساعدون)
محدش بيوصلها من /. البوابة `check_orphans.py` كانت بتعدّيها لأنها كانت بتقرا
`href` جوه `<script>` كأنه لينك — اتصلحت في نفس الكوميت.

الأداة دي بتحط بلوكات HTML ثابتة (list of <a>) في صفحات المحطات:
  index.html      → ٣٤ قسم + المساعدون
  laws/index.html → كل صفحات القوانين
  edu/index.html  → كل صفحات التعليم

الكتابة idempotent (تشغيل تاني ما بيغيّرش حرف)، و`--check` بيفشل لو البلوك
مش مطابق للمولّد.

    python3 tools/gen_static_index_links.py
    python3 tools/gen_static_index_links.py --check
"""
import html
import io
import json
import os
import re
import sys

CATALOG = os.path.join('catalog', 'data', 'catalog.json')
START = '<!-- STATIC-INDEX:START -->'
END = '<!-- STATIC-INDEX:END -->'
AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
UL_STYLE = ('display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));'
            'gap:6px 18px;list-style:none;margin:0;padding:0;font-size:15px;line-height:1.9')


def ar(n):
    return str(n).translate(AR)


def title_of(path, fallback):
    try:
        t = io.open(path, encoding='utf-8', errors='ignore').read()
    except Exception:
        return fallback
    m = re.search(r'<title>([^<]*)</title>', t)
    if not m:
        return fallback
    s = html.unescape(m.group(1)).strip()
    for sep in (' — ', ' | ', ' - '):
        if sep in s:
            s = s.split(sep)[0].strip()
    return s or fallback


def block(title, lead, more, items, aria, cls=''):
    lis = ''.join('<li><a href="%s">%s</a></li>' % (h, html.escape(t)) for h, t in items)
    ul_attr = (' class="%s"' % cls) if cls else ''
    ul_style = UL_STYLE if not cls else UL_STYLE.replace('font-size:15px;', '')
    more_html = ('<a class="more" href="%s">%s ←</a>' % (more[0], html.escape(more[1]))) if more else ''
    return ('<section class="block" id="static-index">\n  <div class="wrap">\n'
            '    <div class="sec-head sec-head--home">\n      <div>\n'
            '        <h2>%s</h2>\n        <p class="muted">%s</p>\n      </div>\n      %s\n'
            '    </div>\n    <nav aria-label="%s"><ul%s style="%s">%s</ul></nav>\n'
            '  </div>\n</section>'
            % (html.escape(title), html.escape(lead), more_html, html.escape(aria), ul_attr, ul_style, lis))


def sections_block():
    d = json.load(io.open(CATALOG, encoding='utf-8'))
    secs = sorted(d['sections'], key=lambda s: s.get('n') or 0)
    items = [('/catalog/s/' + s['slug'], '%s. %s' % (ar(s.get('n') or 0), s['title'])) for s in secs]
    if os.path.exists(os.path.join('assistants', 'index.html')):
        items.append(('/assistants/', 'مساعدو المكتبة — ١٤ مساعدًا متخصصًا'))
    return block('كل الأقسام (%s)' % ar(len(secs)),
                 'فهرس كامل: كل قسم بصفحته، ومن صفحة القسم توصل لكل سجلاته.',
                 ('/sections', 'فهرس الأقسام الكامل'), items, 'كل الأقسام', cls='sec-index-list')


def dir_block(page_dir, label, lead, skip=()):
    items = []
    for name in sorted(os.listdir(page_dir)):
        p = os.path.join(page_dir, name)
        if not os.path.isdir(p) or name in skip:
            continue
        idx = os.path.join(p, 'index.html')
        if not os.path.exists(idx):
            continue
        items.append(('/%s/%s/' % (page_dir, name), title_of(idx, name)))
    if not items:
        return None
    return block('%s (%s)' % (label, ar(len(items))), lead, None, items, label)


SECTION = re.compile(r'<section class="block" id="static-index">.*?</section>\n?', re.S)


def strip_markers(h):
    """يشيل علامات المولّد القديمة بس — المحتوى اللي حواليها مايتلمسش."""
    return h.replace(START + '\n', '').replace(START, '').replace(END + '\n', '').replace(END, '')


def upsert(path, new, anchor):
    """البلوك بيتستبدل في مكانه لو موجود، وإلا بيتحط جوه <main> في أول المحتوى.

    (١ يناير ٢٠٢٧) البلوك كان بيتحط قبل </body> أو </main> بعلامات، و
    `unify_library_shell` بيحط هيرو المكتبة على نفس النقطة — فكان بيقع جوه
    العلامات ويتشال في التشغيل اللي بعده (laws/index.html فقد الـh1 والهيرو
    وبوابة هوية المكتبات وقعت). دلوقتي مفيش علامات بتلف محتوى حد تاني:
    السكشن بيتعرف بالـid، والاستبدال على نفسه بس.
    """
    h = strip_markers(io.open(path, encoding='utf-8').read())
    if SECTION.search(h):
        out = SECTION.sub(lambda _: new + '\n', h, count=1)
    else:
        m = re.search(anchor, h)
        if not m:
            raise SystemExit('FAIL: مش لاقي نقطة الإدراج في %s' % path)
        out = h[:m.end()] + '\n' + new + h[m.end():]
    return out, out != io.open(path, encoding='utf-8').read()


def main():
    check = '--check' in sys.argv
    jobs = []
    jobs.append(('index.html', sections_block(), r'<span id="sections"[^>]*></span>'))
    b = dir_block('laws', 'كل القوانين', 'كل صفحة قانون بصفحتها، بلا وسيط.', skip=('assets',))
    if b:
        jobs.append(('laws/index.html', b, r'<main[^>]*>'))
    b = dir_block('edu', 'كل صفحات التعليم', 'كل صفحة تعليم بصفحتها، بلا وسيط.', skip=('assets',))
    if b:
        jobs.append(('edu/index.html', b, r'<main[^>]*>'))
    bad = 0
    for path, blk, anchor in jobs:
        if not os.path.exists(path):
            continue
        out, changed = upsert(path, blk, anchor)
        if check:
            if changed:
                print('FAIL %s مش مطابق للمولّد — شغّل: python3 tools/gen_static_index_links.py' % path)
                bad += 1
        else:
            if changed:
                io.open(path, 'w', encoding='utf-8').write(out)
                print('wrote %s' % path)
            else:
                print('OK %s (مطابق)' % path)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
