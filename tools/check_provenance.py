#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""فحص المصدر والترخيص — يمنع أي إضافة بلا مصدر موثّق.

  python3 tools/check_provenance.py .             # فحص: يفشل لو فيه سجل جديد بلا مصدر/ترخيص
  python3 tools/check_provenance.py . --report    # تقرير كامل بلا فشل
  python3 tools/check_provenance.py . --backfill  # يعلّم السجلات القديمة كـlegacy
  python3 tools/check_provenance.py --selftest

القواعد:
  * source_url إلزامي مطلقًا لكل سجل أُضيف من CUTOFF (2026-12-25) وطالع. ممنوع يكون فاضي.
  * license من القائمة المغلقة. `unrecorded` مسموح — لكنه بيظهر وسم على البطاقة.
  * السجلات القديمة (قبل CUTOFF) بتاخد license="legacy" وsource_url=رابطها، مرة واحدة، بـ--backfill،
    عشان النشر مايتوقفش. الحالة صريحة ومعلومة، مش مخفية.
"""
import json
import sys

CUTOFF = "2026-12-25"
# قائمة المفردات الواحدة — مصدرها data/licenses.json عشان الفهرس ومكتبة الأدب
# مايبقوش بمفردتين مختلفتين لحق واحد.
LICENSE_FILE = "data/licenses.json"
_FALLBACK = {
    "CC0", "CC-BY", "CC-BY-SA", "CC-BY-NC", "MIT", "Apache-2.0", "GPL", "LGPL",
    "public-domain", "pd", "cc", "licensed", "read-only", "protected",
    "proprietary-free", "unrecorded", "legacy",
}


def load_licenses(root="."):
    import os
    path = os.path.join(root, LICENSE_FILE)
    if not os.path.exists(path):
        return set(_FALLBACK)
    data = json.load(open(path, encoding="utf-8"))
    return set((data.get("values") or {}).keys())


LICENSES = load_licenses()
VISIBLE_FLAG = "unrecorded"   # بيظهر وسم «الترخيص غير مسجل» على البطاقة


def validate_record(rec):
    """يرجع قائمة أخطاء (فاضية = سليم)."""
    errs = []
    added = (rec.get("added") or "")[:10]
    if not added or added < CUTOFF:
        return errs  # قديم — بيتغطى بـ--backfill
    if not (rec.get("source_url") or "").strip():
        errs.append("source_url فاضي")
    lic = (rec.get("license") or "").strip()
    if not lic:
        errs.append("license فاضي")
    elif lic not in LICENSES:
        errs.append("license غير معروف: %s" % lic)
    return errs


def validate_item(item):
    """للـadd_batch: نفس القواعد على عنصر داخل دفعة قبل ما يتكتب."""
    cat = item.get("cat") or {}
    errs = []
    if not (cat.get("source_url") or item.get("source_url") or "").strip():
        errs.append("source_url مطلوب في cat")
    lic = (cat.get("license") or item.get("license") or "").strip()
    if not lic:
        errs.append("license مطلوب في cat")
    elif lic not in LICENSES:
        errs.append("license غير معروف: %s" % lic)
    return errs


def licenses_report(root="."):
    """تقرير واحد للمفردتين: الفهرس الشامل + مكتبة الأدب."""
    import collections
    import os
    canon = json.load(open(os.path.join(root, "data/canonical.json"), encoding="utf-8"))
    cat = collections.Counter()
    lit = collections.Counter()
    for e in canon.get("entries", []):
        rec = e.get("views", {}).get("catalog") or {}
        if rec.get("license"):
            cat[rec["license"]] += 1
        if rec.get("rights_code"):
            lit[rec["rights_code"]] += 1
    unknown = [k for k in list(cat) + list(lit) if k not in LICENSES]
    print("مفردات القائمة: %d · مصدرها %s" % (len(LICENSES), LICENSE_FILE))
    print("الفهرس: " + " · ".join("%s=%d" % kv for kv in cat.most_common()))
    print("مكتبة الأدب: " + (" · ".join("%s=%d" % kv for kv in lit.most_common()) or "—"))
    if unknown:
        print("::error::مفردات خارج القائمة: %s" % ", ".join(sorted(set(unknown))))
        return 1
    print("كل المفردات المستخدمة موجودة في القائمة الواحدة.")
    return 0


def scan(canon):
    bad, unrecorded, legacy = [], [], 0
    for e in canon.get("entries", []):
        rec = e.get("views", {}).get("catalog")
        if not rec:
            continue
        errs = validate_record(rec)
        if errs:
            bad.append((e.get("eid"), rec.get("name") or rec.get("en"), errs))
        if (rec.get("license") or "") == VISIBLE_FLAG:
            unrecorded.append((e.get("eid"), rec.get("name") or rec.get("en")))
        if (rec.get("license") or "") == "legacy":
            legacy += 1
    return bad, unrecorded, legacy


def backfill(canon):
    n = 0
    for e in canon.get("entries", []):
        rec = e.get("views", {}).get("catalog")
        if not rec:
            continue
        added = (rec.get("added") or "")[:10]
        if added and added >= CUTOFF:
            continue
        changed = False
        if not rec.get("source_url"):
            rec["source_url"] = rec.get("url") or ""
            changed = True
        if not rec.get("license"):
            rec["license"] = "legacy"
            changed = True
        if changed:
            n += 1
    return n


def main(root, argv):
    if "--selftest" in argv:
        return selftest()
    if "--licenses-report" in argv:
        return licenses_report(root)
    import os
    canon = json.load(open(os.path.join(root, "data/canonical.json"), encoding="utf-8"))
    if "--backfill" in argv:
        n = backfill(canon)
        with open(os.path.join(root, "data/canonical.json"), "w", encoding="utf-8") as f:
            json.dump(canon, f, ensure_ascii=False, indent=1)
        print("اتعلم %d سجلًا قديمًا كـlegacy" % n)
        return 0
    bad, unrecorded, legacy = scan(canon)
    print("سجلات قديمة legacy: %d · ترخيصها unrecorded: %d · مخالفة: %d"
          % (legacy, len(unrecorded), len(bad)))
    for eid, name, errs in bad[:10]:
        print("  ✗", eid, name, "—", "; ".join(errs))
    if bad and "--report" not in argv:
        return 1
    return 0


def selftest():
    ok_new = {"added": CUTOFF, "source_url": "https://a.test/x", "license": "CC-BY"}
    assert validate_record(ok_new) == []
    miss_src = {"added": "2026-12-30", "license": "MIT"}
    assert validate_record(miss_src) == ["source_url فاضي"]
    miss_lic = {"added": "2026-12-30", "source_url": "https://a.test"}
    assert validate_record(miss_lic) == ["license فاضي"]
    bad_lic = {"added": "2026-12-30", "source_url": "x", "license": "weird"}
    assert "license غير معروف: weird" in validate_record(bad_lic)
    old = {"added": "2026-12-01"}
    assert validate_record(old) == []          # قديم — مش بيوقف
    assert validate_item({"cat": {"source_url": "x", "license": "MIT"}}) == []
    assert validate_item({"cat": {"license": "MIT"}}) == ["source_url مطلوب في cat"]

    canon = {"entries": [
        {"eid": "A-1", "views": {"catalog": {"added": "2026-12-20", "url": "https://old.test/", "name": "قديم"}}},
        {"eid": "A-2", "views": {"catalog": {"added": CUTOFF, "name": "ناقص"}}},
    ]}
    bad, unrecorded, legacy = scan(canon)
    assert len(bad) == 1 and bad[0][0] == "A-2", bad
    n = backfill(canon)
    assert n == 1, n
    rec = canon["entries"][0]["views"]["catalog"]
    assert rec["license"] == "legacy" and rec["source_url"] == "https://old.test/", rec
    bad2, _, legacy2 = scan(canon)
    assert len(bad2) == 1 and legacy2 == 1, (bad2, legacy2)
    print("selftest OK — القواعد مطبقة، والـbackfill مابيمسّش الجديد")
    return 0


if __name__ == "__main__":
    sys.exit(main(".", sys.argv[1:]))
