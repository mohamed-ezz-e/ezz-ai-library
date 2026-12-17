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
DAYS = 14  # the window the page covers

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
    if not r.get('r'):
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
        rows.append((added, lr))

    today = date.today()
    start = (today - timedelta(days=DAYS - 1)).isoformat()
    rows = [r for r in rows if r[0] >= start]
    rows.sort(key=lambda x: (x[0], x[1].get('s', '')), reverse=True)

    groups = []
    for added, lr in rows:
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

    total = len(rows)
    count_line = ('%s مورد جديد في آخر %s يوم، من %s إلى %s.'
                  % (ar_digits(total), ar_digits(DAYS), ar_date(start), ar_date(today.isoformat())))

    tpl = open(os.path.join(root, 'tools', 'new_template.html'), encoding='utf-8').read()
    html = (tpl.replace('{{COUNT_LINE}}', count_line)
               .replace('{{BODY}}', '\n'.join(body)))
    return html


def main(argv):
    root = argv[1] if len(argv) > 1 else '.'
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
