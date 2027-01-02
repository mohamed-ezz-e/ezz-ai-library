#!/usr/bin/env python3
"""Generate new/index.html - the weekly «الجديد» digest, straight from the data.

Nothing here is typed by hand: every card comes from data/canonical.json and the
groups are the `added` dates already stored on each catalog record. Only library
records are listed (that is the part the visitor browses); the catalog keeps the
rest.

Usage (repo root):
  python3 tools/gen_new.py            # write new/index.html
  python3 tools/gen_new.py --check    # compare only, exit 1 on any difference
"""
import json
import os
import sys
from datetime import date, timedelta

OUT = os.path.join('new', 'index.html')
DAYS = 14   # نافذة الأيام الحقيقية
MAX = 60    # سقف العرض لحد ما يبقى فيه تاريخ إضافة حقيقي

MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو',
          'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']


def ar_digits(n):
    return ''.join('٠١٢٣٤٥٦٧٨٩'[int(c)] for c in str(n))


def ar_date(iso):
    y, m, d = (int(x) for x in iso.split('-'))
    return '%s %s %s' % (ar_digits(d), MONTHS[m - 1], ar_digits(y))


def esc(s):
    return (str(s if s is not None else '')
            .replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
            .replace('"', '&quot;'))


def card(r):
    free = 'free' if r.get('f') == 'مجاني بالكامل' else 'plan'
    tags = ['<span class="tag %s">%s</span>' % (free, esc(r.get('f')))]
    # (٣١ ديسمبر ٢٠٢٦) `not r.get('r')` بتبقى True لو الحقل غايب زي ما بتبقى لو
    # قيمته False — يعني شارة «بدون تسجيل» على سجل مش عارفين حاجة عنه. الشارة
    # من signup_required المسجّلة بس، وغيابها = مفيش شارة.
    if r.get('su') is False:
        tags.append('<span class="tag">بدون تسجيل</span>')
    tags.append('<span class="tag">%s</span>' % esc(r.get('t')))
    tags.append('<span class="tag">%s</span>' % esc(r.get('l')))
    if r.get('hot'):
        tags.append('<span class="tag hot">مميز</span>')
    return (
        '<article class="rcard">'
        '<div class="rcard-top"><h3>%s<small>%s</small></h3></div>'
        '<p>%s</p>'
        '<div class="tags">%s</div>'
        '<div class="rcard-foot"><a class="btn btn-primary" href="%s" target="_blank" '
        'rel="noopener noreferrer">فتح المصدر ↗</a></div>'
        '</article>' % (esc(r.get('n')), esc(r.get('e')), esc(r.get('d')),
                        ''.join(tags), esc(r.get('u')))
    )


def build(root):
    canon = json.load(open(os.path.join(root, 'data', 'canonical.json'), encoding='utf-8'))
    lib_sections = {s['id']: s['title'] for s in canon['views']['library']['sections']}
    subs = {}
    for s in canon['views']['library']['sections']:
        for x in s.get('subs') or []:
            subs[(s['id'], x['id'])] = x['title']

    rows = []
    for e in canon['entries']:
        lr = e['views'].get('library')
        if not lr:
            continue
        added = (e['views'].get('catalog') or {}).get('added') or lr.get('v')
        if not added:
            continue
        rows.append((added, lr, e.get('eid')))

    today = date.today()
    start = (today - timedelta(days=DAYS - 1)).isoformat()

    # `added` هو تاريخ استيراد جماعي (كل الـ١٣٤٢ سجل بين ١٥ و٢٨ ديسمبر)، فأي
    # نافذة ١٤ يوم بتساوي المكتبة كلها. بنستخدم `first_seen` (بيتطبع مرة واحدة
    # ومايتغيّرش) ونافتح النافذة الحقيقية **أوتوماتيك** أول ما يبقى عنده ١٤ يوم
    # تاريخ حقيقي. لحد ساعتها: آخر MAX مورد بس، والصفة مكتوبة بحد.
    fs_path = os.path.join(root, 'data', 'first_seen.json')
    first_seen = {}
    if os.path.exists(fs_path):
        first_seen = json.load(open(fs_path, encoding='utf-8'))
    oldest = min(first_seen.values()) if first_seen else None
    real_window = bool(oldest) and oldest <= start

    if real_window:
        rows = [r for r in rows if first_seen.get(r[2]) and first_seen[r[2]] >= start]
        rows.sort(key=lambda x: (first_seen.get(x[2], ''), x[0]), reverse=True)
        window_line = ('كل مورد دخل المكتبة في آخر %s يوم، مرتب يوم بيوم بتاريخ الإضافة نفسه.'
                       % ar_digits(DAYS))
        count_line = ('%s مورد جديد في آخر %s يوم، من %s إلى %s.'
                      % (ar_digits(len(rows)), ar_digits(DAYS), ar_date(start), ar_date(today.isoformat())))
    else:
        rows.sort(key=lambda x: (x[0], x[1].get('s', '')), reverse=True)
        rows = rows[:MAX]
        window_line = ('آخر %s مورد دخلوا المكتبة، مرتبين بتاريخ الإضافة — من الأحدث للأقدم.'
                       % ar_digits(MAX))
        count_line = 'آخر %s مورد — مرتب بتاريخ الإضافة.' % ar_digits(MAX)

    groups = []
    for added, lr, _eid in rows:
        if not groups or groups[-1][0] != added:
            groups.append((added, []))
        groups[-1][1].append(lr)

    body = []
    if not groups:
        body.append('<p class="count-line">مفيش إضافات جديدة في آخر %s يوم.</p>' % ar_digits(DAYS))
    for added, items in groups:
        body.append('<section class="block" style="padding-top:1.2rem">')
        body.append('<div class="wrap">')
        body.append('<h2 class="sec-title">%s <small class="muted">— %s %s</small></h2>'
                    % (ar_date(added), ar_digits(len(items)), 'مورد' if len(items) == 1 else 'موارد'))
        body.append('<div class="grid-cards">%s</div>' % ''.join(card(r) for r in items))
        body.append('</div></section>')

    tpl = open(os.path.join(root, 'tools', 'new_template.html'), encoding='utf-8').read()
    html = (tpl.replace('{{COUNT_LINE}}', count_line)
               .replace('{{WINDOW_LINE}}', window_line)
               .replace('{{BODY}}', '\n'.join(body)))
    return html


def main(argv):
    # argv[1] كان بيتاخد كـroot، فـ`gen_new.py --check` كان بيدوّر في مجلد اسمه
    # "--check" ويفشل — فمحدش شغّل الفحص، والصفحة فضلت متجمدة ٨ أيام (٢٨ ديسمبر).
    args = [a for a in argv[1:] if not a.startswith('--')]
    root = args[0] if args else '.'
    check = '--check' in argv
    html = build(root)
    path = os.path.join(root, OUT)
    if check:
        cur = open(path, encoding='utf-8').read() if os.path.exists(path) else ''
        print('identical' if cur == html else 'DIFFERS  ' + OUT)
        return 0 if cur == html else 1
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(html)
    print('wrote ' + OUT)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
