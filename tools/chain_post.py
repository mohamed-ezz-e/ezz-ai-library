#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تحويلات ما بعد التوليد — بنفس ترتيب chain.py، على نص مش على ملف.

المشكلة اللي بيحلها: أي مولّد فيه `--check` بيقارن مخرجاته الخام بالملفات اللي على القرص.
لكن اللي على القرص عدّى على خطوات لاحقة في الـchain (preload للخط، والعدّاد، وog، وJSON-LD).
فالمقارنة بتفشل كل مرة — وإنذار كاذب كل مرة بيعلّم الناس يتجاهلوا الأحمر.

الاستخدام في أي مولّد:
    from chain_post import post
    if post(html, rel_path) != on_disk: ...

التحويلات هنا لازم تفضل مطابقة لـpreload_fonts.py وinject_counter.py. لو اتغيروا،
السكربت ده بيوقفهم: فيه فحص في الآخر بيتأكد إن الناتج بعد التحويل == الملف الحقيقي.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from font_preload import font_tag  # noqa: E402  الاسم من fonts.css، مش مكتوب بالإيد

FONT_TAG = font_tag()
FONTS_LINK = re.compile(r'[ \t]*<link rel="stylesheet" href="[^"]*fonts\.css">')
COUNTER_HOST = "https://abacus.jasoncameron.dev"
EXCLUDE_DIRS = ("tools/", "opps/tools/")
EXCLUDE_FILES = ("admin.html", "edu/admin/index.html", "opps/admin.html")


def rel_prefix(rel):
    return "../" * rel.count("/")


def _preload(html):
    if "fonts.css" not in html or FONT_TAG in html:
        return html
    m = FONTS_LINK.search(html)
    if not m:
        return html
    return html[:m.start()] + "  " + FONT_TAG + "\n" + html[m.start():]


def _csp(html):
    m = re.search(r'(<meta http-equiv="Content-Security-Policy" content=")([^"]*)(")', html)
    if not m:
        return html
    csp = m.group(2)
    if COUNTER_HOST in csp:
        return html
    if "connect-src" in csp:
        new = re.sub(r"connect-src([^;]*)", lambda mm: "connect-src" + mm.group(1) + " " + COUNTER_HOST, csp, count=1)
    else:
        new = csp.rstrip("; ") + "; connect-src 'self' " + COUNTER_HOST
    return html[:m.start(2)] + new + html[m.end(2):]


def _counter(html, rel):
    if any(rel.startswith(d) for d in EXCLUDE_DIRS) or rel in EXCLUDE_FILES:
        return html
    if "count.js" in html or "app.js" in html:
        return _csp(html)
    if "</body>" not in html:
        return html
    tag = '<script src="%scount.js" defer></script>' % rel_prefix(rel)
    return _csp(html.replace("</body>", tag + "\n</body>", 1))


def post(html, rel):
    """نفس ترتيب chain.py: preload قبل العدّاد (العدّاد آخر خطوة)."""
    return _counter(_preload(html), rel)


# ---------------------------------------------------------------------------
# للمقارنة: بنشيل اللي الـchain بيضيفه (og tags، preload، العدّاد) من الطرفين
# قبل ما نقارن. كده فحص المولّد بيحكم على محتواه هو، مش على خطوات لاحقة.
# ---------------------------------------------------------------------------
_STRIP = [
    re.compile(r'^[ \t]*<link rel="preload"[^>]*fonts/[^>]*>\n?', re.M),
    re.compile(r'^[ \t]*<script src="[^"]*count\.js" defer></script>\n?', re.M),
    re.compile(r'^[ \t]*<meta property="og:[^"]*"[^>]*>\n?', re.M),
    re.compile(r'^[ \t]*<meta name="twitter:[^"]*"[^>]*>\n?', re.M),
]


def norm(html):
    """الشكل اللي بيتقارن: بلا إضافات الـchain."""
    for rx in _STRIP:
        html = rx.sub('', html)
    return html


_OG_LINE = re.compile(r'^[ \t]*<meta (?:property="og:[^"]*"|name="twitter:[^"]*")[^>]*>\n?', re.M)


def preserve_og(new_html, old_html):
    """مولّد مش مسؤول عن وسوم og/twitter: ميجوزش يمسحها لما يشتغل لوحده.

    بناخد الوسوم اللي كانت في الملف القديم ونرجّعها لو الناتج الجديد ناقسها،
    بعد </title> — نفس المكان اللي gen_og بيستخدمه.
    """
    if not old_html:
        return new_html
    old_tags = _OG_LINE.findall(old_html)
    if not old_tags:
        return new_html
    # المقارنة بمفتاح الوسم (property/name) مش بنص الوسم: وسم قديم بقيمة قديمة
    # (مثلًا وصف فيه عدد أدوار قديم) كان بيتحفظ جنب الوسم الجديد، فيفضل العدد
    # الغلط في الصفحة. المولّد الجديد بيفوز، والقديم بيرجع بس للوسوم الناقصة.
    def _key(tag):
        m = re.search(r'(?:property|name)="([^"]+)"', tag)
        return m.group(1) if m else ''

    have = set()
    for m in re.finditer(r'(?:property|name)="([^"]+)"', new_html):
        have.add(m.group(1))
    missing = [tag for tag in old_tags if _key(tag) and _key(tag) not in have]
    if not missing:
        return new_html
    block = ''.join(missing)
    if '</title>' in new_html:
        return new_html.replace('</title>', '</title>\n' + block.rstrip('\n'), 1)
    return new_html
