#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the literature library (/lit/) from the canonical database.

  python3 tools/gen_lit.py            # write lit/*.html + lit.css + lit.js
  python3 tools/gen_lit.py --check    # fail if the pages are out of date

Source of truth: data/canonical.json, entries whose library view sits in the
"lit" section. Nothing here is typed by hand except the interface copy; every
card, count, country and language comes from the records themselves.
"""
import html
import json
import re as _re
import os
import re
import sys

CANON = 'data/canonical.json'
GEO = 'data/lit_geo.json'
STATS = 'data/stats.json'
OUT = 'lit'
SITE = 'https://ezz-library.pages.dev'
CSP = ("<meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'self'; script-src 'self' "
       "'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: https:; connect-src 'self'; "
       "font-src 'self' data:; object-src 'none'; base-uri 'self'; form-action 'self'\">")
AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
RIGHTS_AR = {'pd': 'ملك عام', 'cc': 'رخصة مفتوحة', 'licensed': 'مرخص — إتاحة من الناشر',
             'read-only': 'قراءة من المصدر فقط', 'protected': 'محمي'}
RIGHTS_CLS = {'pd': 'r-pd', 'cc': 'r-cc', 'licensed': 'r-lic', 'read-only': 'r-read', 'protected': 'r-prot'}
SUBS_EN = {'novels': 'World Novels', 'stories': 'Short Stories', 'arabic': 'Arabic Literature', 'poetry': 'Poetry', 'classics': 'Classics', 'contemporary': 'Contemporary', 'thought': 'Thought & Philosophy', 'culture': 'Culture & Civilisations', 'folklore': 'Folklore & Myths', 'drama': 'Drama', 'children': 'Children & YA', 'memoir': 'Memoir', 'travel': 'Travel Writing', 'translated': 'Translated Literature', 'criticism': 'Criticism', 'writing': 'Writing & Craft', 'awards': 'Awards & Authors', 'journals': 'Literary Journals', 'audio': 'Audiobooks', 'heritage': 'Heritage & Manuscripts'}
AUD_AR = {'all': 'لكل الأعمار', 'children': 'أطفال', 'youth': 'ناشئة'}
LVL_AR = {'easy': 'مبتدئ', 'mid': 'متوسط', 'high': 'متقدم'}


def ar(n):
    return str(n).translate(AR)


def esc(s):
    return html.escape(str(s or ''), quote=True)


def load(p):
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def records(canon):
    out = []
    for e in canon['entries']:
        lv = e['views'].get('library') or {}
        if lv.get('s') != 'lit':
            continue
        cv = e['views'].get('catalog') or {}
        r = dict(cv)
        r['id'] = e['eid']
        r['lib'] = lv
        r['rights_code'] = cv.get('rights_code') or 'pd'
        r['sub'] = cv.get('lit') or lv.get('c')
        out.append(r)
    order = {eid: i for i, eid in enumerate(canon['views']['library']['order'])}
    out.sort(key=lambda r: order.get(r['id'], 0))
    return out


def card(r, geo_c, geo_l):
    rt = r['rights_code']
    dl = r.get('download')
    links = ['<a class="btn read" href="%s" target="_blank" rel="noopener noreferrer">اقرأ على المصدر</a>' % esc(r['read_url'] or r['url'])]
    if dl == 'source':
        links.append('<a class="btn dl" href="%s" target="_blank" rel="noopener noreferrer">تحميل من المصدر</a>' % esc(r['source_url'] or r['url']))
    elif rt in ('read-only', 'protected'):
        links.append('<span class="btn off" title="العمل غير متاح للتحميل من مصدره">لا تحميل — قراءة على المصدر</span>')
    meta = []
    meta.append('<span class="chip">%s</span>' % esc(geo_c.get(r.get('country'), r.get('country_ar') or 'عالمي')))
    meta.append('<span class="chip">%s</span>' % esc(geo_l.get(r.get('lang'), r.get('lang_ar') or '')))
    if r.get('genre'):
        meta.append('<span class="chip">%s</span>' % esc(r['genre']))
    if r.get('date'):
        meta.append('<span class="chip dim">%s</span>' % esc(r['date']))
    meta.append('<span class="chip %s">%s</span>' % (RIGHTS_CLS.get(rt, 'r-pd'), RIGHTS_AR.get(rt, rt)))
    return """<article class="lcard" data-country="%s" data-lang="%s" data-rights="%s" data-sub="%s" data-aud="%s" data-lvl="%s" data-dl="%s">
  <div class="lc-top"><h3>%s</h3><p class="lc-en">%s</p></div>
  <p class="lc-author">%s%s</p>
  <div class="lc-meta">%s</div>
  <p class="lc-desc">%s</p>
  <details class="lc-more"><summary>بيانات العمل والحقوق</summary>
    <dl>
      <div><dt>المؤلف</dt><dd>%s</dd></div>
      %s
      <div><dt>الدولة / الثقافة</dt><dd>%s</dd></div>
      <div><dt>اللغة الأصلية</dt><dd>%s</dd></div>
      %s
      <div><dt>التصنيف الأدبي</dt><dd>%s</dd></div>
      <div><dt>تاريخ النشر الأصلي</dt><dd>%s</dd></div>
      <div><dt>الصيغة المتاحة</dt><dd>%s</dd></div>
      <div><dt>نوع الإتاحة والترخيص</dt><dd>%s</dd></div>
      <div><dt>ملاحظات الحقوق</dt><dd>%s</dd></div>
      <div><dt>المصدر</dt><dd><a href="%s" target="_blank" rel="noopener noreferrer">%s</a></dd></div>
      <div><dt>آخر مراجعة للرابط</dt><dd>%s</dd></div>
      <div><dt>الجمهور / المستوى</dt><dd>%s · %s</dd></div>
    </dl>
    <p class="lc-bio"><b>نبذة عن المؤلف:</b> %s</p>
  </details>
  <div class="lc-links">%s</div>
</article>""" % (
        esc(r.get('country')), esc(r.get('lang')), esc(rt), esc(r.get('sub')), esc(r.get('audience') or 'all'),
        esc(r.get('level') or 'mid'), esc(dl or 'none'),
        esc(r.get('name')), esc(r.get('en')), esc(r.get('author')),
        (' · ' + esc(r['translator'])) if r.get('translator') else '',
        ''.join(meta), esc(r.get('desc')), esc(r.get('author')), 
        ('<div><dt>المترجم</dt><dd>%s</dd></div>' % esc(r['translator'])) if r.get('translator') else '',
        esc(r.get('country_ar') or geo_c.get(r.get('country'), '')),
        esc(geo_l.get(r.get('orig_lang'), r.get('orig_lang') or '')),
        ('<div><dt>لغة الترجمة</dt><dd>%s</dd></div>' % esc(geo_l.get(r.get('trans_lang'), r.get('trans_lang') or ''))) if r.get('trans_lang') else '',
        esc(r.get('genre')), esc(r.get('date')), esc(r.get('format')), RIGHTS_AR.get(rt, rt),
        esc(r.get('rights_note')), esc(r.get('source_url')), esc(r.get('source_name')),
        esc(r.get('review') or r.get('checked')), AUD_AR.get(r.get('audience'), 'لكل الأعمار'),
        LVL_AR.get(r.get('level'), 'متوسط'), esc(r.get('about_author')), ''.join(links))


def head(title, desc, path, canon_url, up='../'):
    out = """<!doctype html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8">
