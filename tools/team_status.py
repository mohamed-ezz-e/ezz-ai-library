#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""حالة الأدوار الـ26 — محسوبة من الدليل على أرض المستودع، مش مكتوبة بإيد.

  python3 tools/team_status.py .          # يفحص ويكتب data/team_status.json ويطبع جدول
  python3 tools/team_status.py . --check  # نفس الفحص بكود خروج 1 لو فيه دور ادّعى دليلًا مش موجود
  python3 tools/team_status.py --selftest

قاعدة الحساب لكل دور:
  working  = فيه دليل واحد على الأقل بيقول proves=working وموجود فعلًا
  partial  = فيه دليل موجود بس مفيش دليل proves=working
  missing  = مفيش أي دليل موجود
مفيش حالة بتتكتب في السجل؛ السجل فيه الأدلة بس، والأداة بتحسب.
"""
import datetime
import json
import os
import sys

ENGINES = ["الاكتشاف", "التحقق", "الكتالوج", "النشر", "الواجهة", "التواصل", "التنسيق"]
STATUS_AR = {"working": "شغال", "partial": "جزئي", "missing": "غير موجود"}


def resolve(root, path):
    return os.path.exists(os.path.join(root, path))


def evaluate(roles, root):
    out = []
    for r in roles:
        found, missing = [], []
        working_hit = False
        for ev in r.get("evidence", []):
            p = ev.get("path", "")
            ok = resolve(root, p)
            (found if ok else missing).append(p)
            if ok and ev.get("proves") == "working":
                working_hit = True
        if working_hit:
            status = "working"
        elif found:
            status = "partial"
        else:
            status = "missing"
        out.append({
            "code": r["code"], "name": r["name"], "engine": r["engine"],
            "risk": int(r.get("risk", 1)), "status": status,
            "evidence_found": found, "evidence_missing": missing,
        })
    return out


def summarize(rows):
    counts = {"working": 0, "partial": 0, "missing": 0}
    for x in rows:
        counts[x["status"]] += 1
    return counts


def table(rows):
    lines = ["%-4s %-28s %-12s %-6s %-10s %s" % ("#", "الدور", "المحرك", "خطورة", "الحالة", "الدليل")]
    for x in rows:
        ev = ", ".join(x["evidence_found"]) if x["evidence_found"] else "—"
        lines.append("%-4s %-28s %-12s %-6d %-10s %s"
                     % (x["code"], x["name"], x["engine"], x["risk"], STATUS_AR[x["status"]], ev))
    return "\n".join(lines)


def main(root, argv):
    if "--selftest" in argv:
        return selftest()
    roles_path = os.path.join(root, "data/team_roles.json")
    roles = json.load(open(roles_path, encoding="utf-8"))["roles"]
    rows = evaluate(roles, root)
    counts = summarize(rows)
    doc = {
        "generated_by": "tools/team_status.py",
        "note": "حالة محسوبة من وجود الأدلة في المستودع. ممنوع تعديلها باليد.",
        "verified_at": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=2))).strftime("%Y-%m-%d"),
        "counts": counts,
        "roles": rows,
    }
    # _note في team_roles.json بيذكر العدد: نكتبه محسوبًا مش محفورًا
    roles_doc = json.load(open(roles_path, encoding="utf-8"))
    note = ("سجل الأدوار الـ%d. الحالة مش مكتوبة هنا: tools/team_status.py "
            "بيحسبها من وجود المسار في evidence ويكتبها في data/team_status.json." % len(roles))
    if roles_doc.get("_note") != note:
        roles_doc["_note"] = note
        with open(roles_path, "w", encoding="utf-8") as f:
            json.dump(roles_doc, f, ensure_ascii=False, indent=4)
            f.write("\n")

    out = os.path.join(root, "data/team_status.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
    print(table(rows))
    print("\nشغال: %d · جزئي: %d · غير موجود: %d" % (counts["working"], counts["partial"], counts["missing"]))
    if "--check" in argv:
        lying = [x for x in rows if x["evidence_missing"] and x["status"] == "working"]
        if lying:
            print("\n::error::أدوار ادّعت دليلًا غير موجود: %s" % ", ".join(x["code"] for x in lying))
            return 1
    return 0


def selftest():
    import tempfile
    root = tempfile.mkdtemp()
    os.makedirs(os.path.join(root, "tools"))
    open(os.path.join(root, "tools/exists.py"), "w").write("x")
    roles = [
        {"code": "01", "name": "أ", "engine": "الاكتشاف", "risk": 1,
         "evidence": [{"path": "tools/exists.py", "proves": "working"}]},
        {"code": "02", "name": "ب", "engine": "التحقق", "risk": 2,
         "evidence": [{"path": "tools/exists.py", "proves": "partial"},
                      {"path": "tools/nope.py", "proves": "working"}]},
        {"code": "03", "name": "ج", "engine": "الكتالوج", "risk": 3, "evidence": []},
        {"code": "04", "name": "د", "engine": "النشر", "risk": 1,
         "evidence": [{"path": "tools/nope.py", "proves": "working"}]},
    ]
    rows = evaluate(roles, root)
    st = {x["code"]: x["status"] for x in rows}
    assert st["01"] == "working", st
    assert st["02"] == "partial", st
    assert st["03"] == "missing", st
    assert st["04"] == "missing", st
    assert summarize(rows) == {"working": 1, "partial": 1, "missing": 2}
    print("selftest OK — working/partial/missing اتحسبوا صح من الأدلة")
    return 0


if __name__ == "__main__":
    sys.exit(main(".", sys.argv[1:]))
