#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""حارس صفحات القوانين اللي بيولّدها مولّد وكيل القانون (خارج الريبو).

المولّد بقى بيطلّع ستة أشياء كانت ناقصة قبل كده (canonical · أيقونات وtheme-color ·
skip link · main#main · سكريبتات الإتاحة · سطر الحقوق وروابط القنوات في الفوتر).
السكربت ده بيفحصهم ويفشل بصوت عالي لو أي واحد رجع ناقص في دفعة جديدة.

الحاجة الوحيدة اللي بيكمّلها بنفسه: علامات `laws_stat` في `laws/index.html`
(`laws_stat.py` بيكتب أرقام المكتبة القانونية بينهم). العلامات تعليقات HTML —
مش باينة في المتصفح، عشان كده البحث في الصفحة مش بيلاقيها.

    python3 tools/laws_normalize.py .
"""
import glob
import io
import os
import re
import sys

START = '<!--laws-stat:start-->'
END = '<!--laws-stat:end-->'
MUST = {
    'canonical': 'rel="canonical"',
    'icon': 'rel="icon"',
    'apple-touch': 'apple-touch-icon',
    'theme': 'name="theme-color"',
    'skip': 'class="skip"',
    'main-id': 'id="main"',
    'a11y-js': 'a11y.js',
    'footer': 'جميع الحقوق محفوظة',
}


def main(root='.'):
    os.chdir(root)
    pages = ['laws/index.html'] + sorted(glob.glob('laws/*/index.html'))
    missing = []
    for path in pages:
        if not os.path.exists(path):
            continue
        html = io.open(path, encoding='utf-8').read()
        for name, needle in MUST.items():
            if needle not in html:
                missing.append((path, name))
        if path == 'laws/index.html' and (START not in html or END not in html):
            m = re.search(r'</main>', html)
            if m:
                html = html[:m.start()] + START + END + html[m.start():]
                io.open(path, 'w', encoding='utf-8').write(html)
                print('laws normalize: laws-stat markers added to laws/index.html')
    if missing:
        print('FAIL: المولّد رجّع %d صفحة ناقصة حاجة من ستة:' % len({p for p, _ in missing}))
        for path, name in missing[:10]:
            print('  %s — ناقص: %s' % (path, name))
        return 1
    print('laws normalize: %d صفحة فيها الستة كلهم + علامات laws-stat' % len(pages))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
