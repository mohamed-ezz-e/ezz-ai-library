#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Every education subject page must carry the site's standard head.

These pages arrive from another agent as hand-built HTML and are not produced by
a generator, so nothing regenerates them — which is exactly how they go stale.
This check is their chain step: it fails the build if any of them loses the CSP
meta, the canonical (extensionless, matching its own path), the font preload or
a11y.js.

    python3 tools/check_edu_subjects.py [root]
"""
import glob
import io
import os
import re
import sys

SITE = "https://ezz-library.pages.dev"
NEEDLES = [
    ("CSP", '<meta http-equiv="Content-Security-Policy"'),
    ("preload", 'rel="preload" href="/fonts/'),
    ("a11y.js", 'a11y.js'),
]


def main(root="."):
    fails = []
    pages = sorted(glob.glob(os.path.join(root, "edu", "subjects", "*.html")))
    for p in pages:
        s = io.open(p, encoding="utf-8").read()
        rel = os.path.relpath(p, root).replace(os.sep, "/")
        for name, needle in NEEDLES:
            if needle not in s:
                fails.append("%s: ناقص %s" % (rel, name))
        m = re.search(r'<link rel="canonical" href="([^"]+)"', s)
        want = SITE + "/" + rel[:-len(".html")]
        if not m:
            fails.append("%s: ناقص canonical" % rel)
        elif m.group(1).rstrip("/") != want:
            fails.append("%s: canonical %s بدل %s" % (rel, m.group(1), want))
        if 'id="main"' not in s:
            fails.append("%s: ناقص main#main" % rel)
    for f in fails[:15]:
        print("  ✗", f)
    print("edu subjects: %d صفحة · %s" % (len(pages), "OK" if not fails else "%d مشكلة" % len(fails)))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