%s
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s</title>
<meta name="description" content="%s">
<meta name="theme-color" content="#0A1A33">
<meta property="og:type" content="website">
<meta property="og:title" content="%s">
<meta property="og:description" content="%s">
<meta property="og:url" content="%s">
<meta property="og:site_name" content="مكتبة عز للذكاء الاصطناعي">
<meta property="og:locale" content="ar_EG">
<meta property="og:image" content="%s/og/lit.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="%s">
<link rel="icon" href="%slogo.svg" type="image/svg+xml">
<link rel="stylesheet" href="%sfonts.css">
<link rel="stylesheet" href="%sstyle.css">
<link rel="stylesheet" href="%slit.css">
</head><body data-page="lit">""" % (
        CSP, esc(title), esc(desc), esc(title), esc(desc), canon_url, canon_url, SITE,
        up, up, up, path)
    # the %s order above drifted once and every lit page ended up canonicalised to the
    # site root; the canonical is set from canon_url explicitly so it cannot drift again.
    out = _re.sub(r'<link rel="canonical" href="[^"]*">',
                  '<link rel="canonical" href="%s">' % canon_url, out, count=1)
    return out


def nav(path, cur, up='../'):
    items = [(up + 'index.html', 'الرئيسية', 'home'), (path + 'index.html', 'مكتبة الأدب', 'lit'),
             (path + 'countries.html', 'الدول', 'countries'), (path + 'languages.html', 'اللغات', 'languages'),
             (path + 'rights.html', 'الحقوق', 'rights'), (path + 'assistant.html', 'المساعد الأدبي', 'assistant'), (up + 'catalog/index.html', 'الفهرس الشامل', 'catalog'),
             (up + 'search.html', 'بحث المكتبة', 'search')]
    links = ''.join('<a href="%s"%s>%s</a>' % (h, ' aria-current="page"' if k == cur else '', t) for h, t, k in items)
    return """<a class="skip" href="#main">تخطي إلى المحتوى</a>
<header class="hdr"><div class="wrap hdr-in">
  <a class="brand" href="%sindex.html" aria-label="مكتبة عز"><img src="%slogo.svg" alt="" width="40" height="40">
    <span class="brand-t"><strong>مكتبة عز <span>الشاملة</span></strong><small>مكتبة الأدب والفكر والثقافة والإبداع</small></span></a>
  <nav class="nav" aria-label="التنقل">%s</nav>
</div></header>""" % (up, up, links)


def footer(path, stats, up='../'):
    return """<footer class="ftr"><div class="wrap ftr-in">
  <div>مكتبة الأدب والفكر والثقافة والإبداع · مكتبة عز للذكاء الاصطناعي</div>
  <div class="fl"><a href="%sindex.html">المكتبة</a><a href="%srights.html">الحقوق والإبلاغ</a>
  <a href="%sreport.html">أبلغ عن مشكلة</a>
  <a href="https://t.me/Ezz_library" target="_blank" rel="noopener noreferrer">تابع القناة</a></div>
  <div class="copy">آخر مراجعة موثقة للروابط: <b data-stat="lit.last_check_ar" data-stat-fmt="ar">%s</b></div>
</div></footer>
<script src="%sstats.js" defer></script>
<script src="%sa11y.js" defer></script>
<script src="%slit.js" defer></script>
</body></html>""" % (path, path, up, esc(stats.get('lit', {}).get('last_check_ar', '')), up, up, path)


def toolbar(subs, countries, langs, show_sub=True):
    o = ['<form class="lbar" id="litbar" onsubmit="return false">',
         '<input type="search" id="lq" placeholder="ابحث في العنوان أو المؤلف أو النبذة…" aria-label="بحث">']
    if show_sub:
        o.append('<select id="fsub" aria-label="القسم"><option value="">كل الأقسام</option>%s</select>'
                 % ''.join('<option value="%s">%s</option>' % (s['id'], esc(s['title'])) for s in subs))
    o.append('<select id="fc" aria-label="الدولة"><option value="">كل الدول</option>%s</select>'
             % ''.join('<option value="%s">%s</option>' % (c, esc(n)) for c, n in countries))
    o.append('<select id="fl" aria-label="اللغة"><option value="">كل اللغات</option>%s</select>'
             % ''.join('<option value="%s">%s</option>' % (c, esc(n)) for c, n in langs))
    o.append('<select id="fr" aria-label="نوع الإتاحة"><option value="">كل أنواع الإتاحة</option>'
             '<option value="pd">ملك عام</option><option value="cc">رخصة مفتوحة</option>'
             '<option value="licensed">مرخص من الناشر</option><option value="read-only">قراءة من المصدر فقط</option></select>')
    o.append('<select id="fa" aria-label="الجمهور"><option value="">كل الأعمار</option><option value="children">أطفال</option>'
             '<option value="youth">ناشئة</option><option value="all">للكبار</option></select>')
    o.append('<select id="fd" aria-label="التحميل"><option value="">قراءة وتحميل</option><option value="yes">فيه تحميل من المصدر</option><option value="no">قراءة فقط</option></select>')
    o.append('<button type="button" id="freset" class="btn ghost">إعادة ضبط</button>')
    o.append('<span class="lcount" id="lcount" aria-live="polite"></span></form>')
    return ''.join(o)


def sub_counts(recs, subs):
    c = {}
    for r in recs:
        c[r['sub']] = c.get(r['sub'], 0) + 1
    return c


def build_index(recs, subs, geo, stats, geo_c, geo_l):
    sc = sub_counts(recs, subs)
    countries = sorted({r['country'] for r in recs if r.get('country')})
    langs = sorted({r['lang'] for r in recs if r.get('lang')})
    cl = [(c, geo_c.get(c, c)) for c in countries]
    ll = [(l, geo_l.get(l, l)) for l in langs]
    cards = ''.join(
        '<a class="sec-card" href="s/%s.html"><span class="n">القسم %s</span><h3>%s</h3><p class="en">%s</p>'
        '<span class="c">%s</span></a>' % (s['id'], ar(i + 1), esc(s['title']), esc(s['en']),
                                           ('%s مصدرًا' % ar(sc[s['id']])) if sc.get(s['id']) else 'قيد التعبئة')
        for i, s in enumerate(subs))
    regions = ''.join(
        '<a class="gate" href="countries.html#%s"><b>%s</b><span>%s دولة في الخريطة · %s ممثلة</span></a>'
        % (r['id'], esc(r['ar']), ar(len(r['countries'])),
           ar(len({c['code'] for c in r['countries']} & set(countries)))) for r in geo['regions'])
    langchips = ''.join('<a class="lchip" href="languages.html#%s">%s</a>' % (l, esc(n)) for l, n in ll)
    return (ar(len(subs)), ar(len(recs)), ar(len(countries)), ar(len(langs)), cards, regions, langchips, cl, ll)


def build_countries(recs, geo, geo_c, stats):
    per = {}
    for r in recs:
        per[r['country']] = per.get(r['country'], 0) + 1
    blocks = []
    for reg in geo['regions']:
        rows = []
        for c in reg['countries']:
            n = per.get(c['code'], 0)
            rows.append('<li class="%s"><a href="../index.html?country=%s#litgrid">%s</a><span>%s</span></li>'
                        % ('has' if n else 'zero', c['code'], esc(c['ar']),
                           ('%s مصدرًا' % ar(n)) if n else 'لا يوجد مصدر متحقق بعد'))
        blocks.append('<section class="sec" id="%s"><div class="wrap"><h2>%s</h2><p class="lead">%s دولة في الخريطة، والممثلة منها %s.</p><ul class="clist">%s</ul></div></section>'
                      % (reg['id'], esc(reg['ar']), ar(len(reg['countries'])),
                         ar(len({c['code'] for c in reg['countries']} & set(per))), ''.join(rows)))
    return blocks, per


def build_languages(recs, geo):
    per = {}
    for r in recs:
        per[r['lang']] = per.get(r['lang'], 0) + 1
    rows = []
    for l in geo['languages']:
        n = per.get(l['code'], 0)
        rows.append('<li class="%s" id="%s"><span class="nm">%s <em>%s</em></span><span>%s</span></li>'
                    % ('has' if n else 'zero', l['code'], esc(l['ar']), esc(l['native']),
                       ('%s مصدرًا' % ar(n)) if n else 'لا يوجد مصدر متحقق بعد'))
    return rows, per


def jsonld(items, name):
    """Structured data built only from the cards on the page."""
    import json as _j
    lst = [{"@type": "ListItem", "position": i + 1, "name": r.get('name', ''),
            "url": r.get('read_url') or r.get('url')} for i, r in enumerate(items[:60])]
    obj = {"@context": "https://schema.org", "@type": "ItemList", "name": name,
           "numberOfItems": len(items), "itemListElement": lst}
    return '<script type="application/ld+json">' + _j.dumps(obj, ensure_ascii=False) + '</script>'


def page_index(recs, subs, geo, stats, geo_c, geo_l):
    sc = sub_counts(recs, subs)
    countries = sorted({r['country'] for r in recs if r.get('country')})
    langs = sorted({r['lang'] for r in recs if r.get('lang')})
    cl = [(c, geo_c.get(c, c)) for c in countries]
    ll = [(l, geo_l.get(l, l)) for l in langs]
    cards = ''.join('<a class="sec-card" href="s/%s.html"><span class="n">القسم %s</span><h3>%s</h3>'
                    '<p class="en">%s</p><span class="c">%s</span></a>'
                    % (s['id'], ar(i + 1), esc(s['title']), esc(s['en']),
                       ('%s مصدرًا' % ar(sc[s['id']])) if sc.get(s['id']) else 'قيد التعبئة')
                    for i, s in enumerate(subs))
    regions = ''.join('<a class="gate" href="countries.html#%s"><b>%s</b><span>%s دولة في الخريطة · %s ممثلة</span></a>'
                      % (r['id'], esc(r['ar']), ar(len(r['countries'])),
                         ar(len({c['code'] for c in r['countries']} & set(countries)))) for r in geo['regions'])
    langchips = ''.join('<a class="lchip" href="languages.html#%s">%s</a>' % (l, esc(n)) for l, n in ll)
    last = esc(stats.get('lit', {}).get('last_check_ar', ''))
    body = nav('', 'lit') + """
