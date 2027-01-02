#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""فحص وسم preload الخط في كل صفحة منشورة.

  python3 tools/check_fonts.py .

بيفشل لو:
  * صفحة فيها أكتر من وسم preload واحد لخط (وسم مكرر أو وسم قديم لسه موجود).
  * وسم preload بيشاور على ملف مش موجود في fonts/.

السبب: الاسم كان مكتوب بالإيد في مكانين، وواحد منهم كان ناقص حرف، فـ٤٦٥ صفحة
كانت بتعمل preload لملف 404 من غير ما حد ياخد باله. الفحص ده بيمنع تكرارها.
"""
import glob
import io
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from font_preload import font_file  # noqa: E402

PRELOAD_RE = re.compile(r'<link rel="preload"[^>]*?href="([^"]*\.woff2)"[^>]*>')
SKIP = ('.git/', 'tools/', 'opps/tools/')


def main(root="."):
    want = font_file(root)
    fails = []
    pages = 0
    for path in sorted(glob.glob(os.path.join(root, "**", "*.html"), recursive=True)):
        rel = os.path.relpath(path, root).replace(os.sep, '/')
        if any(rel.startswith(s) or ('/' + s) in ('/' + rel) for s in SKIP):
            continue
        s = io.open(path, encoding="utf-8").read()
        if "fonts.css" not in s:
            continue
        pages += 1
        tags = PRELOAD_RE.findall(s)
        if len(tags) > 1:
            fails.append("%s: %d وسوم preload لخط" % (rel, len(tags)))
            continue
        for href in tags:
            local = href.lstrip('/')
            if not local.startswith('fonts/'):
                fails.append("%s: preload لملف مش في fonts/ (%s)" % (rel, href))
            elif not os.path.exists(os.path.join(root, local)):
                fails.append("%s: preload بيشاور على ملف مش موجود (%s)" % (rel, href))
            elif href != want.lstrip('/') and ('/' + local) != want:
                fails.append("%s: preload بيشاور على %s بدل %s" % (rel, href, want))

    if fails:
        print("FAIL وسوم الخط: %d مشكلة" % len(fails))
        for f in fails[:20]:
            print("  -", f)
        return 1
    print("OK وسوم الخط: %d صفحة · وسم واحد صح في كل صفحة (%s)" % (pages, want))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
