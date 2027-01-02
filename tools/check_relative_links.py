#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة: أي لينك نسبي لازم يتحلّ بنفس طريقة المتصفح على المسار المنشور.

السبب (٣٠ ديسمبر ٢٠٢٦): صفحات `/lit/countries` و`/lit/languages` و`/lit/rights`
بتتخدم على مسار **من غير شرطة في الآخر**. فـ`../rights.html` ما بترجعش لـ`/lit/`
— المتصفح بيشيل آخر جزء من المسار (`countries`) ويرجع لفوق، فبيطلب
`/rights.html` (٤٠٤). و`../lit.css` بقت بتطلب `/lit.css` (٤٠٤) بدل `/lit/lit.css`.
كل اللينكات دي بتشتغل في المحرّر وبتبوظ على اللايف — وده اللي ضحك علينا.

البوابة بتحسب المسار المنشور لكل ملف، بتحل كل لينك نسبي عليه، وبتفشل لو الهدف
مش موجود في المستودع.

    python3 tools/check_relative_links.py .
"""
import glob
import os
import re
import sys
from urllib.parse import unquote, urlsplit

SKIP = ('node_modules/', '.git/', 'data/downloads/', 'tools/')
SKIP_EXT = ('.css', '.js', '.png', '.jpg', '.jpeg', '.webp', '.svg', '.ico',
            '.woff', '.woff2', '.json', '.xml', '.txt', '.pdf', '.mp4')


def served_path(rel):
    """المسار اللي الموقع بيخدم بيه الملف: /lit/countries.html → /lit/countries"""
    p = '/' + rel.replace(os.sep, '/')
    if p.endswith('/index.html'):
        return p[:-len('index.html')]
    if p.endswith('.html'):
        return p[:-len('.html')]
    return p


def resolve(base, href):
    """يحل لينك نسبي على المسار المنشور — نفس منطق المتصفح."""
    if not href or href.startswith(('#', '?', '/', 'http:', 'https:', 'mailto:', 'tel:', 'data:', 'javascript:')):
        return None
    href = urlsplit(href).path
    if not href:
        return None
    segs = [s for s in base.split('/') if s]
    if not base.endswith('/'):
        segs = segs[:-1]          # آخر جزء من المسار اسم صفحة، مش مجلد
    for part in href.split('/'):
        if part in ('', '.'):
            continue
        if part == '..':
            if segs:
                segs.pop()
            continue
        segs.append(part)
    return '/' + '/'.join(segs)


def exists(path):
    rel = unquote(path).lstrip('/')
    if rel == '':
        rel = 'index.html'
    for cand in (rel, rel + '.html', rel + '/index.html', rel.rstrip('/') + '/index.html'):
        if os.path.isfile(cand):
            return True
    return False


def main(root='.'):
    fails = []
    checked = 0
    for f in glob.glob(os.path.join(root, '**/*.html'), recursive=True):
        rel = os.path.relpath(f, root)
        if any(rel.startswith(s) for s in SKIP):
            continue
        h = open(f, encoding='utf-8', errors='replace').read()
        # كود الجافاسكريبت بيبني لينكات في وقت التشغيل — مش لينك ثابت في الصفحة.
        h = re.sub(r'(?is)<script.*?</script>', '', h)
        base = served_path(rel)
        for m in re.finditer(r'(?:href|src)="([^"]+)"', h):
            target = resolve(base, m.group(1))
            if target is None:
                continue
            if "'+" in m.group(1) or '{{' in m.group(1):
                continue
            if target.endswith(SKIP_EXT) or '.' in os.path.basename(target):
                checked += 1
                if not exists(target):
                    fails.append('%s (من %s) → %s مش موجود' % (m.group(1), base, target))
            else:
                checked += 1
                if not exists(target):
                    fails.append('%s (من %s) → %s مش موجود' % (m.group(1), base, target))
    if fails:
        print('FAIL — %d لينك نسبي مش بيتحل على المسار المنشور:' % len(fails))
        for x in sorted(set(fails))[:40]:
            print('  ' + x)
        if len(set(fails)) > 40:
            print('  ... و%d كمان' % (len(set(fails)) - 40))
        return 1
    print('OK: %d لينك نسبي كلهم بيتحلّوا على مسارات موجودة' % checked)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
