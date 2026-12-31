#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني /paths من data/learning_paths.json + موارد المكتبة الحقيقية.

كل خطوة في المسار مورد موجود في المكتبة، بيتختار من (القسم، التصنيف الفرعي)
بترتيب ثابت: الأحدث فحصًا للرابط أولًا، وبعدها المعرّف. يعني الخطوة مكتوبة
بالإيد، لكن **المورد** جاي من البيانات — لو مورد اتشال من المكتبة، الخطوة
بتختفي معاه، ولو قسم اتقفل المسار بيفضل باللي موجود.

الشرح لكل مسار مكتوب تحريريًا في الملف، ومفيش نص بيتولد من غير مصدر.

    python3 tools/gen_paths_page.py .           # يكتب paths.html
    python3 tools/gen_paths_page.py . --check   # يقارن بس
"""
import html
import io
import json
import os
import re
import sys

PATHS_JSON = 'data/learning_paths.json'
RESOURCES = 'resources.json'
OUT = 'paths.html'
AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')

SECTIONS_AR = {}   # id -> title (من resources.json)


def esc(s):
    return html.escape(str(s or ''), quote=True)


def ar(n):
    return str(n).translate(AR)


def load(root):
    res = json.load(io.open(os.path.join(root, RESOURCES), encoding='utf-8'))
    paths = json.load(io.open(os.path.join(root, PATHS_JSON), encoding='utf-8'))
    for s in res.get('sections') or []:
        SECTIONS_AR[s.get('id')] = s.get('title')
    return res.get('resources') or [], paths.get('paths') or []


def pick(records, section, sub, take):
    """سجلات (قسم، تصنيف) بترتيب ثابت: الأحدث فحصًا ثم المعرّف."""
    cands = [r for r in records
             if r.get('s') == section and r.get('c') == sub
             and r.get('u') and str(r.get('u')).startswith('http')]
    cands.sort(key=lambda r: (str(r.get('chk') or ''), r.get('id') or ''), reverse=True)
    return cands[:take]


def step_html(i, r):
    return ('<li class="pstep"><span class="pnum">%s</span><div class="pbody">'
            '<h3>%s</h3><p class="pwhy">%s</p><p class="pmeta"><span class="tag">%s</span> '
            '<a href="%s" target="_blank" rel="noopener noreferrer nofollow">افتح المورد ↗</a>'
            '</p></div></li>' % (ar(i), esc(r.get('n')), esc(r.get('d')), esc(r.get('t')),
                                 esc(r.get('u'))))


def lib_href(section, root='.'):
    """لينك صفحة القسم الحقيقي.

    `lit` و`books` صفحاتهم أدلة (`lit/index.html` · `books/index.html`)، وباقي
    الأقسام صفحات مسطّحة (`ai.html`). المولّد كان بيلزق `.html` على الاتنين،
    فـ`/lit.html` بيرجع ٤٠٤ (main قاسها ٣١ ديسمبر). بنسأل القرص مش بنفترض.
    """
    sec = (section or '').strip()
    if not sec:
        return ''
    if os.path.exists(os.path.join(root, sec, 'index.html')):
        return sec + '/'
    return sec + '.html'


def path_html(p, records):
    steps, seen = [], set()
    for rule in p.get('steps') or []:
        sec = rule.get('section') or p.get('section')
        for r in pick(records, sec, rule.get('sub'), int(rule.get('take') or 1)):
            if r.get('id') in seen:
                continue
            seen.add(r.get('id'))
            steps.append(r)
    if not steps:
        return ''
    lis = ''.join(step_html(i + 1, r) for i, r in enumerate(steps))
    return ('<section class="block path-block" id="%s"><div class="wrap">'
            '<div class="sec-head sec-head--home"><div><h2>%s<span>Learning path</span></h2>'
            '<p>%s</p></div><a class="more" href="%s">كل مكتبة القسم · Library</a></div>'
            '<ol class="path-list">%s</ol></div></section>'
            % (esc(p.get('id')), esc(p.get('title')), esc(p.get('intro')),
               esc(lib_href(p.get('section'))), lis))


def build(root):
    records, paths = load(root)
    page = io.open(os.path.join(root, OUT), encoding='utf-8').read()
    head_end = page.find('</section>', page.find('<section class="block paths-intro"'))
    tail_start = page.find('</main>', head_end)
    if head_end < 0 or tail_start < 0:
        raise SystemExit('paths.html: مش لاقي حدود الهيرو/الـmain')
    head_end += len('</section>')
    blocks = [path_html(p, records) for p in paths]
    blocks = [b for b in blocks if b]
    return page[:head_end] + '\n' + '\n'.join(blocks) + '\n' + page[tail_start:]


def main(argv):
    args = [a for a in argv[1:] if not a.startswith('--')]
    root = args[0] if args else '.'
    check = '--check' in argv
    new = build(root)
    p = os.path.join(root, OUT)
    cur = io.open(p, encoding='utf-8').read()
    if check:
        ok = cur == new
        print('PASS paths.html مطابق للمسارات والبيانات' if ok
              else 'FAIL paths.html قديم — شغّل tools/gen_paths_page.py')
        return 0 if ok else 1
    if cur == new:
        print('paths.html مطابق أصلًا')
        return 0
    io.open(p, 'w', encoding='utf-8').write(new)
    n = len(re.findall(r'class="pstep"', new))
    print('wrote paths.html — %d مسار · %d خطوة' % (new.count('class="block path-block"'), n))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
