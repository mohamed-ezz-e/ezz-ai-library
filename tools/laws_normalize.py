#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""حارس صفحات القوانين اللي بيولّدها مولّد وكيل القانون (خارج الريبو).

المولّد بقى بيطلّع ستة أشياء كانت ناقصة قبل كده (canonical · أيقونات وtheme-color ·
skip link · main#main · سكريبتات الإتاحة · سطر الحقوق وروابط القنوات في الفوتر).
السكربت ده بيفحصهم ويفشل بصوت عالي لو أي واحد رجع ناقص في دفعة جديدة.

بقى **حارس بس** — ما بيكتبش حاجة في الصفحات. المولّد بقى بيطلّع العلامات كمان:
`<!--laws-stat:start-->` و`<!--laws-stat:end-->` في `laws/index.html`، و`laws_stat.py`
بيكتب أرقام المكتبة القانونية بينهم. العلامات تعليقات HTML — مش باينة في المتصفح.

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
# العلامات في الفهرس بس، مش في صفحات المواد
MUST_INDEX = {'laws-stat': START}


def main(root='.'):
    os.chdir(root)
    pages = ['laws/index.html'] + sorted(glob.glob('laws/*/index.html'))
    missing = []
    for path in pages:
        if not os.path.exists(path):
            continue
        html = io.open(path, encoding='utf-8').read()
        need = dict(MUST)
        if path == 'laws/index.html':
            need.update(MUST_INDEX)
        for name, needle in need.items():
            if needle not in html:
                missing.append((path, name))
        if path == 'laws/index.html' and (START not in html or END not in html):
            missing.append((path, 'laws-stat markers'))
    if missing:
        print('FAIL: المولّد رجّع %d صفحة ناقصة حاجة من ستة:' % len({p for p, _ in missing}))
        for path, name in missing[:10]:
            print('  %s — ناقص: %s' % (path, name))
        return 1
    print('laws normalize: %d صفحة فيها الستة كلهم + علامات laws-stat' % len(pages))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
