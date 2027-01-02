#!/usr/bin/env python3
"""بوابة تعرية /data/ بعد النشر — المصدر الوحيد للحقيقة هو DATA_ALLOWED في functions/_middleware.js.

لكل مسار في DATA_ALLOWED: اللايف لازم يرد ٢٠٠ بنوع محتوى صح.
ولكل ملف في CANARY_INTERNAL (ملفات شغل داخلية): اللايف لازم يرد ٤٠٤.

سبب الوجود: ١ يناير ٢٠٢٧ — /data/canonical.json رجع ٤٠٤ أسبوع كامل والفهرس المفتوح
اللي المكتبة بتوعد بيه كان مكسور، لأن مسار اتنسى في القايمة والبوابة ما كانتش بتقيس اللايف.
"""
import os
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
            return (r.status, r.headers.get("Content-Type", ""),
                    r.headers.get("Content-Length"), r.headers.get("Location") or "")
    except urllib.error.HTTPError as e:
        return (e.code, e.headers.get("Content-Type", ""),
                e.headers.get("Content-Length"), e.headers.get("Location") or "")
    except Exception as e:  # شبكة
        return 0, "error:%s" % e, None, ""


def forbidden_samples():
    """عيّنة من الملفات اللي ممنوع تظهر على اللايف: كل tools/ + data/ خارج القايمة.

    (١ يناير ٢٠٢٧) البوابة دي بقت **بعد النشر** كمان: نشر من مسار تاني (الطابور)
    رجّع الجذر كله فظهرت /tools/chain.py و/data/channels.json بـ٢٠٠. الفحص قبل
    النشر مش بيشوف ده لأنه بيحصل وقت النشر نفسه.
    """
    allow = set(allowed_paths())
    out = []
    if os.path.isdir('tools'):
        for f in sorted(os.listdir('tools')):
            if f.endswith(('.py', '.sh')):
                out.append('/tools/' + f)
    if os.path.isdir('data'):
        for f in sorted(os.listdir('data')):
            p = '/data/' + f
            if p not in allow and f.endswith(('.json', '.csv', '.jsonl')):
                out.append(p)
    # عيّنة موزّعة: أول ٦ من كل نوع
    tools = [p for p in out if p.startswith('/tools/')][:6]
    data = [p for p in out if p.startswith('/data/')][:6]
    return tools + data


def main():
    paths = allowed_paths()
    bad = []
    for p in paths:
        code, ctype, clen, loc = probe(p)
        # (٢ يناير ٢٠٢٧، main) `_redirects` بتحجب ملف بـ302 → /404.html، وده
        # **حجب صح** مش ٢٠٠. البوابة كانت بتعدّه فشل، فالنشر بيفشل بعد ما
        # الحجب بيشتغل. ٣٠٢ لمكان تاني مش حجب — لسه فشل.
        blocked = code == 302 and "/404.html" in str(loc).split("?")[0]
        ok = (code == 200 and any(t in ctype for t in OK_TYPES)) or blocked
        print("%s  %s  %s  %s%s" % ("PASS" if ok else "FAIL", code,
              ctype.split(";")[0] or "-", p, "  (محجوب→404)" if blocked else ""))
        if not ok:
            bad.append("%s -> %s %s" % (p, code, ctype))
    for p in forbidden_samples():
        code, ctype, _, _ = probe(p)
        ok = code in (403, 404)
        print("%s  %s  (ممنوع يظهر)  %s" % ("PASS" if ok else "FAIL", code, p))
        if not ok:
            bad.append("مكشوف %s -> %s" % (p, code))
    for p in CANARY_INTERNAL:
        code, ctype, _, _ = probe(p)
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
