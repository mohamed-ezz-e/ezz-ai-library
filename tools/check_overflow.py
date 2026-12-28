#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة التمرير الأفقي: بتقيس الحقيقة ورا `overflow-x:clip`.

  python3 tools/check_overflow.py .            # فحص (FAIL لو فيه زيادة)
  python3 tools/check_overflow.py . --report   # سرد بلا فشل

`overflow-x:clip` على `html,body` بيدي الزائر تجربة نضيفة — بس **بيخفي العيب
مش بيصلحه**. من غيره ظهر ٣٧px على `/catalog/s/ai` عند ٣٢٠، ومن غيره الـ٦px في
`ai.html` فضلت مستخبية شهور (قرار main ٢٨ ديسمبر).

فالبوابة دي بتشيل الـclip **مؤقتًا** في المتصفح، وتقيس `scrollWidth - clientWidth`
على ٣٢٠ و٣٩٠. أي زيادة = FAIL برقمها، عشان اللي يظهر جديد مايتخباش.

بتشتغل بمتصفح حقيقي (Playwright + Chrome) على ملفات الموقع نفسها.
"""
import os
import sys

PAGES = [
    'index.html',
    'ai.html',
    'catalog/index.html',
    'catalog/s/ai.html',
    'books/index.html',
    'islamic/index.html',
    'islamic/manuscripts.html',
    'opps/index.html',
    'r/AI-0005.html',
    'about.html',
]
VIEWPORTS = [(320, 800), (390, 844)]
# كل قناع، مش القاعدة اللي نعرفها: أي overflow-x على أي عنصر (زي
# body[data-lib-shell]{overflow-x:clip}) بيخفي تمرير حقيقي. القناع الواحد اللي
# بتشيله الأداة = قياس على حالة مقنّعة = طمأنينة كاذبة.
STRIP = 'html,body{overflow-x:visible!important;max-width:none!important}'
# الوضع الواسع: بيشيل **كل** قناع overflow-x على أي عنصر. ده تشخيص مش حكم:
# عنصر بـoverflow-x:auto (جدول بيتسحب) هو تصميم مش عيب، ولو شيلناه الصفحة
# بتوسع. فالوضع الواسع بيكشف القدوة، والحكم بيتعمل على الحالة المنشورة.
STRIP_ALL = ('*,*::before,*::after{overflow-x:visible!important}'
             'html,body{max-width:none!important}')
# جرد الأقنعة: كل عنصر بيعلن overflow-x غير visible في الـCSS المنشور.
MASK_INVENTORY = '''(() => {
  const out = [];
  for (const el of document.querySelectorAll('*')) {
    const cs = getComputedStyle(el);
    if (cs.overflowX !== 'visible') {
      out.push((el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') +
        (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\\s+/).slice(0,2).join('.') : '')) + ':' + cs.overflowX);
    }
  }
  return out;
})()'''


def main(argv):
    root = [a for a in argv[1:] if not a.startswith('--')]
    root = root[0] if root else '.'
    report = '--report' in argv
    strip_all = '--strip-all' in argv
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print('SKIP: Playwright مش متاح — البوابة مش هتقدر تقيس (مش FAIL)')
        return 3

    fails = []
    rows = []
    try:
        pw = sync_playwright().start()
        browser = pw.chromium.launch(args=['--no-sandbox'])
    except Exception as e:  # noqa: BLE001
        print('SKIP: Playwright متاح لكن المتصفح نفسه مش قابل للتشغيل (%s) — '
              'البوابة مش هتقدر تقيس، ومش FAIL' % type(e).__name__)
        return 3
    try:
        for w, h in VIEWPORTS:
            page = browser.new_page(viewport={'width': w, 'height': h})
            for rel in PAGES:
                path = os.path.join(root, rel)
                if not os.path.exists(path):
                    continue
                page.goto('file://' + os.path.abspath(path), wait_until='load')
                page.add_style_tag(content=STRIP_ALL if strip_all else STRIP)
                if '--masks' in argv and rel == PAGES[0]:
                    try:
                        print('  أقنعة %s: %s' % (rel, page.evaluate(MASK_INVENTORY)))
                    except Exception as e:  # noqa: BLE001
                        print('  جرد الأقنعة فشل: %s' % type(e).__name__)
                page.wait_for_timeout(120)
                sw, cw = page.evaluate(
                    '[document.documentElement.scrollWidth, document.documentElement.clientWidth]')
                over = sw - cw
                rows.append((w, rel, sw, cw, over))
                if over > 0:
                    fails.append('%spx · %s: scrollWidth %d · clientWidth %d → **%dpx**'
                                 % (w, rel, sw, cw, over))
            page.close()
        browser.close()
    finally:
        try:
            browser.close()
        except Exception:  # noqa: BLE001
            pass

    print('قياس التمرير الأفقي (والـclip متشال):')
    for w, rel, sw, cw, over in rows:
        mark = '✗' if over > 0 else '✓'
        print('  %s %-26s %dpx  %d/%d  %+d' % (mark, rel, w, sw, cw, over))
    if fails:
        print('FAIL — %d حالة فيها تمرير أفقي:' % len(fails))
        for f in fails:
            print('  ' + f)
        return 1
    if not report:
        print('OK: مفيش تمرير أفقي على ٣٢٠ ولا ٣٩٠ (ورا الـclip)')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
