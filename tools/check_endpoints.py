#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The Islamic assistant must go through our own /api/ask proxy, always.

Two agents deployed this page on the same night and one reverted the other.
This check makes the wiring fail loudly instead of silently going back:

  islamic/assistant.html   ENDPOINT = '/api/ask'      (never a worker URL in public HTML)
  functions/api/ask.js     UPSTREAM = 'https://ezz-islamic-ask.dmohamedomar7.workers.dev/'

    python3 tools/check_endpoints.py [root]
"""
import io
import os
import re
import sys

PAGE = os.path.join("islamic", "assistant.html")
FUNC = os.path.join("functions", "api", "ask.js")
PAGE_WANT = "var ENDPOINT = '/api/ask';"
FUNC_WANT = "const UPSTREAM = 'https://ezz-islamic-ask.dmohamedomar7.workers.dev/';"
BANNED = re.compile(r"dmohamedomar7\.workers\.dev")


def main(root="."):
    fails = []
    page = io.open(os.path.join(root, PAGE), encoding="utf-8").read()
    func = io.open(os.path.join(root, FUNC), encoding="utf-8").read()
    if PAGE_WANT not in page:
        fails.append("%s: ENDPOINT لازم يكون '/api/ask'" % PAGE)
    if FUNC_WANT not in func:
        fails.append("%s: UPSTREAM لازم يكون ezz-islamic-ask" % FUNC)
    # الرابط المباشر للـworker ممنوع في أي صفحة منشورة (فيه اسم صاحب المكتبة)
    for base, _dirs, files in os.walk(root):
        if "/.git" in base:
            continue
        for f in files:
            if not f.endswith((".html", ".js")):
                continue
            p = os.path.join(base, f)
            if os.path.relpath(p, root) == FUNC:
                continue
            # (١ يناير ٢٠٢٧) كود الوركر المستقل سيرفر-سايد زي الـFunction بالظبط،
            # ومش بيتقدّم للزائر كصفحة. القاعدة دي على **الصفحات المنشورة**،
            # فالاستثناء هنا مش فتح باب: أي صفحة HTML فيها الرابط لسه بتفشل.
            if os.path.relpath(p, root).startswith(os.path.join("workers", "")):
                continue
            t = io.open(p, encoding="utf-8", errors="ignore").read()
            if BANNED.search(t):
                fails.append("%s: فيه رابط worker مباشر — لازم يمر على /api/ask" % p)
    for f in fails:
        print("  ✗", f)
    print("endpoints: %s" % ("OK" if not fails else "%d مشكلة" % len(fails)))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
