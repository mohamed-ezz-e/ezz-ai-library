#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Write the law-library stat line from the pages themselves (idempotent).

A page that says «ولم يُستخرج نصه بعد» is a card awaiting extraction; the rest
carry a full text. Counting here keeps the number honest instead of typed.

    python3 tools/laws_stat.py [root]
"""
import glob
import io
import json
import os
import re
import sys

PENDING_MARK = "ولم يُستخرج نصه بعد"
START = "<!--laws-stat:start-->"
END = "<!--laws-stat:end-->"


ART_RE = re.compile(r'class="art"')
OFFICIAL_RE = re.compile(r'<a[^>]+href="https?://[^"]*gov\.eg')


def counts(root="."):
    """نصوص/كامل/قيد الاستخراج + عدد المواد + عدد النصوص اللي ليها رابط رسمي.

    المواد بتتحسب من العناصر نفسها (`class="art"`) — مش من رقم مكتوب. الرابط
    الرسمي = صفحة فيها <a href> على دومين حكومي (gov.eg).
    """
    pages = sorted(glob.glob(os.path.join(root, "laws", "*", "index.html")))
    pending = articles = official = 0
    for p in pages:
        s = io.open(p, encoding="utf-8").read()
        if PENDING_MARK in s:
            pending += 1
        articles += len(ART_RE.findall(s))
        if OFFICIAL_RE.search(s):
            official += 1
    return len(pages), len(pages) - pending, pending, articles, official


def block(total, full, pending, articles, official):
    # الترتيب هنا مُلزِم: build_stats وverify_roundtrip بيقروا التلات أرقام بالترتيب
    # (نصوص، مواد، روابط رسمية). التفصيل بيقع في وصف الرقم الأول، مش كرقم رابع.
    return (START +
            '<div class="stat">'
            '<div><b data-num="1">%d</b><span>نصًا: %d كامل النص + %d بطاقة قيد الاستخراج</span></div>'
            '<div><b data-num="1">%d</b><span>مادة</span></div>'
            '<div><b data-num="1">%d</b><span>نصًا برابط رسمي</span></div>'
            '</div>' % (total, full, pending, articles, official) + END)


def main(root="."):
    page = os.path.join(root, "laws", "index.html")
    total, full, pending, articles, official = counts(root)
    s = io.open(page, encoding="utf-8").read()
    if START not in s:
        print("laws_stat: markers missing in laws/index.html")
        return 1
    # التلات أرقام بتتحسب من الصفحات نفسها كل مرة. كان بيفضل رقمين من البلوك
    # القديم، فلما البلوك اتولد فاضي (علامات لسه من غير محتوى) كتب أصفار وثبّتها.
    if total and articles == 0:
        print("laws_stat: عدد المواد طلع صفر مع %d صفحة — وقفت بدل ما أكتب صفر" % total)
        return 1
    s = re.sub(re.escape(START) + r".*?" + re.escape(END),
               block(total, full, pending, articles, official), s, count=1,
               flags=re.S)
    io.open(page, "w", encoding="utf-8").write(s)
    print("laws stat: %d pages = %d full text + %d awaiting extraction"
          % (total, full, pending))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
