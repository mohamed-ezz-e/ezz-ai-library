#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة «صفر لون خام خارج tokens.css» (دفعة أ١ — ٢ يناير ٢٠٢٧).

القاعدة: tokens.css هو المكان الوحيد اللي فيه لون (#… · rgb() · hsl()).
أي ملف CSS تاني بيستخدم var(--…) بس. التعليقات مستثناة.

الافتراضي **تقرير بس** (exit 0) عشان يتركب في السلسلة من غير ما يوقف نشر.
    python3 tools/check_ds_hex.py            # تقرير
    python3 tools/check_ds_hex.py --gate     # يخرج 1 لو فيه لون برّه tokens.css
    python3 tools/check_ds_hex.py --file x.css
"""
import pathlib
import re
import sys

ALLOW = {"tokens.css"}
SKIP_DIRS = {"vendor", "node_modules", ".git", "tools"}
PAT = re.compile(r"#[0-9a-fA-F]{3,8}\b|rgba?\([^)]*\)|hsla?\([^)]*\)")


def strip_comments(css):
    return re.sub(r"/\*.*?\*/", "", css, flags=re.S)


def colors_in(path):
    css = strip_comments(pathlib.Path(path).read_text(encoding="utf-8", errors="ignore"))
    out = []
    for i, line in enumerate(css.splitlines(), 1):
        for m in PAT.finditer(line):
            out.append((i, m.group(0)))
    return out


def main(argv):
    gate = "--gate" in argv
    root = pathlib.Path(".")
    files = []
    if "--file" in argv:
        files = [pathlib.Path(argv[argv.index("--file") + 1])]
    else:
        files = [p for p in root.rglob("*.css")
                 if p.name not in ALLOW and not any(part in SKIP_DIRS for part in p.parts)]
    report = []
    for p in files:
        hits = colors_in(p)
        if hits:
            report.append((str(p), len(hits), hits[:3]))
    report.sort(key=lambda r: -r[1])
    if not report:
        print("OK: صفر لون خام برّه tokens.css (%d ملف CSS)" % len(files))
        return 0
    total = sum(r[1] for r in report)
    print("تقرير ألوان خام برّه tokens.css: %d لون في %d ملف (فُحص %d ملف)" % (total, len(report), len(files)))
    for name, n, sample in report[:15]:
        print("  %-40s %5d   مثال: سطر %d · %s" % (name, n, sample[0][0], sample[0][1]))
    if gate:
        print("✗ البوابة مفعّلة: أضف اللون كمتغير في tokens.css أولًا")
        return 1
    print("(تقرير فقط — البوابة مش مفعّلة. شغّل --gate عشان توقف النشر)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
