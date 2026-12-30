#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ارسم أيقونات البلاطات مرة واحدة PNG — عشان النشر ما يحتاجش متصفح.

المصدر هو مسارات الـSVG في `tools/tile_data.py` (نفس مسارات مواصفة وكيل التصميم).
بترسم بمتصفح مرة واحدة هنا، وبتتكومّت في `assets/tile-icons/<slug>.png` بمقاس
٨٨×٨٨ (٢× الحجم النهائي ٤٤×٤٤) عشان تفضل حادة على الشاشات عالية الكثافة.

    python3 tools/make_tile_icons.py            # يرسم الموجود ناقص فقط
    python3 tools/make_tile_icons.py --force    # يعيد رسم الكل

السبب (قرار main ٣٠ ديسمبر ٢٠٢٦): `tools/gen_posters.py` بيشتغل في
`tools/prepare_publish.sh` وفي `.github/workflows/canonical-drift.yml` على
ubuntu-latest. لو الرسم احتاج متصفح، النشر يتوقف لسبب مالوش علاقة بالمحتوى —
زي ما حصل ٢٨ ديسمبر مع بوابة ختم الـPDF لما poppler مكانش موجود على الرانر.
"""
import os
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tile_data  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets', 'tile-icons')
SIZE = 88           # 2x the 44px icon zone
STROKE = 1.6        # the spec's stroke on a 24x24 viewBox

PAGE = """<!doctype html><html><head><meta charset="utf-8"><style>
html,body{margin:0;padding:0;background:transparent}
svg{display:block;width:%dpx;height:%dpx}
</style></head><body>
<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="%s"
     stroke-linecap="round" stroke-linejoin="round" width="%d" height="%d">%s</svg>
</body></html>""" % (SIZE, SIZE, STROKE, SIZE, SIZE, '%s')


def chrome():
    for name in ('google-chrome', 'chromium', 'chromium-browser'):
        p = shutil.which(name)
        if p:
            return p
    return None


def render(browser, slug, path, workdir):
    html = os.path.join(workdir, slug + '.html')
    with open(html, 'w', encoding='utf-8') as f:
        paths = dict(tile_data.ICONS)
        paths.update(getattr(tile_data, 'EXTRA_ICONS', {}))
        f.write(PAGE % paths[slug])
    cmd = [browser, '--headless=new', '--no-sandbox', '--disable-gpu',
           '--hide-scrollbars', '--force-device-scale-factor=1',
           '--default-background-color=00000000',
           '--window-size=%d,%d' % (SIZE, SIZE),
           '--screenshot=' + path, 'file://' + html]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if not os.path.exists(path):
        raise SystemExit('فشل رسم %s: %s' % (slug, (r.stderr or r.stdout)[-300:]))


def main():
    force = '--force' in sys.argv
    browser = chrome()
    if not browser:
        print('FAIL: مفيش متصفح في البيئة — الأيقونات لازم تترسم على جهاز فيه واحد '
              'وبعدها تتكومّت. النشر نفسه مش محتاج المتصفح.')
        return 3
    os.makedirs(OUT, exist_ok=True)
    made, kept = [], []
    with tempfile.TemporaryDirectory() as tmp:
        every = list(tile_data.NAMES) + list(getattr(tile_data, 'EXTRA_NAMES', []))
        for slug, _name in every:
            path = os.path.join(OUT, slug + '.png')
            if os.path.exists(path) and not force:
                kept.append(slug)
                continue
            render(browser, slug, path, tmp)
            made.append(slug)
    print('أيقونات: %d مرسومة، %d موجودة قبل كده — المجلد %s'
          % (len(made), len(kept), os.path.relpath(OUT, ROOT)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
