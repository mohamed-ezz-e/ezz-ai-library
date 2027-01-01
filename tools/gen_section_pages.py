#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ينشئ صفحة `catalog/s/<slug>.html` لأي قسم في الفهرس مالهوش صفحة.

ليه (١ يناير ٢٠٢٧): الدفعتين الجديدتين ضافوا ٧ أقسام (٢٨-٣٤)، فدخلت ٦٨ سجلات
الفهرس وصفحاتها /r/ بقت **يتيمة** — مفيش صفحة قسم بتوصلها. `prerender_lists`
بيملأ صفحات موجودة بس (`if not os.path.exists(page): continue`)، فمحدش كان
بينشئ الصفحة نفسها. الأداة دي بتعملها من صفحة قسم منشورة، وبتستبدل اللي
بيخص القسم بس.

  python3 tools/gen_section_pages.py          # ينشئ الناقص
  python3 tools/gen_section_pages.py --check  # يفشل لو فيه قسم بلا صفحة
"""
import html
import io
import json
import os
import re
import sys

CATALOG = os.path.join('catalog', 'data', 'catalog.json')
DONOR = os.path.join('catalog', 's', 'ai.html')


def ar(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))


def build(tpl, sec, total):
    slug = sec['slug']
    title = sec['title']
    desc = (sec.get('desc') or '').strip()
    key = sec['key']
    page_title = '%s — الفهرس الشامل | مكتبة عز' % title

    out = tpl
    out = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % html.escape(page_title), out, count=1)
    out = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + html.escape(desc) + m.group(2), out, count=1)
    out = re.sub(r'(<meta property="og:title" content=")[^"]*(")', lambda m: m.group(1) + html.escape(page_title) + m.group(2), out, count=1)
    out = re.sub(r'(<meta property="og:description" content=")[^"]*(")', lambda m: m.group(1) + html.escape(desc) + m.group(2), out, count=1)
    out = re.sub(r'(<link rel="canonical" href=")[^"]*(")', lambda m: m.group(1) + 'https://ezz-library.pages.dev/catalog/s/' + slug + m.group(2), out, count=1)
    out = out.replace('data-section="AI"', 'data-section="%s"' % key)
    out = re.sub(r'class="lib-ai"', 'class="lib-%s"' % slug, out, count=1)
    out = re.sub(r'(<span class="kicker" id="secNum" data-total=")[^"]*(">)القسم [^<]*<', lambda m: m.group(1) + str(total) + m.group(2) + 'القسم %s من %s<' % (ar(sec.get('n') or 0), ar(total)), out, count=1)
    out = re.sub(r'(<h1 id="secTitle">)[^<]*(</h1>)', lambda m: m.group(1) + html.escape(title) + m.group(2), out, count=1)
    out = re.sub(r'(<p class="sub" id="secDesc">)[^<]*(</p>)', lambda m: m.group(1) + html.escape(desc) + m.group(2), out, count=1)
    # الـJSON-LD: بدّل اسم القسم القديم بالجديد
    out = out.replace('الذكاء الاصطناعي وأدواته وتطبيقاته', title)
    # البطاقات: prerender_lists بيملأها. لازم نقفل الوسم بالمطابقة المتداخلة،
    # لأن regex غير جشِع بيقف عند أول </div> (جوه أول كارت) ويسيب باقي كروت
    # القسم المانح في الصفحة الجديدة.
    out = strip_div(out, '<div class="recs" id="recs">')
    return out


def strip_div(text, opener):
    """يفرّغ محتوى أول <div ...> بادئته opener ويسيب الوسم نفسه."""
    i = text.find(opener)
    if i < 0:
        return text
    j = i + len(opener)
    depth = 1
    while j < len(text) and depth > 0:
        nxt_open = text.find('<div', j)
        nxt_close = text.find('</div>', j)
        if nxt_close < 0:
            return text
        if 0 <= nxt_open < nxt_close:
            depth += 1
            j = nxt_open + 4
        else:
            depth -= 1
            j = nxt_close + 6
    return text[:i + len(opener)] + text[j - 6:]

def main(root='.', check=False):
    cat = json.load(io.open(os.path.join(root, CATALOG), encoding='utf-8'))
    secs = cat.get('sections') or []
    total = len(secs)
    missing = [s for s in secs if s.get('slug') and not os.path.exists(
        os.path.join(root, 'catalog', 's', '%s.html' % s['slug']))]
    if check:
        if missing:
            print('FAIL: %d قسم بلا صفحة: %s' % (len(missing), ' · '.join(s['slug'] for s in missing)))
            return 1
        print('OK: كل الأقسام (%d) ليها صفحة' % total)
        return 0
    if not missing:
        print('كل الأقسام ليها صفحة (%d)' % total)
        return 0
    tpl = io.open(os.path.join(root, DONOR), encoding='utf-8').read()
    for s in missing:
        p = os.path.join(root, 'catalog', 's', '%s.html' % s['slug'])
        io.open(p, 'w', encoding='utf-8').write(build(tpl, s, total))
        print('  + catalog/s/%s.html — %s' % (s['slug'], s['title']))
    print('اتعمل %d صفحة قسم' % len(missing))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else '.',
                  '--check' in sys.argv))
