#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة تغطية التوكنز: أي var(--x) مستخدم وغير معرّف = تقرير (و--gate يوقف).

السبب (٢ يناير ٢٠٢٧): ١٥٨٣ صفحة بتحمّل brand3.css بدون tokens.css، فأي var()
جديد هناك بيطلع غير معرّف ويغيّر اللون بصمت.

    python3 tools/check_token_coverage.py            # تقرير
    python3 tools/check_token_coverage.py --gate     # exit 1 لو فيه var غير معرّف
"""
import pathlib
import re
import sys

DEF = re.compile(r"(--[\w-]+)\s*:")
USE = re.compile(r"var\(\s*(--[\w-]+)")
SKIP_DIRS = {"vendor", "node_modules", ".git", "tools"}
# متغيرات بتتحط من JS وقت التشغيل (el.style.setProperty) — مش عيب توكنز.
JS_SET = {"--ezzbot-x", "--ezzbot-y", "--pwa-h", "--ezzbot-h"}


def main(argv):
    gate = "--gate" in argv
    root = pathlib.Path(".")
    css = [p for p in root.rglob("*.css") if not any(x in SKIP_DIRS for x in p.parts)]
    defined = set()
    for p in css:
        defined.update(DEF.findall(p.read_text(encoding="utf-8", errors="ignore")))
    missing = {}
    for p in css:
        txt = re.sub(r"/\*.*?\*/", "", p.read_text(encoding="utf-8", errors="ignore"), flags=re.S)
        for m in USE.finditer(txt):
            if m.group(1) not in defined and m.group(1) not in JS_SET:
                missing.setdefault(str(p), set()).add(m.group(1))
    if not missing:
        print("OK: كل var() في %d ملف CSS معرّف (%d متغير)" % (len(css), len(defined)))
        return 0
    total = sum(len(v) for v in missing.values())
    print("تقرير: %d متغير مستخدم وغير معرّف في %d ملف (معرّف: %d)" % (total, len(missing), len(defined)))
    for f, names in list(missing.items())[:12]:
        print("  %-40s %s" % (f, ', '.join(sorted(names)[:6])))
    if gate:
        print("✗ البوابة مفعّلة: عرّف المتغيرات دي قبل الدمج")
        return 1
    print("(تقرير فقط — شغّل --gate عشان توقف)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
