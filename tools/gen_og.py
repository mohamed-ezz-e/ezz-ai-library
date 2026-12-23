#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build a share card (1200x630) for every section and make sure each page
carries the matching Open Graph tags.

  python3 tools/gen_og.py .          # build cards + patch pages (idempotent)
  python3 tools/gen_og.py . --check  # fail if a card or a tag is missing
"""
import io
import json
import os
import re
import sys

from PIL import Image, ImageDraw, ImageFont

NAVY = (10, 26, 51)
GOLD = (231, 206, 148)
WHITE = (255, 255, 255)
MUTED = (201, 212, 226)
W, H = 1200, 630
SITE = 'https://ezz-library.pages.dev'

# page -> (og slug, section key in resources.json / stats)
PAGES = {
    'ai.html': ('ai', 'ai'),
    'dev.html': ('dev', 'dev'),
    'design.html': ('design', 'design'),
    'marketing.html': ('marketing', 'marketing'),
    'earn.html': ('earn', 'earn'),
    'education.html': ('education', 'education'),
    'research.html': ('research', 'research'),
    'engineering.html': ('engineering', 'engineering'),
    'languages.html': ('languages', 'languages'),
    'selfdev.html': ('selfdev', 'selfdev'),
    'templates.html': ('templates', 'templates'),
    'management.html': ('management', 'management'),
    'islamic/index.html': ('islamic', None),
    'law/index.html': ('law', None),
    'life/index.html': ('life', None),
    'opps/index.html': ('opps', None),
    'lit.html': ('lit', 'lit'),
}

EXTRA = {
    'islamic': ('المكتبة الإسلامية', 'مصادر إسلامية موثقة: قرآن وتفسير وحديث وفتوى.'),
    'law': ('المكتبة القانونية', 'نصوص القوانين واللوائح والقرارات المصرية مع بحث في المواد.'),
    'life': ('دليل الخدمات اليومية', 'خطوات ورسوم الخدمات الحكومية المصرية الرسمية.'),
    'opps': ('بوابة الفرص', 'منح ووظائف ودورات متحققة من مصادرها الرسمية.'),
}


def font(size, bold=True):
    for name in (('NotoSansArabic-Bold.ttf', 'NotoSans-Bold.ttf') if bold else ('NotoSansArabic-Bold.ttf',)):
        p = os.path.join('fonts', name)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def latin(size, bold=True):
    for name in (('NotoSans-Bold.ttf', 'NotoSans-ExtraBold.ttf') if bold else ('NotoSans-Bold.ttf',)):
        p = os.path.join('fonts', name)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


AR_DIGITS = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')


def wrap(draw, text, f, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if draw.textlength(t, font=f) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def build_card(slug, title, sub, count_line, path):
    im = Image.new('RGB', (W, H), NAVY)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 10], fill=GOLD)
    d.text((W - 60, 54), 'مكتبة عز للذكاء الاصطناعي', font=font(34), fill=GOLD, anchor='ra')
    d.text((W - 60, 104), 'Ezz Digital Library with AI', font=latin(24), fill=MUTED, anchor='ra')
    y = 210
    for line in wrap(d, title, font(66), W - 140)[:3]:
        d.text((W - 60, y), line, font=font(66), fill=WHITE, anchor='ra')
        y += 86
    y += 10
    for line in wrap(d, sub, font(32, False), W - 160)[:2]:
        d.text((W - 60, y), line, font=font(32, False), fill=MUTED, anchor='ra')
        y += 46
    d.rectangle([W - 300, H - 110, W - 60, H - 106], fill=GOLD)
    d.text((W - 60, H - 96), count_line.translate(AR_DIGITS), font=font(30), fill=GOLD, anchor='ra')
    d.text((60, H - 96), 'ezz-library.pages.dev', font=latin(28), fill=MUTED, anchor='la')
    im.save(path, 'JPEG', quality=88)


def og_tags(title, desc, url, image):
    return [
        ('og:title', title),
        ('og:description', desc),
        ('og:type', 'website'),
        ('og:url', url),
        ('og:image', image),
        ('og:image:width', '1200'),
        ('og:image:height', '630'),
        ('og:site_name', 'مكتبة عز للذكاء الاصطناعي'),
        ('og:locale', 'ar_EG'),
        ('twitter:card', 'summary_large_image'),
    ]


def patch_page(path, tags, check):
    html = io.open(path, encoding='utf-8').read()
    missing = [t for t in tags if ('property="%s"' % t[0]) not in html and ('name="%s"' % t[0]) not in html]
    if check:
        return missing
    if not missing:
        return []
    block = ''.join('<meta %s="%s" content="%s">\n' % (
        'name' if t[0].startswith('twitter:') else 'property', t[0], t[1]) for t in missing)
    anchor = '<meta property="og:type" content="website">'
    if anchor in html:
        html = html.replace(anchor, anchor + '\n' + block.rstrip('\n'), 1)
    elif '</title>' in html:
        html = html.replace('</title>', '</title>\n' + block.rstrip('\n'), 1)
    else:
        return ['no anchor']
    io.open(path, 'w', encoding='utf-8').write(html)
    return []


def main(root, argv):
    os.chdir(root)
    check = '--check' in argv
    res = json.load(open('resources.json', encoding='utf-8'))
    stats = json.load(open('data/stats.json', encoding='utf-8'))
    by_sec = {}
    for r in res['resources']:
        by_sec[r['s']] = by_sec.get(r['s'], 0) + 1
    os.makedirs('og', exist_ok=True)
    problems = []
    for page, (slug, key) in PAGES.items():
        if not os.path.exists(page):
            continue
        html = io.open(page, encoding='utf-8').read()
        title = re.search(r'<title>([^<]*)</title>', html)
        title = title.group(1).split('—')[0].strip() if title else slug
        if key:
            n = by_sec.get(key, 0)
            count_line = '%d موردًا مجانيًا' % n
            desc = re.search(r'<meta name="description" content="([^"]*)"', html)
            desc = desc.group(1) if desc else title
        else:
            t, d = EXTRA[slug]
            title, desc = t, d
            count_line = {
                'islamic': '%d مصدرًا موثقًا' % stats.get('islamic', {}).get('sources', 0),
                'law': '%d نصًا · %d مادة' % (stats.get('laws', {}).get('texts', 0), stats.get('laws', {}).get('articles', 0)),
                'life': '%d خدمة' % len(json.load(open('data/life_services.json', encoding='utf-8')).get('services', [])),
                'opps': 'فرص متحققة',
            }[slug]
        img = 'og/%s.jpg' % slug
        if not check:
            build_card(slug, title, desc, count_line, img)
        elif not os.path.exists(img):
            problems.append('missing card %s' % img)
        tags = og_tags(title, desc, '%s/%s' % (SITE, page.replace('index.html', '').rstrip('/') or ''),
                       '%s/%s' % (SITE, img))
        miss = patch_page(page, tags, check)
        if miss:
            problems.append('%s missing %s' % (page, ', '.join(m[0] for m in miss)))
    if check:
        if problems:
            print('STALE: %d problem(s)' % len(problems))
            for p in problems:
                print('  -', p)
            return 1
        print('PASS og cards and tags are in place (%d pages)' % len(PAGES))
        return 0
    print('built %d og cards + patched pages' % len(PAGES))
    return 0


if __name__ == '__main__':
    root = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else '.'
    sys.exit(main(root, sys.argv[2:] if root != '.' else sys.argv[1:]))
