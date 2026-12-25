#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مصدر واحد لاسم ملف الخط المسبق التحميل.

الاسم كان مكتوب بالإيد في مكانين (preload_fonts.py وchain_post.py)، وواحد منهم
كان ناقص حرف، فـ٤٦٥ صفحة كانت بتعمل preload لملف مش موجود.

هنا الاسم بيتقرأ من `fonts.css` نفسه — المصدر اللي المتصفح بيستخدمه فعلًا — فمفيش
نسختين يختلفوا. لو fonts.css اتغير، الوسم بيتغير معاه.

    from font_preload import font_file, font_tag
"""
import io
import os
import re

CSS_URL_RE = re.compile(r'url\((fonts/[^)\s]+\.woff2)\)')


def font_file(root="."):
    """أول ملف woff2 مذكور في fonts.css، زي ما المتصفح بيقراه."""
    css = os.path.join(root, "fonts.css")
    if not os.path.exists(css):
        # من tools/ بنشوف جذر المستودع
        css = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts.css")
    s = io.open(css, encoding="utf-8").read()
    m = CSS_URL_RE.search(s)
    if not m:
        raise SystemExit("fonts.css مفيهوش أي url(fonts/*.woff2)")
    return "/" + m.group(1)


def font_tag(root="."):
    return ('<link rel="preload" href="%s" as="font" type="font/woff2" crossorigin>'
            % font_file(root))


if __name__ == "__main__":
    print(font_file())
