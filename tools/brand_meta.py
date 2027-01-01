#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""صورة المكتبة الرسمية في الميتا: og:image + شعار الـOrganization في JSON-LD.

اللوجو المعتمد (٢٧/١٢/٢٠٢٦) اتولّد منه `og-image.png` (1200×630) و`logo-512.png`،
والهيدر والـfavicon بياخدوا `logo.svg` نفسه. السكربت ده بيمشي على كل الصفحات
ويضيف/يصلّح الوسمين، ومن غير تكرار: الصفحة اللي فيها الوسم بالقيمة الصح ما بتتلمسش.

    python3 tools/brand_meta.py            # كل *.html
    python3 tools/brand_meta.py --check    # exit 1 لو صفحة ناقصة
"""
import io
import json
import os
import re
import sys

BASE = 'https://ezz-library.pages.dev'
COVER = BASE + '/assets/poster/cover-17-libraries-square-2027-01-01.png'
OG = COVER  # (١ يناير ٢٠٢٧) صورة المشاركة = غلاف ١٧ مكتبة المربع، مش اللوجو
LOGO = BASE + '/logo-512.png'
SKIP_DIRS = ('.git', 'node_modules', 'pagefind', 'data', 'tools', 'tests')



VERIFY_FILE = os.path.join('data', 'site-verification.json')


def verification_tags():
    """(١ يناير ٢٠٢٧) مسار تحقق ملكية الموقع — Google Search Console وBing.

    القيم بتتحط في data/site-verification.json (فاضية لحد ما الحسابين يتعملوا).
    الملف فاضي = مفيش وسم خالص: ممنوع نطلع وسم تحقق بقيمة فاضية على اللايف.
    أول ما القيمة تتكتب، أول تشغيل للبايبلاين بيحط الوسم على كل صفحة.
    """
    try:
        with io.open(VERIFY_FILE, encoding='utf-8') as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        return ''
    tags = ''
    google = (data.get('google') or '').strip()
    bing = (data.get('bing') or '').strip()
    if google:
        tags += '<meta name="google-site-verification" content="%s">\n' % google
    if bing:
        tags += '<meta name="msvalidate.01" content="%s">\n' % bing
    return tags

def pages(root='.'):
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            if f.endswith('.html'):
                yield os.path.join(base, f)


def main(argv):
    check = '--check' in argv
    missing, touched = [], 0
    for path in sorted(pages('.')):
        if os.path.basename(path).startswith('google'):
            continue
        h = io.open(path, encoding='utf-8').read()
        new = h
        if 'property="og:image"' not in new:
            tag = ('<meta property="og:image" content="%s">\n'
                   '<meta property="og:image:width" content="1200">\n'
                   '<meta property="og:image:height" content="630">\n'
                   '<meta name="twitter:card" content="summary_large_image">\n' % OG)
            i = new.find('</head>')
            if i != -1:
                new = new[:i] + tag + new[i:]
        new = re.sub(r'"logo":"[^"]*"', '"logo":"%s"' % LOGO, new)
        # صورة المشاركة: غلاف ١٧ مكتبة المربع، وog وtwitter الاتنين عليها.
        new = re.sub(r'(<meta property="og:image" content=")[^"]*(")', lambda m: m.group(1) + COVER + m.group(2), new)
        new = re.sub(r'(<meta property="og:image:width" content=")[^"]*(")', lambda m: m.group(1) + '1080' + m.group(2), new)
        new = re.sub(r'(<meta property="og:image:height" content=")[^"]*(")', lambda m: m.group(1) + '1080' + m.group(2), new)
        if 'name="twitter:image"' in new:
            new = re.sub(r'(<meta name="twitter:image" content=")[^"]*(")', lambda m: m.group(1) + COVER + m.group(2), new)
        else:
            k = new.find('<meta property="og:image"')
            if k != -1:
                e = new.find('>', k)
                new = new[:e+1] + '<meta name="twitter:image" content="%s">' % COVER + new[e+1:]
        vt = verification_tags()
        if vt and 'google-site-verification' not in new and 'msvalidate.01' not in new:
            j = new.find('</head>')
            if j != -1:
                new = new[:j] + vt + new[j:]
        if new != h:
            missing.append(path)
            if not check:
                io.open(path, 'w', encoding='utf-8').write(new)
                touched += 1
    if check:
        print('%d صفحة ناقصها brand meta' % len(missing))
        for p in missing[:10]:
            print('  ' + p)
        return 1 if missing else 0
    print('brand meta على %d صفحة' % touched)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