<main id="main">
<section class="hero"><div class="wrap">
  <span class="kicker">مكتبة رئيسية · World Literature, Thought, Culture &amp; Creativity Library</span>
  <h1>مكتبة الأدب والفكر والثقافة والإبداع</h1>
  <p class="tagline">من حكايات الشعوب إلى إبداع الإنسان.. نافذتك على أدب العالم وثقافاته.</p>
  <p class="sub">نصوص وأعمال ومصادر أدبية وثقافية بلغات العالم، كل عمل برابط فُتح وتحقّق منه بتاريخ، ونوع إتاحة وترخيص مكتوب على بطاقته. مفيش نسخ كتب محمية على السيرفر ولا روابط تحميل مخالفة.</p>
  <div class="stats"><div class="stat"><b>%s</b><span>قسمًا أدبيًا</span></div>
  <div class="stat"><b>%s</b><span>مصدرًا متحققًا</span></div>
  <div class="stat"><b>%s</b><span>دولة / ثقافة</span></div>
  <div class="stat"><b>%s</b><span>لغة</span></div>
  <div class="stat"><b>%s</b><span>آخر تحقق</span></div></div>
</div></section>
<section class="sec"><div class="wrap"><h2>الأقسام العشرون</h2>
<p class="lead">كل قسم صفحة مستقلة بأعماله ومصادره. القسم المكتوب عليه «قيد التعبئة» لسه مفيش فيه مصدر متحقق، وما بنعلنش اكتمال قسم قبل التحقق الفعلي.</p>
<div class="secgrid">%s</div></div></section>
<section class="sec alt"><div class="wrap"><h2>اكتشف أدب وثقافة العالم</h2>
<p class="lead">دولة واحدة قد تضم لغات وثقافات كثيرة، واللغة الواحدة مشتركة بين دول كثيرة. الفلاتر بتتجمع مع بعض (دولة + لغة + نوع إتاحة) من غير تعارض.</p>
<div class="gates">%s</div><div class="langs">%s</div>
<p class="more"><a class="btn" href="countries.html">خريطة الدول كاملة</a> <a class="btn ghost" href="languages.html">كل اللغات</a></p>
</div></section>
<section class="sec"><div class="wrap"><h2>الأعمال والمصادر</h2>
<p class="lead">%s مصدرًا متحققًا اليوم. ابحث بالاسم أو المؤلف أو استخدم الفلاتر.</p>%s
<div class="grid" id="litgrid">%s</div>
<p class="empty" id="lempty" hidden>مفيش نتائج مطابقة للفلاتر دي.</p></div></section>
<section class="sec alt"><div class="wrap"><div class="note"><b>ضوابط الحقوق هنا:</b><ul>
<li>كل بطاقة فيها نوع الإتاحة والترخيص وتاريخ آخر مراجعة للرابط.</li>
<li>العمل المحمي: بيانات ونبذة أصلية ورابط الناشر فقط — مفيش نص كامل ولا زر تحميل.</li>
<li>التحميل من صفحة المصدر نفسه؛ مفيش ملف كتاب محفوظ على سيرفر المكتبة.</li>
<li>حقوق الترجمة منفصلة عن حقوق النص الأصلي وبتُفحص لوحدها.</li></ul>
<p><a class="btn" href="rights.html">سياسة الحقوق وآلية الإبلاغ</a></p></div></div></section>
</main>""" % (ar(len(subs)), ar(len(recs)), ar(len(countries)), ar(len(langs)), last, cards, regions, langchips,
              ar(len(recs)), toolbar(subs, cl, ll), ''.join(card(r, geo_c, geo_l) for r in recs)) + jsonld(recs, 'مكتبة الأدب والفكر والثقافة والإبداع')
    return head('مكتبة الأدب والفكر والثقافة والإبداع — مكتبة عز',
                'مكتبة أدبية وثقافية: %s مصدرًا متحققًا في %s قسمًا، بلغات العالم، بحقوق موثقة.' % (ar(len(recs)), ar(len(subs))),
                '', SITE + '/lit/') + body + footer('', stats)


def page_sub(sub, recs, subs, geo_c, geo_l, stats):
    mine = [r for r in recs if r['sub'] == sub['id']]
    cl = [(c, geo_c.get(c, c)) for c in sorted({r['country'] for r in mine})]
    ll = [(l, geo_l.get(l, l)) for l in sorted({r['lang'] for r in mine})]
    idx = [s['id'] for s in subs].index(sub['id']) + 1
    if mine:
        lead = '%s مصدرًا متحققًا في هذا القسم.' % ar(len(mine))
        grid = ''.join(card(r, geo_c, geo_l) for r in mine)
        bar = toolbar(subs, cl, ll, show_sub=False)
    else:
        lead = 'قيد التعبئة: لسه مفيش مصدر متحقق هنا. مش بنحط كتب وهمية ولا روابط تجريبية.'
        grid = ''
        bar = ''
    body = nav('../', 'lit', up='../../') + """
