#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بلوك HTML ثابت لصفحة /latest من data/latest-48h.json.

الصفحة كانت بتتبني بالكامل في المتصفح: HTML السيرفر مفيهوش ولا كارت ولا لينك
/r/، فأي حد بيقرأ الصفحة من غير JS (زاحف بحث، قارئ شاشة قديم، اتصال بطيء) كان
بيلاقي «جارٍ التحميل…» وبس. البلوك ده بيحط الـ٣٤ سجل في HTML نفسه، والـJS
(initLatest في app.js) بيستبدله بالنسخة التفاعلية لما يشتغل.

المصدر الوحيد هو data/latest-48h.json — مفيش نص مكتوب بإيد هنا.

    python3 tools/gen_latest_static.py            # يكتب البلوك في latest.html
    python3 tools/gen_latest_static.py --check    # يقارن بس، exit 1 لو مختلف
"""
import html
import json
import re
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data', 'latest-48h.json')
PAGE = os.path.join(ROOT, 'latest.html')
START = '<!-- latest-static:start -->'
END = '<!-- latest-static:end -->'


MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو',
          'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
AR = '٠١٢٣٤٥٦٧٨٩'


def ar_digits(n):
    return ''.join(AR[int(c)] if c.isdigit() else c for c in str(n))


def ar_date(iso):
    """تاريخ عربي بصيغة الموقع — أي تاريخ خام على الصفحة بيفشل بوابة صيغة التاريخ."""
    y, m, d = (int(x) for x in iso.split('-'))
    return '%s %s %s' % (ar_digits(d), MONTHS[m - 1], ar_digits(y))


def esc(s):
    return html.escape((s or '').strip(), quote=True)


def card(rec):
    rid = esc(rec.get('id'))
    name = esc(rec.get('name'))
    desc = esc(rec.get('description'))
    url = esc(rec.get('official_url'))
    host = (rec.get('official_url') or '').split('//')[-1].split('/')[0]
    # السجل اللي مالوش صفحة /r/ (موجود في الفهرس بس) مايتحطّش له لينك داخلي —
    # اللينك كان بيرجّع ٤٠٤ على ٧ كروت (٣٠ ديسمبر ٢٠٢٦).
    has_page = bool(rec.get('has_page'))
    title = ('<a href="/r/%s">%s</a>' % (rid, name)) if has_page else name
    page_tag = ('<a class="tag" href="/r/%s">صفحة السجل</a>' % rid) if has_page else ''
    return (
        '<article class="rcard" data-id="%s" data-prerendered="1">'
        '<div class="rcard-top"><h3>%s</h3></div>'
        '<p>%s</p>'
        '<div class="tags"><span class="tag">%s</span>'
        '<a class="tag" href="%s" target="_blank" rel="noopener nofollow">%s</a>'
        '%s</div>'
        '</article>' % (rid, title, desc, esc(host), url, esc(host), page_tag)
    )


def block():
    d = json.load(open(DATA, encoding='utf-8'))
    recs = d['records']
    w = d.get('window') or {}
    cards = '\n'.join(card(r) for r in recs)
    return START + '\n' + cards + '\n' + END


def count_line():
    d = json.load(open(DATA, encoding='utf-8'))
    recs = d['records']
    w = d.get('window') or {}
    return ('%d موردًا أُضيفوا في %s — كل واحد بلينك مصدره وتاريخ آخر فحص لرابطه.'
            % (len(recs), ar_date(w['to'])))


def itemlist_ld():
    """JSON-LD الـItemList من نفس بيانات الكروت.

    كان مكتوب بالإيد بـ٣٤ عنصر والصفحة بتعرض ١٨ — محرّك البحث كان بيقرا قائمة
    مش اللي الزائر شايفها (٣٠ ديسمبر ٢٠٢٦). الرقم بقى من نفس المصدر.
    """
    d = json.load(open(DATA, encoding='utf-8'))
    recs = d['records']
    items = [{
        '@type': 'ListItem',
        'position': i + 1,
        'name': r.get('name') or r.get('id'),
        'description': r.get('description') or '',
        'url': 'https://ezz-library.pages.dev/r/%s' % r.get('id') if r.get('has_page') else '',
    } for i, r in enumerate(recs)]
    return json.dumps({
        '@context': 'https://schema.org',
        '@type': 'ItemList',
        'name': 'أحدث الإضافات',
        'url': 'https://ezz-library.pages.dev/latest.html',
        'numberOfItems': len(recs),
        'itemListOrder': 'https://schema.org/ItemListUnordered',
        'itemListElement': items,
    }, ensure_ascii=False)


def replace_itemlist(h):
    """يستبدل بلوك ItemList في الصفحة بالبلوك المولّد، ولو مفيش بيرجّع الصفحة زي ما هي."""
    # لازم نمنع التطابق من يعدّي `</script>` — أول نسخة أكلت بلوكات
    # CollectionPage وBreadcrumbList مع بعض (٣٠ ديسمبر ٢٠٢٦).
    # الوسم نفسه بيشيل سمات (`data-ezz-jsonld="1"`) — بناخدها زي ما هي،
    # وأي نسخة بتفترض وسم عريان مش بتلاقي حاجة وبتسيب الـ٣٤ مكانها (٣٠ ديسمبر ٢٠٢٦).
    pat = re.compile(r'(<script[^>]*application/ld\+json[^>]*>)\s*\{(?:(?!</script>).)*?"@type":\s*"ItemList".*?</script>', re.S)
    out, n = pat.subn(lambda m: m.group(1) + '\n' + itemlist_ld() + '\n</script>', h, count=1)
    return out, n


def main(argv):
    check = '--check' in argv
    h = open(PAGE, encoding='utf-8').read()
    new_block = block()
    if START in h and END in h:
        a = h.index(START)
        b = h.index(END) + len(END)
        out = h[:a] + new_block + h[b:]
    else:
        anchor = '<div class="grid-cards" id="grid">'
        if anchor not in h:
            print('latest.html: مش لاقي #grid')
            return 1
        i = h.index(anchor) + len(anchor)
        out = h[:i] + new_block + h[i:]
    # سطر العدد: بيتكتب جوه السطر الموجود أصلاً، مش نسخة تانية بـid مكرر.
    import re as _re
    out = _re.sub(r'(<p class="count-line" id="countLine">)(.*?)(</p>)',
                  lambda m: m.group(1) + count_line() + m.group(3), out, count=1)
    # JSON-LD الـItemList من نفس بيانات الكروت (كان ٣٤ والصفحة ١٨).
    out, _n = replace_itemlist(out)
    if check:
        if out != h:
            print('latest.html: البلوك الثابت مش محدّث — شغّل tools/gen_latest_static.py')
            return 1
        print('OK: البلوك الثابت في latest.html مطابق للبيانات')
        return 0
    if out == h:
        print('latest.html: البلوك محدّث بالفعل')
        return 0
    open(PAGE, 'w', encoding='utf-8').write(out)
    print('latest.html: كتبت البلوك الثابت (%d سجل)' % json.load(open(DATA, encoding='utf-8'))['count'])
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
