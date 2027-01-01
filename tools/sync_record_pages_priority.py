#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني `data/record_pages_priority.json` — قائمة أولويات صفحات `/r/` — من البيانات.

الملف مشتق بالكامل: **كل سجل في المكتبة + كل صفحة `/r/` موجودة**. القسم واسمه
العربي بيتأخدوا من صفحة `/r/` المنشورة نفسها (الـbreadcrumb)، ولو السجل جديد
وملوش صفحة، من `catalog/data/catalog.json` (`sections[].slug/title`).

قبل كده الملف كان مكتوب بإيد: أول دفعة بتضيف مورد في المكتبة كانت بتوقف
`check_derived` («ناقص سجل من المكتبة») والسلسلة تستنى حد يفتكر يعدّل الملف.

  python3 tools/sync_record_pages_priority.py            # يكتب الملف
  python3 tools/sync_record_pages_priority.py --check     # 0 = مطابق · 1 = محتاج تحديث
"""
import glob
import json
import os
import re
import sys

CANON = 'data/canonical.json'
CATALOG = 'catalog/data/catalog.json'
OUT = 'data/record_pages_priority.json'
BREADCRUMB = re.compile(r'catalog/s/([a-z0-9-]+)">([^<]+)</a> ›')
# قيمة زي «24» مش اسم قسم — دي بقايا ملف مكتوب بإيد، وبتطلع في breadcrumb الزائر
JUNK = re.compile(r'^[\s\d٠-٩]+$')


def build():
    # 1) الصفحات المنشورة: المعرّف + القسم + اسمه العربي
    page_sec = {}
    for f in glob.glob('r/*.html'):
        rid = os.path.basename(f)[:-5]
        page_sec[rid] = None
        try:
            t = open(f, encoding='utf-8', errors='ignore').read()
        except OSError:
            continue
        m = BREADCRUMB.search(t)
        if m and not JUNK.match(m.group(2)):
            page_sec[rid] = (m.group(1), m.group(2))
        elif m:
            page_sec[rid] = (m.group(1), None)      # القسم مقروء والاسم تالف

    # 2) أسماء الأقسام من الفهرس (للسجلات الجديدة اللي لسه ملهاش صفحة)
    sec_title = {}
    try:
        cat = json.load(open(CATALOG, encoding='utf-8'))
        for s in cat.get('sections') or []:
            if s.get('slug') and s.get('title'):
                sec_title[s['slug']] = s['title']
    except OSError:
        pass

    # 2ب) اسم عربي لكل قسم: من صفحاته المنشورة الأول، وإلا من عنوان المكتبة
    ar_votes = {}
    for slug, ar in (v for v in page_sec.values() if v and v[1]):
        ar_votes.setdefault(slug, {}).setdefault(ar, 0)
        ar_votes[slug][ar] += 1
    lib_title = {}
    canon0 = json.load(open(CANON, encoding='utf-8'))
    for s in canon0['views']['library'].get('sections') or []:
        lib_title[s['id']] = re.sub(r'^مكتبة\s+', '', s.get('title') or '')

    def ar_for(slug):
        if slug in ar_votes:
            return max(ar_votes[slug].items(), key=lambda kv: kv[1])[0]
        return lib_title.get(slug) or sec_title.get(slug) or slug

    # 3) سجلات المكتبة وترتيبها
    canon = canon0
    lib = {e['eid']: (e.get('views') or {}).get('library') for e in canon['entries']}
    lib = {k: v for k, v in lib.items() if v}

    # (٣١ ديسمبر ٢٠٢٦) سجلات الفهرس اللي مش في عرض المكتبة (٥٨٨ سجل) كانت
    # مابتدخلش القائمة خالص، فالمولّد عمره ما شافها — ٣٨٦ صفحة /r/ ناقصة
    # (/r/AI-217 مثلًا). القسم بيتجاب من secn (رقم القسم) ← slug، والاسم من
    # عنوان القسم. مكتبة السجلات دي فهرس مش مكتبة، فبناخد الاسم من الفهرس.
    cat_sections = []
    try:
        cat = json.load(open(CATALOG, encoding='utf-8'))
        cat_sections = cat.get('sections') or []
        for r in cat.get('records') or []:
            rid, n = r.get('id'), r.get('secn')
            # (١ يناير ٢٠٢٧) الشرط كان بيتخطّى أي معرّف موجود في page_sec حتى لو
            # قسمه مقروء فاضي (صفحة /r/ اتعملت قبل ما صفحة القسم تتولد، فالـcrumb
            # بيشاور على /catalog/ مش /catalog/s/<slug>). النتيجة: ٦٨ سجل من
            # الأقسام الجديدة عمرهم ما دخلوا القائمة، والمزامنة بتقارن الملف
            # بنفسه فبتقول «مطابق». الشرط بقى: نتخطّى بس لو فيه slug فعلي.
            have_slug = bool((page_sec.get(rid) or (None,))[0]) if page_sec.get(rid) else False
            if not rid or rid in lib or have_slug:
                continue
            if isinstance(n, int) and 1 <= n <= len(cat_sections):
                s = cat_sections[n - 1]
                page_sec[rid] = (s.get('slug') or '', s.get('title'))
            else:
                # (١ يناير ٢٠٢٧) السجلات الجديدة بتيجي بـ`sec` (المفتاح) من غير
                # `secn`، فكانت بتتخطّي هنا: ٦٨ سجل مالهمش أولوية، وبوابة
                # «صفحة /r/ مش في قائمة الأولويات» وقفت النشر. المفتاح بديل كافٍ.
                key = r.get('sec')
                hit = next((x for x in cat_sections if x.get('key') == key), None)
                if hit:
                    page_sec[rid] = (hit.get('slug') or '', hit.get('title'))
    except (OSError, ValueError):
        pass

    # 2ج) سجلات الفهرس اللي مش في عرض المكتبة ومش في كتالوج المكتبة كمان:
    # زي DATA-0011…0018 اللي دخلوا canonical وبس. من غير الخطوة دي المولّد
    # مايشوفهمش، وصفحتهم تبقى ٤٠٤ (حصل ٣١ ديسمبر ٢٠٢٦). القسم بيتجاب من
    # `views.catalog.sec` بعد ما نتعلمه من السجلات اللي ليها صفحة فعلًا.
    sec_slug = {}
    for e in canon['entries']:
        cat_view = (e.get('views') or {}).get('catalog') or {}
        sec_code = cat_view.get('sec')
        page = page_sec.get(e['eid'])
        if sec_code and page and page[0]:
            sec_slug.setdefault(sec_code, page[0])
    for e in canon['entries']:
        rid = e['eid']
        if rid in page_sec or rid in lib:
            continue
        cat_view = (e.get('views') or {}).get('catalog') or {}
        slug = sec_slug.get(cat_view.get('sec'))
        if not slug:
            continue
        page_sec[rid] = (slug, ar_for(slug))

    records = []
    for rid in sorted(set(lib) | set(page_sec)):
        if page_sec.get(rid):
            slug, ar = page_sec[rid]
            ar = ar or ar_for(slug)
        elif rid in lib:
            slug = lib[rid].get('s') or ''
            ar = ar_for(slug)
        else:
            continue                      # صفحة بقسم مش مقروء ومش في المكتبة — منلمسهاش
        records.append({'id': rid, 'section': slug, 'section_ar': ar})
    return {'records': records}


def main(argv):
    check = '--check' in argv
    data = build()
    text = json.dumps(data, ensure_ascii=False, indent=1)
    old = None
    if os.path.exists(OUT):
        old = open(OUT, encoding='utf-8').read()
    if check:
        if old is None:
            print('FAIL: %s مش موجود' % OUT)
            return 1
        if old != text:
            try:
                olds = {r['id'] for r in json.loads(old)['records']}
            except Exception:
                olds = set()
            news = {r['id'] for r in data['records']}
            print('FAIL: %s محتاج تحديث — ناقص %d (%s) · زايد %d (%s)'
                  % (OUT, len(news - olds), ', '.join(sorted(news - olds)[:5]) or '—',
                     len(olds - news), ', '.join(sorted(olds - news)[:5]) or '—'))
            return 1
        print('OK: %s مطابق للبيانات (%d سجل)' % (OUT, len(data['records'])))
        return 0
    if old != text:
        open(OUT, 'w', encoding='utf-8').write(text)
        print('اتكتب %s — %d سجل' % (OUT, len(data['records'])))
    else:
        print('OK: %s مطابق أصلًا (%d سجل)' % (OUT, len(data['records'])))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
