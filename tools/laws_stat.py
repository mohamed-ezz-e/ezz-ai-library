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


def counts(root="."):
    pages = sorted(glob.glob(os.path.join(root, "laws", "*", "index.html")))
    pending = 0
    for p in pages:
        if PENDING_MARK in io.open(p, encoding="utf-8").read():
            pending += 1
    return len(pages), len(pages) - pending, pending


def block(total, full, pending, articles, official):
    # الترتيب هنا مُلزِم: build_stats وverify_roundtrip بيقروا التلات أرقام بالترتيب
    # (نصوص، مواد، روابط رسمية). التفصيل بيقع في وصف الرقم الأول، مش كرقم رابع.
    return (START +
            '<div class="stat">'
            '<div><b>%d</b><span>نصًا: %d كامل النص + %d بطاقة قيد الاستخراج</span></div>'
            '<div><b>%d</b><span>مادة</span></div>'
            '<div><b>%d</b><span>نصًا برابط رسمي متحقق</span></div>'
            '</div>' % (total, full, pending, articles, official) + END)


def main(root="."):
    page = os.path.join(root, "laws", "index.html")
    total, full, pending = counts(root)
    s = io.open(page, encoding="utf-8").read()
    if START not in s:
        print("laws_stat: markers missing in laws/index.html")
        return 1
    # المادّة وعدد الروابط الرسمية أرقام موجودة في الصفحة أصلًا وبيقراها build_stats
    # بالترتيب؛ بنحافظ عليها زي ما هي وبنعيد حساب نص النصوص بس.
    old_block = re.search(re.escape(START) + r".*?" + re.escape(END), s, re.S).group(0)
    nums = re.findall(r"<b>(\d+)</b>", old_block)
    articles = int(nums[1]) if len(nums) > 1 else 0
    official = int(nums[2]) if len(nums) > 2 else 0
    s = re.sub(re.escape(START) + r".*?" + re.escape(END),
               block(total, full, pending, articles, official), s, count=1,
               flags=re.S)
    io.open(page, "w", encoding="utf-8").write(s)
    print("laws stat: %d pages = %d full text + %d awaiting extraction"
          % (total, full, pending))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
