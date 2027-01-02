#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Every published page must count visits, and its CSP must let the counter through.

Fails the build when a page has neither app.js nor count.js, or when it counts
but its own CSP meta blocks the counter host (a silent zero).

    python3 tools/check_counter.py [root]
"""
import glob
import io
import os
import re
import sys

HOST = "https://abacus.jasoncameron.dev"
EXCLUDE_DIRS = ("tools/", "opps/tools/")
EXCLUDE_FILES = ("admin.html", "edu/admin/index.html", "opps/admin.html",
                 # صفحة استقبال رمز التفويض: noindex، بتعرض الرمز من الرابط وبس،
                 # وعدّها بيزوّد رقم «تحميل الصفحة» برمز تفويض — ممنوع تتعد.
                 "oauth/index.html")
# ملفات تحقق ملكية الموقع عند جوجل — مش صفحات
EXCLUDE_PREFIX = ("google",)


def main(root="."):
    missing, blocked, total = [], [], 0
    for path in sorted(glob.glob(os.path.join(root, "**", "*.html"), recursive=True)):
        rel = os.path.relpath(path, root).replace(os.sep, "/")
        if rel.startswith(".git/") or any(rel.startswith(d) for d in EXCLUDE_DIRS) or rel in EXCLUDE_FILES or os.path.basename(rel).startswith(EXCLUDE_PREFIX):
            continue
        total += 1
        s = io.open(path, encoding="utf-8").read()
        counts = "count.js" in s or "app.js" in s
        if not counts:
            missing.append(rel)
            continue
        m = re.search(r'<meta http-equiv="Content-Security-Policy" content="([^"]*)"', s)
        if m and "connect-src" in m.group(1) and HOST not in m.group(1):
            blocked.append(rel)
    for r in missing[:10]:
        print("  ✗ بلا عدّاد:", r)
    for r in blocked[:10]:
        print("  ✗ CSP بيمنع العدّاد:", r)
    ok = not missing and not blocked
    print("counter: %d صفحة منشورة · بلا عدّاد %d · CSP مانع %d · %s"
          % (total, len(missing), len(blocked), "OK" if ok else "فشل"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