<main id="main"><section class="hero small"><div class="wrap">
<p class="crumb"><a href="../index.html">مكتبة الأدب</a> / القسم %s</p>
<h1>%s</h1><p class="en-sub">%s</p><p class="sub">%s</p></div></section>
<section class="sec"><div class="wrap">%s<div class="grid" id="litgrid">%s</div>
<p class="empty" id="lempty" %s>مفيش نتائج مطابقة.</p></div></section></main>""" % (
        ar(idx), esc(sub['title']), esc(sub['en']), esc(lead), bar, grid, '' if mine else 'hidden') + jsonld(mine, sub['title'])
    return head('%s — مكتبة الأدب' % sub['title'], '%s: %s' % (sub['title'], lead), '../',
                SITE + '/lit/s/%s' % sub['id'], up='../../') + body + footer('../', stats, up='../../')


def page_countries(recs, geo, stats):
    blocks, per = build_countries(recs, geo, {}, stats)
    body = nav('../', 'countries') + """<main id="main">
<section class="hero small"><div class="wrap"><h1>خريطة الدول والثقافات</h1>
<p class="sub">%s دولة في الخريطة، %s منها فيها مصدر متحقق. الخريطة تتوسع بإضافة صف في data/lit_geo.json — مفيش تعديل جذري في الكود.</p></div></section>
%s</main>""" % (ar(sum(len(r['countries']) for r in geo['regions'])), ar(len(per)), ''.join(blocks))
    return head('خريطة الدول والثقافات — مكتبة الأدب', 'الدول والثقافات الممثلة في مكتبة الأدب مع عدد المصادر المتحققة لكل دولة.', '../', SITE + '/lit/countries') + body + footer('../', stats)


def page_languages(recs, geo, stats):
    rows, per = build_languages(recs, geo)
    body = nav('../', 'languages') + """<main id="main">
<section class="hero small"><div class="wrap"><h1>اللغات</h1>
<p class="sub">%s لغة في الخريطة، %s منها فيها مصدر متحقق. اللغة قد تكون مشتركة بين دول، والدولة قد تضم لغات وثقافات — عشان كده الفلترة بالدولة واللغة مع بعض مش استبعاد لبعض.</p></div></section>
<section class="sec"><div class="wrap"><ul class="clist wide">%s</ul></div></section></main>""" % (
        ar(len(geo['languages'])), ar(len(per)), ''.join(rows))
    return head('اللغات — مكتبة الأدب', 'اللغات الممثلة في مكتبة الأدب وعدد المصادر المتحققة في كل لغة.', '../', SITE + '/lit/languages') + body + footer('../', stats)


def page_rights(recs, stats):
    from collections import Counter
    c = Counter(r['rights_code'] for r in recs)
    rows = ''.join('<tr><td>%s</td><td>%s</td></tr>' % (RIGHTS_AR[k], ar(c[k])) for k in ('pd', 'cc', 'licensed', 'read-only') if c.get(k))
    body = nav('../', 'rights') + """<main id="main">
