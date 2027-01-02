#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يطبّق ملف أدلة المراجعة (evidence-patch) على data/canonical.json.

  python3 tools/apply_evidence.py data/evidence-patch.json            # يطبّق
  python3 tools/apply_evidence.py data/evidence-patch.json --check    # يفحص بس

كل عنصر في الملف: {eid, evidence_url, evidence_excerpt, evidence_title,
evidence_by, evidence_browser, evidence_checked, recheck_by}
والحقول بتتكتب على السجل (views.catalog) وعلى review_checks.evidence_url/excerpt.
idempotent: نفس الملف مرتين = نفس النتيجة.
"""
import json, os, sys


def main(argv):
    src = argv[1]
    check = "--check" in argv
    root = os.environ.get("ROOT", ".")
    canon_path = os.path.join(root, "data/canonical.json")
    rows = json.load(open(src, encoding="utf-8"))
    canon = json.load(open(canon_path, encoding="utf-8"))
    by = {e["eid"]: e for e in canon.get("entries", [])}
    applied, missing = 0, []
    for r in rows:
        e = by.get(r["eid"])
        if not e or not e.get("views", {}).get("catalog"):
            missing.append(r["eid"]); continue
        rec = e["views"]["catalog"]
        rec["evidence_url"] = r["evidence_url"]
        rec["evidence_excerpt"] = r["evidence_excerpt"]
        rec["evidence_title"] = r.get("evidence_title", "")
        rec["evidence_by"] = r.get("evidence_by", "browser-agent")
        rec["evidence_browser"] = True
        rec["evidence_checked"] = r["evidence_checked"]
        rec["recheck_by"] = r["recheck_by"]
        rc = rec.get("review_checks") or {}
        rc["evidence_url"] = r["evidence_url"]
        rc["evidence_excerpt"] = r["evidence_excerpt"]
        rec["review_checks"] = rc
        applied += 1
    print("أدلة: %d سجل · مش موجود: %d" % (applied, len(missing)))
    if missing:
        print("  مش موجود:", ", ".join(missing[:10]))
    if check:
        return 0 if not missing else 1
    json.dump(canon, open(canon_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("اتكتب في %s" % canon_path)
    return 0 if not missing else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
