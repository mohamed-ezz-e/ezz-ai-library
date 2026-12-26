#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تطبيع صفحات القوانين اللي بيولّدها مولّد وكيل القانون (خارج الريبو).

المولّد بيرجّع صفحات ناقصة حاجتين ثابتين في باقي الموقع، وكل دفعة جديدة بترجّعهم
ناقصين تاني:

1) رابط «تخطي إلى المحتوى» + `<main id="main">` — بوابة الإتاحة (`audit_a11y.py`)
   بتفشل من غيرهم، ومستخدم الكيبورد مالوش طريق يعدّي الهيدر.
2) بلوك `<!--laws-stat:start/end-->` في `laws/index.html` — `laws_stat.py` بيكتب
   فيه أرقام المكتبة القانونية، ومن غير العلامات بيوقف الـchain كله.

السكربت idempotent: لو الحاجة موجودة مايعملهاش تاني.

    python3 tools/laws_normalize.py .
"""
import glob
import io
import os
import re
import sys

SKIP = '<a class="skip" href="#main">تخطي إلى المحتوى</a>'
START = '<!--laws-stat:start-->'
END = '<!--laws-stat:end-->'


def fix_skip_and_main(html):
    changed = []
    if 'class="skip"' not in html:
        m = re.search(r'<body[^>]*>', html)
        if m:
            html = html[:m.end()] + SKIP + html[m.end():]
            changed.append('skip')
    # main من غير id
    def add_id(m):
        tag = m.group(0)
        if 'id=' in tag:
            return tag
        changed.append('main-id')
        return tag[:-1] + ' id="main">'
    html = re.sub(r'<main(?![^>]*\bid=)[^>]*>', add_id, html, count=1)
    return html, changed


def fix_head(path, html):
    """كانونيكال + أيقونة SVG: المولّد بيرجّعهم ناقصين، وبوابة الـcanonical بترفض."""
    ch = []
    rel = path.replace(os.sep, '/')
    if rel == 'laws/index.html':
        url = 'https://ezz-library.pages.dev/laws/'
    else:
        url = 'https://ezz-library.pages.dev/' + rel[:-len('index.html')]
    tag = '<link rel="canonical" href="%s">' % url
    m = re.search(r'<link rel="canonical"[^>]*>', html)
    if m and m.start() > 6000:
        # بوابة الـcanonical بتقرا أول ٨ كيلوبايت بس، وصفحات القوانين عندها
        # <style> طويل في الهيد — فالمكان الصح بعد </title> مش بعد الأيقونات.
        html = html.replace(m.group(0), '', 1)
        m = None
    if not m:
        anchor = '</title>' if '</title>' in html else None
        if anchor:
            html = html.replace(anchor, anchor + '\n' + tag, 1)
        else:
            mm = re.search(r'<meta charset[^>]*>', html)
            anchor = mm.group(0) if mm else '<head>'
            html = html.replace(anchor, anchor + '\n' + tag, 1)
        ch.append('canonical')
    if 'rel="icon"' not in html:
        m = re.search(r'<link rel="canonical"[^>]*>', html)
        anchor = m.group(0) if m else '</title>'
        html = html.replace(anchor, anchor + '\n<link rel="icon" href="/logo.svg" type="image/svg+xml">', 1)
        ch.append('icon')
    return html, ch


FOOT = ('<p>© ٢٠٢٦ مكتبة عز — إعداد فريق مكتبة عز — جميع الحقوق محفوظة</p>'
        '<span class="f-follow"><a class="tg-follow" href="https://t.me/Ezz_library" target="_blank" '
        'rel="noopener noreferrer">تابع القناة على تيليجرام</a>'
        '<a class="fb-follow" href="https://www.facebook.com/groups/2669027500204753/" target="_blank" '
        'rel="noopener noreferrer">جروب المكتبة على فيسبوك</a></span>')


def fix_footer_and_js(path, html):
    """حقوق النشر وروابط القنوات + سكربت الإتاحة: المولّد بيولّد الفوتر ناقصهم."""
    ch = []
    prefix = '../../' if path.count(os.sep) >= 2 else '../'
    if 'جميع الحقوق محفوظة' not in html and '</footer>' in html:
        html = html.replace('</footer>', FOOT + '\n</footer>', 1)
        ch.append('footer')
    if 'a11y.js' not in html:
        tag = '<script src="%sa11y.js" defer></script>' % prefix
        if '</body>' in html:
            html = html.replace('</body>', tag + '\n</body>', 1)
            ch.append('a11y-js')
    return html, ch

def fix_stat_markers(html):
    if START in html and END in html:
        return html, []
    block = START + END
    m = re.search(r'</main>', html)
    if not m:
        return html, []
    html = html[:m.start()] + block + html[m.start():]
    return html, ['laws-stat']


def main(root='.'):
    os.chdir(root)
    touched = []
    for path in ['laws/index.html'] + sorted(glob.glob('laws/*/index.html')):
        if not os.path.exists(path):
            continue
        src = io.open(path, encoding='utf-8').read()
        html, ch = fix_skip_and_main(src)
        html, ch_head = fix_head(path, html)
        ch += ch_head
        html, ch_ftr = fix_footer_and_js(path, html)
        ch += ch_ftr
        if path == 'laws/index.html':
            html, ch2 = fix_stat_markers(html)
            ch += ch2
        if html != src:
            io.open(path, 'w', encoding='utf-8').write(html)
            touched.append((path, ch))
    print('laws normalize: %d page(s) touched' % len(touched))
    for p, ch in touched[:5]:
        print('  %s → %s' % (p, ','.join(ch)))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.')
