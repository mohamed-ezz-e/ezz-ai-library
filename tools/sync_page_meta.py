#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""عناوين الصفحات ووصفها من البيانات — مش مكتوبة باليد (قرار main ٣٠ ديسمبر ٢٠٢٦).

    python3 tools/sync_page_meta.py           # يكتب
    python3 tools/sync_page_meta.py --check   # يتأكد إنها مطابقة، من غير كتابة

السبب: عنوان «مكتبة عز» لوحده بيتقاطع في البحث مع مواقع ملفات تانية، فالعنوان
لازم يبدأ بالفئة + الرقم + «مجاني»، والاسم في الآخر. والرقم في العنوان بيتولّد
من data/stats.json وقت البناء — لو المكتبة كبرت، العنوان بيكبر معاها من غير
حد ما يفتكر يعدّل رقم.

الصفحات: الرئيسية · بوابة الفرص · الكتالوج. التغيير في الميتا بس.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATS = os.path.join(ROOT, 'data', 'stats.json')

TITLE = re.compile(r'<title>.*?</title>', re.S)
DESC = re.compile(r'<meta\s+name="description"\s+content="[^"]*"\s*/?>', re.S)
OG_TITLE = re.compile(r'<meta\s+property="og:title"\s+content="[^"]*"\s*/?>', re.S)
OG_DESC = re.compile(r'<meta\s+property="og:description"\s+content="[^"]*"\s*/?>', re.S)
TW_TITLE = re.compile(r'<meta\s+name="twitter:title"\s+content="[^"]*"\s*/?>', re.S)
TW_DESC = re.compile(r'<meta\s+name="twitter:description"\s+content="[^"]*"\s*/?>', re.S)


def num(n):
    """١,١٠٥ — نفس صيغة صف الإحصاءات في الصفحة (قاعدة الأرقام ٣.٠).

    السبب (قرار main ١ يناير ٢٠٢٧): الرقم في الميتا لازم يتكتب بالحرف زي الرقم
    اللي المستخدم شايفه على الصفحة. 1105 في التاب و1,105 في الصفحة = رقمين
    مختلفين في عين اللي بيقارن.
    """
    return '{:,}'.format(int(n))


def figures():
    s = json.load(open(STATS, encoding='utf-8'))
    # (١ يناير ٢٠٢٧، main) الرقم في العنوان لازم يكون رقم المكتبة كلها (الفهرس
    # الشامل) مش رقم المكتبة الرئيسية — الأول كان بيقول ١,١٠٤ و١٧ والزائر
    # بيشوف ١,٥٠٢ و٣٤ في /status.
    cat = s['catalog']
    lib = s['libraries']
    opps = 0
    for b in lib.get('breakdown') or []:
        if b.get('id') == 'opps':
            opps = b.get('resources') or 0
    return {'res': cat['records'], 'libs': cat['sections'],
            'subs': lib['subcategories'], 'opps': opps,
            # (٢ يناير ٢٠٢٧) المجاني بنص موثّق من stats — مش من عدّاد قديم.
            'free_documented': cat.get('free_documented', 0)}


FULL = 'مكتبة عز للذكاء الاصطناعي'


def pages(n):
    # (٢ يناير ٢٠٢٧) brand_titles.py بيلزم كل عنوان يبدأ بالاسم الكامل، وبيلغي
    # لاحقة «| Ezz Library» من twitter:title. الأداة دي بقت بتكتب نفس الشكل
    # النهائي، وإلا --check كان بيفشل على عنوان صح (وده اللي وقّع نشر e2a811a3).
    # (٢ يناير ٢٠٢٧، main) الإكسل اتصلّح: اللي مجانيته مش موثّقة مابقاش مجاني.
    # «سجلًا مجانيًا» في العنوان كان ادعاء غلط على ١١٩٨ سجل — بيتشال.
    home_title = ('%s — %s سجلًا في %s قسمًا'
                  % (FULL, num(n['res']), num(n['libs'])))
    home_desc = ('مكتبة عربية بلا تسجيل: %s سجلًا في الذكاء الاصطناعي '
                 'والبرمجة والتصميم والبحث العلمي، و%s فرصة تدريب ومنحة ووظيفة بروابط رسمية. '
                 'المجاني بنص موثّق: %s سجلًا، والباقي غير مقيس.'
                 % (num(n['res']), num(n['opps']), num(n['free_documented'])))
    opps_title = '%s — بوابة عز للفرص — منح ودورات ووظائف بروابط رسمية' % FULL
    cat_title = ('%s — كتالوج مكتبة عز — %s سجلًا مصنّفًا في %s تصنيفًا'
                 % (FULL, num(n['res']), num(n['subs'])))
    return [
        ('index.html', home_title, home_desc),
        ('opps/index.html', opps_title, None),
        ('catalog/index.html', cat_title, None),
    ]


def rewrite(html, title, desc):
    """العنوان + الوصف + og + twitter. الوصف بيفضل زي ما هو لو مش محدد."""
    m = DESC.search(html)
    old_desc = m.group(0) if m else None
    cur_desc = ''
    if old_desc:
        cur_desc = re.search(r'content="([^"]*)"', old_desc).group(1)
    desc_text = desc if desc else cur_desc

    html = TITLE.sub('<title>%s</title>' % title, html, count=1)
    if old_desc:
        html = DESC.sub('<meta name="description" content="%s">' % desc_text, html, count=1)
    html = OG_TITLE.sub('<meta property="og:title" content="%s">' % title, html, count=1)
    html = OG_DESC.sub('<meta property="og:description" content="%s">' % desc_text, html, count=1)

    # twitter: العنوان بالإنجليزي جواه عشان البحث بالإنجليزي يلقط الصفحة.
    tw_title = title
    if TW_TITLE.search(html):
        html = TW_TITLE.sub('<meta name="twitter:title" content="%s">' % tw_title, html, count=1)
    else:
        anchor = OG_DESC.search(html)
        if anchor:
            html = (html[:anchor.end()]
                    + '\n<meta name="twitter:title" content="%s">' % tw_title
                    + html[anchor.end():])
    if TW_DESC.search(html):
        html = TW_DESC.sub('<meta name="twitter:description" content="%s">' % desc_text, html, count=1)
    else:
        anchor = OG_DESC.search(html)
        if anchor:
            html = (html[:anchor.end()]
                    + '\n<meta name="twitter:description" content="%s">' % desc_text
                    + html[anchor.end():])
    return html


def main():
    check = '--check' in sys.argv
    n = figures()
    bad = []
    for rel, title, desc in pages(n):
        p = os.path.join(ROOT, rel)
        html = open(p, encoding='utf-8').read()
        new = rewrite(html, title, desc)
        if new != html:
            bad.append(rel)
            if not check:
                open(p, 'w', encoding='utf-8').write(new)
    print('figures: %s مورد · %s مكتبة · %s تصنيف · %s فرصة'
          % (num(n['res']), num(n['libs']), num(n['subs']), num(n['opps'])))
    if check:
        print('OK كل العناوين مطابقة للبيانات' if not bad
              else 'FAIL عناوين مش مطابقة: ' + ', '.join(bad))
        return 1 if bad else 0
    print('اتحدّث: ' + (', '.join(bad) if bad else 'مفيش تغيير'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
