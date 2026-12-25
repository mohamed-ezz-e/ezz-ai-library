#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Put the visit counter on every published page (idempotent).

Pages that load app.js already count from inside app.js; every other page gets
count.js. The counter only fires if the page's CSP allows the host, so a page
that carries its own CSP meta gets abacus added to connect-src.

Excluded on purpose: /tools/ (never published) and the admin pages (internal).

    python3 tools/inject_counter.py [root]
"""
import glob
import io
import os
import re
import sys

HOST = "https://abacus.jasoncameron.dev"
TAG = '<script src="%scount.js" defer></script>'
EXCLUDE_DIRS = ("tools/", "opps/tools/")
EXCLUDE_FILES = ("admin.html", "edu/admin/index.html", "opps/admin.html")
# ملفات تحقق ملكية الموقع عند جوجل — مش صفحات
EXCLUDE_PREFIX = ("google",)


def rel_prefix(path):
    depth = path.count("/")
    return "../" * depth


def patch_csp(s):
    m = re.search(r'(<meta http-equiv="Content-Security-Policy" content=")([^"]*)(")', s)
    if not m:
        return s, False
    csp = m.group(2)
    if HOST in csp:
        return s, False
    if "connect-src" in csp:
        new = re.sub(r"connect-src([^;]*)", lambda mm: "connect-src" + mm.group(1) + " " + HOST, csp, count=1)
    else:
        new = csp.rstrip("; ") + "; connect-src 'self' " + HOST
    return s[:m.start(2)] + new + s[m.end(2):], True


def main(root="."):
    added = csp_fixed = skipped = excluded = 0
    for path in sorted(glob.glob(os.path.join(root, "**", "*.html"), recursive=True)):
        rel = os.path.relpath(path, root).replace(os.sep, "/")
        if rel.startswith(".git/") or any(rel.startswith(d) for d in EXCLUDE_DIRS) or rel in EXCLUDE_FILES:
            excluded += 1
            continue
        s = io.open(path, encoding="utf-8").read()
        if "count.js" in s or "app.js" in s:
            fixed_s, fixed = patch_csp(s)
            if fixed:
                io.open(path, "w", encoding="utf-8").write(fixed_s)
                csp_fixed += 1
            skipped += 1
            continue
        tag = TAG % rel_prefix(rel)
        if "</body>" not in s:
            continue
        s = s.replace("</body>", tag + "\n</body>", 1)
        s, fixed = patch_csp(s)
        csp_fixed += 1 if fixed else 0
        io.open(path, "w", encoding="utf-8").write(s)
        added += 1
    print("counter: %d صفحة اتضاف لها العدّاد · %d CSP اتظبط · %d كانت فيها عدّاد · %d مستثناة"
          % (added, csp_fixed, skipped, excluded))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
