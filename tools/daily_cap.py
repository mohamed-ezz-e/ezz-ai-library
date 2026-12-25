#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""سقف الإضافة اليومي ومراجعة المشرف — الفحص اللي بيفرض دور 00.

  python3 tools/daily_cap.py .            # فحص: يفشل لو تعدّينا السقف أو فيه سجل جديد بلا مراجع
  python3 tools/daily_cap.py . --report   # تقرير بلا فشل
  python3 tools/daily_cap.py . --backfill # يختم السجلات القديمة (قبل النهاردة) بـ reviewed_by=legacy-batch
  python3 tools/daily_cap.py --selftest

قاعدتان:
  1. السقف اليومي 25 سجلًا (DAILY_CAP). التجميع أخطر من النقص.
  2. كل سجل أُضيف من CUTOFF لازم يكون فيه reviewed_by (اسم المراجع) — إثبات إن حد بصّ عليه قبل النشر.
     القيمة الحرة مسموحة، لكن ممنوع تكون فاضية.
"""
import datetime
import json
import os
import sys

CUTOFF = "2026-12-25"
DAILY_CAP = int(os.environ.get("DAILY_CAP", "25"))


def today_cairo():
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=2))).date().isoformat()


def scan(canon, today=None):
    today = today or today_cairo()
    added_today = []
    unreviewed = []
    for e in canon.get("entries", []):
        rec = e.get("views", {}).get("catalog")
        if not rec:
            continue
        added = (rec.get("added") or "")[:10]
        if added == today:
            added_today.append((e.get("eid"), rec.get("name") or rec.get("en")))
        if added and added >= CUTOFF and not (rec.get("reviewed_by") or "").strip():
            unreviewed.append((e.get("eid"), rec.get("name") or rec.get("en")))
    return added_today, unreviewed, today


def main(root, argv):
    if "--selftest" in argv:
        return selftest()
    path = os.path.join(root, "data/canonical.json")
    canon = json.load(open(path, encoding="utf-8"))
    if "--backfill" in argv:
        n = 0
        for e in canon.get("entries", []):
            rec = e.get("views", {}).get("catalog")
            if not rec:
                continue
            added = (rec.get("added") or "")[:10]
            if added and added < today_cairo() and not (rec.get("reviewed_by") or "").strip():
                rec["reviewed_by"] = "legacy-batch"
                n += 1
        json.dump(canon, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("اتختم %d سجلًا قديمًا بـ legacy-batch (سجلات النهاردة ما اتلمستش)" % n)
    added_today, unreviewed, today = scan(canon)
    print("تاريخ الفحص: %s · السقف: %d" % (today, DAILY_CAP))
    print("مضاف النهاردة: %d" % len(added_today))
    print("سجلات جديدة بلا مراجع: %d" % len(unreviewed))
    for eid, name in unreviewed[:10]:
        print("  ✗", eid, name)
    over = len(added_today) > DAILY_CAP
    if over:
        print("::error::تعدّينا السقف اليومي (%d > %d)" % (len(added_today), DAILY_CAP))
    if unreviewed:
        print("::error::%d سجلًا جديدًا بلا reviewed_by" % len(unreviewed))
    if (over or unreviewed) and "--report" not in argv:
        return 1
    return 0


def selftest():
    canon = {"entries": [
        {"eid": "A-1", "views": {"catalog": {"added": "2026-12-25", "reviewed_by": "main", "name": "ok"}}},
        {"eid": "A-2", "views": {"catalog": {"added": "2026-12-25", "name": "بلا مراجع"}}},
        {"eid": "A-3", "views": {"catalog": {"added": "2026-12-20", "name": "قديم"}}},
        {"eid": "A-4", "views": {"catalog": {"added": "2026-12-24", "name": "أمس"}}},
    ]}
    added_today, unreviewed, today = scan(canon, today="2026-12-25")
    assert len(added_today) == 2, added_today
    assert [x[0] for x in unreviewed] == ["A-2"], unreviewed
    # القديم قبل القطع مش بيتحاسب
    canon2 = {"entries": [{"eid": "B-1", "views": {"catalog": {"added": "2026-12-01"}}}]}
    _, un2, _ = scan(canon2, today="2026-12-25")
    assert un2 == [], un2
    # السقف
    many = {"entries": [{"eid": "C-%d" % i, "views": {"catalog": {"added": "2026-12-25", "reviewed_by": "x"}}}
                        for i in range(DAILY_CAP + 1)]}
    added, _, _ = scan(many, today="2026-12-25")
    assert len(added) == DAILY_CAP + 1
    assert len(added) > DAILY_CAP
    print("selftest OK — السقف %d والمراجعة مطبقة على الجديد بس" % DAILY_CAP)
    return 0


if __name__ == "__main__":
    sys.exit(main(".", sys.argv[1:]))
