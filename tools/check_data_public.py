#!/usr/bin/env python3
"""بوابة تعرية /data/ بعد النشر — المصدر الوحيد للحقيقة هو DATA_ALLOWED في functions/_middleware.js.

لكل مسار في DATA_ALLOWED: اللايف لازم يرد ٢٠٠ بنوع محتوى صح.
ولكل ملف في CANARY_INTERNAL (ملفات شغل داخلية): اللايف لازم يرد ٤٠٤.

سبب الوجود: ١ يناير ٢٠٢٧ — /data/canonical.json رجع ٤٠٤ أسبوع كامل والفهرس المفتوح
اللي المكتبة بتوعد بيه كان مكسور، لأن مسار اتنسى في القايمة والبوابة ما كانتش بتقيس اللايف.
"""
import re
import sys
import time
import urllib.request
import urllib.error

BASE = "https://ezz-library.pages.dev"
MIDDLEWARE = "functions/_middleware.js"
CANARY_INTERNAL = [
    "/data/candidates.json",
    "/data/cost_review.json",
    "/data/team-tools.json",
    "/data/approved_review_20261224-004331.json",
]
OK_TYPES = ("application/json", "text/csv", "text/plain")


def allowed_paths():
    src = open(MIDDLEWARE, encoding="utf-8").read()
    m = re.search(r"const\s+DATA_ALLOWED\s*=\s*new\s+Set\(\[(.*?)\]\)\s*;", src, re.S)
    if not m:
        sys.exit("FAIL: مش لاقي DATA_ALLOWED في " + MIDDLEWARE)
    body = re.sub(r"//[^\n]*", "", m.group(1))
    paths = re.findall(r"['\"](/data/[^'\"]+)['\"]", body)
    if not paths:
        sys.exit("FAIL: DATA_ALLOWED فاضي أو مش مقروء")
    return paths


def probe(path):
    url = "%s%s?cb=%d" % (BASE, path, int(time.time() * 1000) % 10 ** 7)
    req = urllib.request.Request(url, headers={
        "Cache-Control": "no-cache", "Pragma": "no-cache",
        "User-Agent": "ezz-deploy-gate/1",
    })
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.headers.get("Content-Type", ""), r.headers.get("Content-Length")
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("Content-Type", ""), e.headers.get("Content-Length")
    except Exception as e:  # شبكة
        return 0, "error:%s" % e, None


def main():
    paths = allowed_paths()
    bad = []
    for p in paths:
        code, ctype, clen = probe(p)
        ok = code == 200 and any(t in ctype for t in OK_TYPES)
        print("%s  %s  %s  %s" % ("PASS" if ok else "FAIL", code, ctype.split(";")[0] or "-", p))
        if not ok:
            bad.append("%s -> %s %s" % (p, code, ctype))
    for p in CANARY_INTERNAL:
        code, ctype, _ = probe(p)
        ok = code == 404
        print("%s  %s  (لازم ٤٠٤)  %s" % ("PASS" if ok else "FAIL", code, p))
        if not ok:
            bad.append("canary %s -> %s (لازم ٤٠٤)" % (p, code))
    print("\n%d مسار مسموح · %d canary · %d فشل" % (len(paths), len(CANARY_INTERNAL), len(bad)))
    if bad:
        print("FAIL: " + " | ".join(bad))
        sys.exit(1)


if __name__ == "__main__":
    main()