<section class="hero small"><div class="wrap"><h1>الحقوق والإبلاغ</h1>
<p class="sub">كل عمل له سجل حقوق مكتوب على بطاقته، مبني على ما يصرّح به المصدر نفسه، ومعه تاريخ آخر مراجعة للرابط.</p></div></section>
<section class="sec"><div class="wrap"><h2>أنواع الإتاحة المستخدمة</h2>
<table class="rtab"><thead><tr><th>النوع</th><th>عدد الأعمال</th></tr></thead><tbody>%s</tbody></table>
<h2>قواعد ثابتة</h2><ul class="rules">
<li>مفيش نسخة كتاب محمي على سيرفر المكتبة، ومفيش رفع PDF/EPUB غير مصرح، ومفيش عرض نص كامل لعمل محمي.</li>
<li>العمل المحمي بياخد بيانات ببليوجرافية ونبذة من كتابتنا ورابط الناشر فقط.</li>
<li>وجود الكتاب على الإنترنت مش دليل إنه مجاني: الحقوق بتتفحص من بيان المصدر نفسه.</li>
<li>انتهاء الحقوق في دولة لا يعني انتهاءها في غيرها؛ البطاقة بتقول على أي أساس تم التصنيف.</li>
<li>الترجمة حق مستقل عن النص الأصلي: البطاقة بتفصل حقوق النص عن حقوق الترجمة والمترجم.</li>
<li>مفيش أغلفة أو صور مؤلفين أو ترجمات منسوخة بدون تحقق — عشان كده معظم البطاقات بدون صورة غلاف.</li>
<li>الترجمة الآلية (لو استُخدمت في أي مساعدة لاحقة) مش ترجمة أدبية احترافية، وبتُعلَن صريحة ولا تُنسب لمترجم.</li></ul>
<h2>الإبلاغ عن انتهاك أو رابط متعطل</h2>
<p>أي شكوى حقوق بتتفحص، والعمل بيتشال مؤقتًا من العرض خلال ٤٨ ساعة من التحقق، وبيتبلّغ صاحب المكتبة. استخدم <a href="../report.html">صفحة الإبلاغ</a> واختار نوع البلاغ «حقوق ملكية» أو «رابط لا يعمل» مع رابط الصفحة.</p>
<h2>المرجع القانوني</h2>
<p>قانون حماية الملكية الفكرية المصري ٨٢ لسنة ٢٠٠٢ وتعديلاته، والاتفاقيات الدولية المنشورة على <a href="https://www.wipo.int/wipolex/ar/legislation/details/1301" target="_blank" rel="noopener noreferrer">WIPO Lex — مصر ١٣٠١</a>. التصنيف على البطاقة وصفي وليس رأيًا قانونيًا.</p>
<h2>الأمن</h2><ul class="rules"><li>الصفحات بتشتغل تحت CSP صارم، بدون iframes خارجية وبدون أكواد خارجية.</li>
<li>مفيش رفع ملفات من الزوار، ومفيش جمع بيانات شخصية، ومفيش مفاتيح API في الواجهة.</li>
<li>كل رابط خارجي بيفتح في تاب جديد بـ rel="noopener noreferrer".</li></ul>
</div></section></main>""" % rows
    return head('الحقوق والإبلاغ — مكتبة الأدب', 'سياسة الحقوق وأنواع الإتاحة وآلية الإبلاغ في مكتبة الأدب.', '../', SITE + '/lit/rights') + body + footer('../', stats)
# -*- coding: utf-8 -*-
"""Appended to tools/gen_lit.py: the literary assistant page (phase 5)."""
ASSIST_CSS = """
.ai-wrap{display:grid;grid-template-columns:1.15fr .85fr;gap:16px;align-items:start}
.ai-panel{background:#fff;border:1px solid var(--lit-line);border-radius:14px;padding:16px}
.ai-panel h2{font-size:1.05rem;margin:0 0 10px;color:var(--lit-navy)}
.ai-modes{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:12px}
.ai-mode{background:#F1F5FA;border:1px solid var(--lit-line);border-radius:999px;padding:6px 11px;font-size:12px;font-weight:700;color:#3C4E66;cursor:pointer;font-family:inherit}
.ai-mode[aria-pressed="true"]{background:#0A1A33;color:#E7CE94;border-color:#0A1A33}
.ai-row{display:flex;gap:8px;flex-wrap:wrap}
.ai-row input{flex:1 1 260px;padding:11px 13px;border:1px solid var(--lit-line);border-radius:11px;font-family:inherit;font-size:14px}
.ai-out{margin-top:14px;display:flex;flex-direction:column;gap:10px}
.ai-answer{background:#F8FAFD;border:1px solid var(--lit-line);border-right:4px solid var(--lit-gold);border-radius:12px;padding:12px 14px;font-size:13.5px;line-height:1.95;color:#33465E;white-space:pre-wrap}
.ai-hint{font-size:12px;color:#6E819A;margin:8px 0 0}
.gloss dt{font-weight:800;color:var(--lit-navy);margin-top:10px}
.gloss dd{margin:2px 0 0;font-size:12.8px;line-height:1.85;color:#4A5F79}
.ai-rules{margin:10px 0 0;padding-inline-start:18px;font-size:12.5px;line-height:1.9;color:#5A6B82}
@media(max-width:900px){.ai-wrap{grid-template-columns:1fr}}
html[data-theme="dark"] .ai-panel,html[data-theme="dark"] .ai-answer{background:#121C2E;border-color:rgba(255,255,255,.12);color:#E9EEF7}
html[data-theme="dark"] .ai-mode{background:#16233A;color:#C8D3E2;border-color:rgba(255,255,255,.12)}
html[data-theme="dark"] .gloss dd,html[data-theme="dark"] .ai-rules{color:#C8D3E2}
"""

ASSIST_JS = r"""(function(){
  var D = window.LITAI || {records:[], glossary:{}, modes:{}};
  var q = document.getElementById('aiq'), out = document.getElementById('aiout'),
      mode = 'discover', go = document.getElementById('aigo'), hint = document.getElementById('aihint');
  var chips = [].slice.call(document.querySelectorAll('.ai-mode'));
  var AR = '٠١٢٣٤٥٦٧٨٩';
  function toAr(n){ return String(n).replace(/[0-9]/g, function(d){ return AR[+d]; }); }
  function norm(s){ return (s||'').toLowerCase().replace(/[أإآ]/g,'ا').replace(/[ىي]/g,'ي').replace(/ة/g,'ه').replace(/[\u064B-\u0652]/g,''); }
  chips.forEach(function(c){
    c.addEventListener('click', function(){
      mode = c.getAttribute('data-mode');
      chips.forEach(function(x){ x.setAttribute('aria-pressed', String(x === c)); });
      q.placeholder = c.getAttribute('data-ph') || q.placeholder;
      q.focus();
    });
  });
  function score(r, terms){
    var hay = norm([r.n, r.a, r.g, r.d, r.s, r.c, r.l].join(' ')), n = 0;
    terms.forEach(function(t){ if(t && hay.indexOf(t) >= 0) n += (t.length > 3 ? 2 : 1); });
    return n;
  }
  function matchRecords(text){
    var terms = norm(text).split(/[\s،,.:;؟!()«»"']+/).filter(function(t){ return t.length > 1; });
    var scored = D.records.map(function(r){ return {r:r, s:score(r, terms)}; })
      .filter(function(x){ return x.s > 0; })
      .sort(function(a,b){ return b.s - a.s; });
    return scored.slice(0, 6).map(function(x){ return x.r; });
  }
  function card(r){
    return '<article class="lcard"><div class="lc-top"><h3>'+r.n+'</h3><p class="lc-en">'+r.e+'</p></div>'+
      '<p class="lc-author">'+r.a+'</p><div class="lc-meta"><span class="chip">'+r.c+'</span>'+
      '<span class="chip">'+r.l+'</span><span class="chip">'+r.g+'</span><span class="chip '+(r.rc==='pd'?'r-pd':r.rc==='licensed'?'r-lic':r.rc==='cc'?'r-cc':'r-read')+'">'+r.rt+'</span></div>'+
      '<p class="lc-desc">'+r.d+'</p><div class="lc-links"><a class="btn read" href="'+r.u+'" target="_blank" rel="noopener noreferrer">اقرأ على المصدر</a></div></article>';
  }
  function glossary(text){
    var t = norm(text), hits = [];
    Object.keys(D.glossary).forEach(function(k){
      if (t.indexOf(norm(k)) >= 0) hits.push([k, D.glossary[k]]);
    });
    return hits;
  }
  function render(html){ out.insertAdjacentHTML('beforeend', html); }
  function ask(){
    var text = (q.value || '').trim();
    if (!text) { q.focus(); return; }
    out.innerHTML = '';
    var gl = glossary(text);
    if (gl.length) {
      render('<div class="ai-answer"><b>مصطلح أدبي:</b>\n' + gl.map(function(g){ return g[0] + ': ' + g[1]; }).join('\n') + '</div>');
    }
    var found = matchRecords(text);
    var ctx = found.map(function(r){
      return '• ' + r.n + ' — ' + r.a + ' · ' + r.c + ' · ' + r.l + ' · ' + r.g + ' · ' + r.date +
             ' · الإتاحة: ' + r.rt + ' · الرابط: ' + r.u + '\n  ' + r.d;
    }).join('\n');
    var head = '<div class="ai-answer" id="aimodel">' +
      (found.length ? 'لقيت ' + toAr(found.length) + ' مصدرًا في القسم يناسب سؤالك:' : 'مفيش مصدر في القسم يطابق سؤالك ده. جرّب كلمة أعم أو اسم دولة أو لغة.') +
      '</div>';
    render(head);
    if (found.length) render(found.map(card).join(''));
    hint.textContent = 'الإجابات مبنية على بطاقات القسم نفسها فقط — مش على معرفة عامة.';
    if (!found.length) return;
    if (!window.fetch) return;
    var box = document.getElementById('aimodel');
    box.textContent += '\n\n(جاري سؤال المساعد الذكي على نفس المصادر…)';
    fetch(D.endpoint, {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({question: text, context: ctx, section: 'lit'})
    }).then(function(r){ return r.ok ? r.json() : null; }).then(function(d){
      if (d && d.answer) box.textContent = d.answer + '\n\n— المصادر المعروضة تحت مبنية على بطاقات القسم.';
      else box.textContent = box.textContent.replace('\n\n(جاري سؤال المساعد الذكي على نفس المصادر…)', '') +
        '\n\nالمساعد الذكي مش متاح دلوقتي؛ النتائج فوق من بيانات القسم مباشرة.';
    }).catch(function(){
      box.textContent = box.textContent.replace('\n\n(جاري سؤال المساعد الذكي على نفس المصادر…)', '') +
        '\n\nالمساعد الذكي مش متاح دلوقتي؛ النتائج فوق من بيانات القسم مباشرة.';
    });
  }
  if (go) go.addEventListener('click', ask);
  if (q) q.addEventListener('keydown', function(e){ if (e.key === 'Enter') { e.preventDefault(); ask(); } });
})();
"""

GLOSSARY = {
    "الرواية": "عمل سردي طويل يتتبع شخصيات وأحداثًا في زمن ومكان، ويُعد الشكل السردي الحديث الأوسع انتشارًا.",
    "القصة القصيرة": "سرد قصير يركّز على لحظة أو موقف واحد ويكشف الشخصية من خلاله، لا على سلسلة أحداث طويلة.",
    "الملحمة": "قصيدة سردية طويلة عن أبطال وأحداث كبرى، زي الإلياذة والأوديسة، تُنشد في الأصل شفاهة.",
    "المقامة": "شكل نثري عربي كلاسيكي بحكاية وموقف وبطل بليغ، أشهر روّاده بديع الزمان الهمذاني والحريري.",
    "الشعر الحر": "شعر حديث لا يلتزم وحدة البيت ولا قافية موحدة، ويعتمد على السطر الشعري والإيقاع الداخلي.",
    "الشعر العمودي": "الشعر العربي الكلاسيكي بوحدة البيت والصدر والعجز والقافية، وهو أساس الديوان العربي القديم.",
    "النقد الأدبي": "دراسة العمل الأدبي وتحليله وتقييمه وفق أدوات بلاغية وجمالية وتاريخية.",
    "الواقعية": "مدرسة أدبية تصوّر الحياة اليومية كما هي، بشخصيات عادية وبيئات محددة، وتُركز على الظروف الاجتماعية.",
    "الرمزية": "مدرسة تعتمد الإيحاء والصورة والرمز بدل الوصف المباشر، وتُرجع المعنى لجهد القارئ.",
    "الحداثة الأدبية": "حركة تجديد في الشكل والمضمون بدأت أوائل القرن العشرين، وتشمل الشعر الحر والرواية الجديدة.",
    "أدب الرحلات": "نصوص تسجّل سفر الرحّالة ومشاهداتهم، وتخلط الوصف الجغرافي بالسرد الأدبي، زي رحلة ابن بطوطة.",
    "الفولكلور": "التراث الشعبي الشفهي من حكايات وأمثال وأغاني وأساطير، يُنتقل بالرواية لا بالكتاب.",
    "السيرة الذاتية": "نص يروي فيه الكاتب حياته بنفسه، وقد يقترب من الرواية في البناء السردي.",
    "المسرحية": "نص مكتوب للأداء على خشبة المسرح، يقوم على الحوار والصراع بين الشخصيات.",
    "الحكاية الإطارية": "بناء سردي تُروى داخله حكايات أخرى، زي ألف ليلة وليلة حيث يحكي الإطار حكايات شهرزاد.",
    "الأدب المترجم": "عمل أُعيدت كتابته بلغة أخرى؛ حقوقه تنقسم بين حقوق النص الأصلي وحقوق الترجمة، وكلاهما يُفحص منفصلًا.",
}

MODES = [
    ("discover", "اكتشاف كتب حسب الاهتمام", "اكتب اهتمامك: التاريخ، الحب، الرحلات، الفلسفة…"),
    ("country", "ترشيح حسب الدولة أو اللغة", "اكتب دولة أو لغة: مصر، المغرب، اليابان، الفارسية…"),
    ("term", "شرح مصطلح أدبي", "اكتب المصطلح: المقامة، الرمزية، الملحمة…"),
    ("work", "التعريف بكتاب ومؤلف", "اكتب اسم الكتاب أو المؤلف"),
    ("simplify", "تبسيط نص", "اكتب عنوان العمل — هنشرح فكرته بكلمات بسيطة من بيانات البطاقة"),
    ("character", "تحليل الشخصيات والبناء", "اكتب اسم عمل موجود في القسم"),
    ("schools", "مقارنة المدارس الأدبية", "اكتب مدرستين: الواقعية والرمزية…"),
    ("kids", "مساعدة الأطفال على القراءة", "اكتب سن الطفل أو اهتمامه"),
    ("writing", "تعلّم الكتابة الإبداعية", "اكتب نوع الكتابة اللي عايز تتعلمها"),
    ("culture", "التعريف بثقافة", "اكتب اسم شعب أو منطقة أو ثقافة"),
]


def page_assistant(recs, subs, geo, stats, geo_c, geo_l):
    import json as _json
    subname = {s['id']: s['title'] for s in subs}
    compact = []
    for r in recs:
        compact.append({
            "n": r.get('name', ''), "e": r.get('en', ''), "a": r.get('author', ''),
            "c": r.get('country_ar') or geo_c.get(r.get('country'), ''), "l": r.get('lang_ar', ''),
            "g": r.get('genre', ''), "date": r.get('date', ''), "d": r.get('desc', ''),
            "u": r.get('read_url') or r.get('url'), "rt": RIGHTS_AR.get(r['rights_code'], ''),
            "rc": r['rights_code'], "s": subname.get(r.get('sub'), ''), "lv": r.get('level', ''),
        })
    modes = ''.join('<button type="button" class="ai-mode" data-mode="%s" data-ph="%s" aria-pressed="%s">%s</button>'
                    % (m[0], esc(m[2]), 'true' if i == 0 else 'false', esc(m[1])) for i, m in enumerate(MODES))
    gloss = ''.join('<dt>%s</dt><dd>%s</dd>' % (esc(k), esc(v)) for k, v in GLOSSARY.items())
    data = _json.dumps({"records": compact, "glossary": GLOSSARY,
                        "endpoint": "/api/ask"},
                       ensure_ascii=False)
    body = nav('', 'assistant', up='../') + """
<main id="main">
<section class="hero small"><div class="wrap">
  <p class="crumb"><a href="index.html">مكتبة الأدب</a> / المساعد الأدبي</p>
  <h1>المساعد الأدبي</h1>
  <p class="sub">يشتغل على بطاقات القسم نفسها: %s مصدرًا متحققًا في %s قسمًا. مفيش معرفة عامة ولا اقتباسات مخترعة.</p>
</div></section>
<section class="sec"><div class="wrap"><div class="ai-wrap">
  <div class="ai-panel">
    <h2>اسأل أو اختار مهمة</h2>
    <div class="ai-modes" role="group" aria-label="مهام المساعد">%s</div>
    <div class="ai-row"><input type="search" id="aiq" placeholder="اكتب اهتمامك: التاريخ، الحب، الرحلات، الفلسفة…" aria-label="سؤال المساعد">
    <button type="button" class="btn" id="aigo">اسأل</button></div>
    <p class="ai-hint" id="aihint">النتائج بتتجيب من بطاقات القسم، وكل نتيجة بترجع لصفحة مصدرها.</p>
    <div class="ai-out" id="aiout" aria-live="polite"></div>
  </div>
  <div class="ai-panel">
    <h2>حدود المساعد — مكتوبة صريحة</h2>
    <ul class="ai-rules">
      <li>بيوصي بمصادر موجودة في القسم بس، وبيذكر رابط كل واحد؛ مفيش كتاب أو مؤلف مش في البيانات.</li>
      <li>مفيش اقتباس منسوب لمؤلف إلا لو النص في المصدر نفسه، ومفيش نص كامل لعمل محمي.</li>
      <li>«تبسيط النص» و«تحليل الشخصيات» بيتمّا على وصف العمل في بطاقته، لأن المكتبة مش بتستضيف نصوص كاملة.</li>
      <li>الترجمة الآلية مش ترجمة أدبية احترافية، ومفيش نصوص مترجمة آليًا منسوبة لمترجم.</li>
      <li>لو السؤال خارج القسم، بيقول مش موجود في مصادر القسم ويقترح كلمة أعم.</li>
    </ul>
    <h2 style="margin-top:16px">مصطلحات أدبية</h2>
    <dl class="gloss">%s</dl>
    <p class="ai-hint">التعريفات دي صياغة تحريرية للمكتبة، مش منقولة من مرجع، وبتتحدّث مع مراجعة القسم.</p>
  </div>
</div></div></section>
</main>
<script>window.LITAI = %s;</script>
<script src="lit-assistant.js" defer></script>""" % (ar(len(recs)), ar(len(subs)), modes, gloss, data)
    return (head('المساعد الأدبي — مكتبة الأدب', 'مساعد أدبي يوصي بمصادر القسم ويتحقق من كل معلومة على بطاقة مصدرها.',
                 '', SITE + '/lit/assistant', up='../') + body
            + footer('', stats, up='../'))

CSS = """:root{--lit-navy:#0A1A33;--lit-gold:#C8A45C;--lit-paper:#F6F7F9;--lit-ink:#0F1C2E;--lit-line:#E2E8F0}
body[data-page="lit"]{background:var(--lit-paper)}
.lit-skip{position:absolute;inset-inline-start:-999px}
.hero{background:linear-gradient(160deg,#08152A,#0A1A33 45%,#123152);color:#fff;padding:56px 0 40px;position:relative;overflow:hidden}
.hero:before{content:"";position:absolute;inset:0;background-image:radial-gradient(rgba(200,164,92,.18) 1px,transparent 1px);background-size:24px 24px;opacity:.5}
.hero .wrap{position:relative;z-index:1}
.kicker{display:inline-block;background:rgba(200,164,92,.16);border:1px solid rgba(200,164,92,.4);color:#E7CE94;padding:5px 12px;border-radius:999px;font-size:12.5px;font-weight:700}
.hero h1{font-size:clamp(1.6rem,4.4vw,2.5rem);margin:.6rem 0 .4rem;font-weight:900}
.tagline{color:#E9DFC8;font-weight:700;font-size:clamp(1rem,2.2vw,1.2rem);margin:0 0 .5rem}
.hero .sub{color:#B9C7DA;max-width:760px;font-size:.95rem;line-height:1.9;margin:0}
.hero.small{background:#0A1A33;padding:34px 0 26px}
.hero.small h1{font-size:clamp(1.3rem,3vw,1.8rem)}
.en-sub{color:#C8A45C;font-size:.9rem;margin:.2rem 0 .5rem}
.crumb{font-size:.8rem;color:#9FB0C7;margin:0 0 .3rem}
.crumb a{color:#E7CE94}
.stats{display:flex;flex-wrap:wrap;gap:10px;margin-top:20px}
.stat{background:rgba(255,255,255,.06);border:1px solid rgba(200,164,92,.3);border-radius:12px;padding:10px 14px;min-width:96px}
.stat b{display:block;font-size:1.35rem;color:#E7CE94;font-weight:900}
.stat span{font-size:12px;color:#C9D5E5}
.sec{padding:34px 0}
.sec.alt{background:#fff;border-block:1px solid var(--lit-line)}
.sec h2{font-size:1.25rem;font-weight:900;color:var(--lit-navy);margin:0 0 .4rem}
.sec .lead{color:#5A6B82;font-size:.92rem;line-height:1.9;margin:0 0 18px;max-width:900px}
.secgrid{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}
.sec-card{display:block;background:#fff;border:1px solid var(--lit-line);border-radius:12px;padding:13px;text-decoration:none;color:var(--lit-ink)}
.sec-card:hover{border-color:var(--lit-gold);box-shadow:0 6px 18px rgba(10,26,51,.08)}
.sec-card .n{font-size:11px;font-weight:800;color:var(--lit-gold)}
.sec-card h3{font-size:14.5px;margin:5px 0 3px;font-weight:800}
.sec-card .en{font-size:11px;color:#6E819A;margin:0 0 8px}
.sec-card .c{display:inline-block;margin-top:4px;font-size:13px;font-weight:900;color:#1E7A50;background:#E8F7EF;border:1px solid #B7E4CC;border-radius:999px;padding:2px 10px}
.sec-card .c.soon{color:#8A6314;background:#FFF6E5;border-color:#F2DDB0}
.gates{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-bottom:14px}
.gate{background:#F8FAFD;border:1px solid var(--lit-line);border-radius:12px;padding:12px;text-decoration:none;color:inherit}
.gate b{display:block;font-size:14px}
.gate span{font-size:11.5px;color:#6E819A}
.langs{display:flex;flex-wrap:wrap;gap:7px}
.lchip{background:#0A1A33;color:#E7CE94;border-radius:999px;padding:5px 12px;font-size:12px;text-decoration:none}
.more{margin-top:16px;display:flex;gap:8px;flex-wrap:wrap}
.lbar{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:16px}
.lbar input[type=search]{flex:1 1 240px;min-width:180px;padding:10px 12px;border:1px solid var(--lit-line);border-radius:10px;font-family:inherit}
.lbar select{padding:9px 10px;border:1px solid var(--lit-line);border-radius:10px;background:#fff;font-family:inherit;font-size:13px}
.lcount{font-size:12.5px;color:#5A6B82;font-weight:700}
.btn{display:inline-block;background:linear-gradient(135deg,#C8A45C,#B8903F);color:#1A1206;border:0;border-radius:10px;padding:9px 14px;font-weight:800;font-size:13px;text-decoration:none;cursor:pointer;font-family:inherit}
.btn.ghost{background:transparent;border:1px solid #C8A45C;color:#8A6A24}
.btn.off{background:#EEF1F5;color:#8296AE;border:1px solid var(--lit-line);cursor:not-allowed}
.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:14px}
.lcard{background:#fff;border:1px solid var(--lit-line);border-radius:14px;padding:16px;display:flex;flex-direction:column;gap:8px}
.lcard h3{margin:0;font-size:1.05rem;font-weight:900;color:var(--lit-navy)}
.lc-en{margin:0;font-size:12px;color:#6E819A}
.lc-author{margin:0;font-size:13px;font-weight:700;color:#3C4E66}
.lc-meta{display:flex;flex-wrap:wrap;gap:6px}
.chip{font-size:11px;background:#F1F5FA;border:1px solid var(--lit-line);border-radius:999px;padding:3px 9px;color:#3C4E66}
.chip.dim{color:#6E819A}
.r-pd{background:#E8F7EF;border-color:#B7E4CC;color:#1E7A50}
.r-cc{background:#E7F3FB;border-color:#B9DDF2;color:#1B5F86}
.r-lic{background:#F3EDFB;border-color:#DCCBF2;color:#5B3A86}
.r-read{background:#FFF6E5;border-color:#F2DDB0;color:#8A6314}
.r-prot{background:#FDECEC;border-color:#F2C4C4;color:#9B2C2C}
.lc-desc{margin:0;font-size:13.5px;line-height:1.85;color:#33465E}
.lc-more{border-top:1px dashed var(--lit-line);padding-top:8px;font-size:12.5px}
.lc-more summary{cursor:pointer;font-weight:700;color:#5A6B82}
.lc-more dl{margin:10px 0 0;display:grid;grid-template-columns:repeat(2,1fr);gap:6px 14px}
.lc-more dt{font-size:11px;color:#8296AE;font-weight:700}
.lc-more dd{margin:0;font-size:12.5px;color:#33465E}
.lc-bio{margin:10px 0 0;font-size:12.5px;color:#4A5F79;line-height:1.8}
.lc-links{display:flex;gap:8px;flex-wrap:wrap;margin-top:auto}
.clist{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.clist.wide{grid-template-columns:repeat(4,1fr)}
.clist li{display:flex;justify-content:space-between;gap:8px;background:#fff;border:1px solid var(--lit-line);border-radius:10px;padding:9px 11px;font-size:12.5px}
.clist li a{font-weight:700;color:var(--lit-navy)}
.clist li.zero{opacity:.62}
.clist li.zero span{color:#9B2C2C}
.clist .nm em{font-style:normal;color:#8296AE;font-size:11px;margin-inline-start:5px}
.note{background:#FFFDF6;border:1px solid #F0E3C2;border-radius:14px;padding:16px 18px}
.note ul{margin:8px 0;padding-inline-start:18px;font-size:13px;line-height:1.9;color:#4A5F79}
.rtab{width:100%;border-collapse:collapse;margin:0 0 20px;font-size:13.5px}
.rtab th,.rtab td{border:1px solid var(--lit-line);padding:8px 10px;text-align:start}
.rtab th{background:#F1F5FA;font-weight:800}
.rules{font-size:13.5px;line-height:2;color:#33465E;padding-inline-start:18px}
.empty{text-align:center;color:#6E819A;padding:24px;font-size:14px}
html[data-theme="dark"] body[data-page="lit"]{background:#0B1220;color:#E9EEF7}
html[data-theme="dark"] .sec.alt,html[data-theme="dark"] .lcard,html[data-theme="dark"] .sec-card,html[data-theme="dark"] .clist li,html[data-theme="dark"] .lbar select,html[data-theme="dark"] .note{background:#121C2E;border-color:rgba(255,255,255,.12);color:#E9EEF7}
html[data-theme="dark"] .sec h2,html[data-theme="dark"] .lcard h3,html[data-theme="dark"] .sec-card h3{color:#F3F6FB}
html[data-theme="dark"] .lc-desc,html[data-theme="dark"] .lc-author,html[data-theme="dark"] .lc-more dd,html[data-theme="dark"] .rules,html[data-theme="dark"] .note ul{color:#C8D3E2}
html[data-theme="dark"] .gate,html[data-theme="dark"] .lbar input{background:#121C2E;border-color:rgba(255,255,255,.12);color:#E9EEF7}
@media(max-width:900px){.secgrid{grid-template-columns:repeat(2,1fr)}.gates{grid-template-columns:1fr}.grid{grid-template-columns:1fr}.clist,.clist.wide{grid-template-columns:1fr 1fr}.lc-more dl{grid-template-columns:1fr}}
@media(max-width:560px){.secgrid{grid-template-columns:1fr}.clist,.clist.wide{grid-template-columns:1fr}.hero{padding:38px 0 28px}.lbar select{flex:1 1 45%}}
"""

JS = """(function(){
  var grid=document.getElementById('litgrid'); if(!grid) return;
  var cards=[].slice.call(grid.querySelectorAll('.lcard'));
  var q=document.getElementById('lq'),fs=document.getElementById('fsub'),fc=document.getElementById('fc'),
      fl=document.getElementById('fl'),fr=document.getElementById('fr'),fa=document.getElementById('fa'),
      fd=document.getElementById('fd'),cnt=document.getElementById('lcount'),emp=document.getElementById('lempty'),
      reset=document.getElementById('freset');
  function apply(){
    var t=(q&&q.value||'').trim().toLowerCase(),n=0;
    cards.forEach(function(c){
      var ok=true;
      if(t && c.textContent.toLowerCase().indexOf(t)<0) ok=false;
      if(ok&&fs&&fs.value&&c.dataset.sub!==fs.value) ok=false;
      if(ok&&fc&&fc.value&&c.dataset.country!==fc.value) ok=false;
      if(ok&&fl&&fl.value&&c.dataset.lang!==fl.value) ok=false;
      if(ok&&fr&&fr.value&&c.dataset.rights!==fr.value) ok=false;
      if(ok&&fa&&fa.value&&c.dataset.aud!==fa.value) ok=false;
      if(ok&&fd&&fd.value){ var has=c.dataset.dl==='source'; if((fd.value==='yes')!==has) ok=false; }
      c.hidden=!ok; if(ok) n++;
    });
    var toAr=function(x){return String(x).replace(/[0-9]/g,function(d){return '٠١٢٣٤٥٦٧٨٩'[+d];});};
    if(cnt) cnt.textContent=toAr(n)+' من '+toAr(cards.length);
    if(emp) emp.hidden=n>0;
  }
  [q,fs,fc,fl,fr,fa,fd].forEach(function(el){ if(el) el.addEventListener(el.tagName==='SELECT'?'change':'input',apply); });
  if(reset) reset.addEventListener('click',function(){
    [q,fs,fc,fl,fr,fa,fd].forEach(function(el){ if(el) el.value=''; }); apply();
  });
  var p=new URLSearchParams(location.search);
  ['country:fc','lang:fl','rights:fr','sub:fs'].forEach(function(pair){
    var k=pair.split(':')[0], id=pair.split(':')[1], v=p.get(k), el=document.getElementById(id);
    if(v&&el){ el.value=v; }
  });
  apply();
})();
"""


def main(argv):
    root = argv[1] if len(argv) > 1 and not argv[1].startswith('-') else '.'
    check = '--check' in argv
    os.chdir(root)
    canon = load(CANON)
    geo = load(GEO)
    stats = load(STATS) if os.path.exists(STATS) else {}
    sec = next(s for s in canon['views']['library']['sections'] if s.get('id') == 'lit')
    subs = [dict(x, en=x.get('en') or SUBS_EN.get(x['id'], '')) for x in (sec.get('subs') or [])]
    recs = records(canon)
    geo_c = {c['code']: c['ar'] for r in geo['regions'] for c in r['countries']}
    geo_l = {l['code']: l['ar'] for l in geo['languages']}
    pages = {'index.html': page_index(recs, subs, geo, stats, geo_c, geo_l),
             'countries.html': page_countries(recs, geo, stats),
             'languages.html': page_languages(recs, geo, stats),
             'rights.html': page_rights(recs, stats),
             'assistant.html': page_assistant(recs, subs, geo, stats, geo_c, geo_l)}
    for s in subs:
        pages['s/%s.html' % s['id']] = page_sub(s, recs, subs, geo_c, geo_l, stats)
    pages['lit.css'] = CSS + ASSIST_CSS
    pages['lit.js'] = JS
    pages['lit-assistant.js'] = ASSIST_JS
    # الصفحات اللي بتتولد هنا بتعدّي بعدها على preload_fonts وinject_counter في الـchain.
    # فالمقارنة لازم تكون مع الشكل النهائي (post) مش مع المخرج الخام — وإلا الإنذار
    # بيطلع كاذب بعد كل chain حقيقي، والناس بتتعلم تتجاهل الأحمر.
    from chain_post import post, norm
    bad = []
    for rel, content in pages.items():
        p = os.path.join(OUT, rel)
        old = open(p, encoding='utf-8').read() if os.path.exists(p) else None
        if rel.endswith('.html'):
            content = post(content, '%s/%s' % (OUT, rel))
            if old is not None and norm(old) == norm(content):
                continue          # نفس المحتوى؛ الفرق بس إضافات الـchain
        if old != content:
            bad.append(rel)
            if not check:
                from chain_post import preserve_og
                os.makedirs(os.path.dirname(p) or '.', exist_ok=True)
                open(p, 'w', encoding='utf-8').write(preserve_og(content, old))
    if check and bad:
        print('OUT OF DATE: %s' % ', '.join(bad[:8]))
        return 1
    print('lit: %d records, %d sections, %d pages written%s' % (len(recs), len(subs), len(pages), ' (check ok)' if check else ''))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
