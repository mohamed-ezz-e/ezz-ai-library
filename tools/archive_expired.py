#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""أرشفة الفرص المنتهية — دور 07.

  python3 tools/archive_expired.py .            # تقرير فقط (آمن)
  python3 tools/archive_expired.py . --apply    # يعلّم المنتهي status=archived
  python3 tools/archive_expired.py --selftest

بيقرأ opps/assets/data/opps-*.json، ويقارن dates.deadline بتاريخ النهاردة (القاهرة).
المنتهي بيتعلّم archived مع archived_at — مايتحذفش، عشان الرابط والتاريخ يفضلوا للمراجعة.
"""
import datetime
import glob
import json
import os
import sys


def today_cairo():
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=2))).date()


def parse_deadline(s):
    if not s:
        return None
    try:
        return datetime.datetime.fromisoformat(s.replace("Z", "+00:00")).date()
    except ValueError:
        try:
            return datetime.date.fromisoformat(s[:10])
        except ValueError:
            return None


def scan_file(path, today):
    d = json.load(open(path, encoding="utf-8"))
    out = []
    for o in d.get("opportunities", []):
        dl = parse_deadline((o.get("dates") or {}).get("deadline"))
        if dl is None:
            continue
        if dl < today and o.get("status") != "archived":
            out.append((path, o.get("id"), dl.isoformat()))
    return d, out


def main(root, argv):
    if "--selftest" in argv:
        return selftest()
    today = today_cairo()
    files = sorted(glob.glob(os.path.join(root, "opps/assets/data/opps-*.json")))
    total, expired, applied = 0, [], 0
    for f in files:
        d, ex = scan_file(f, today)
        total += len(d.get("opportunities", []))
        expired.extend(ex)
        if ex and "--apply" in argv:
            for o in d["opportunities"]:
                dl = parse_deadline((o.get("dates") or {}).get("deadline"))
                if dl and dl < today and o.get("status") != "archived":
                    o["status"] = "archived"
                    o["archived_at"] = today.isoformat()
                    applied += 1
            with open(f, "w", encoding="utf-8") as fh:
                json.dump(d, fh, ensure_ascii=False, indent=1)
    print("ملفات الفرص: %d · فرص: %d · منتهية غير مؤرشفة: %d" % (len(files), total, len(expired)))
    for f, oid, dl in expired[:10]:
        print("  -", oid, "انتهت", dl)
    if "--apply" in argv:
        print("اتأرشف: %d" % applied)
    return 0


def selftest():
    import tempfile
    root = tempfile.mkdtemp()
    os.makedirs(os.path.join(root, "opps/assets/data"))
    data = {"opportunities": [
        {"id": "past", "status": "open", "dates": {"deadline": "2026-12-01T23:55:00+02:00"}},
        {"id": "future", "status": "open", "dates": {"deadline": "2027-06-01T23:55:00+02:00"}},
        {"id": "nodate", "status": "open", "dates": {}},
        {"id": "already", "status": "archived", "dates": {"deadline": "2026-01-01"}},
    ]}
    p = os.path.join(root, "opps/assets/data/opps-x.json")
    json.dump(data, open(p, "w", encoding="utf-8"), ensure_ascii=False)
    today = datetime.date(2026, 12, 25)
    d, ex = scan_file(p, today)
    assert [x[1] for x in ex] == ["past"], ex
    sys.argv = ["x"]
    main(root, ["--apply"])
    d2 = json.load(open(p, encoding="utf-8"))
    by = {o["id"]: o for o in d2["opportunities"]}
    assert by["past"]["status"] == "archived" and by["past"]["archived_at"]
    assert by["future"]["status"] == "open"
    assert by["already"]["status"] == "archived"
    assert "archived_at" not in by["already"], "اتعدل سجل مؤرشف قبل كده"
    print("selftest OK — المنتهي بس بيتأرشف، والمؤرشف مايتلمسش")
    return 0


if __name__ == "__main__":
    sys.exit(main(".", sys.argv[1:]))
