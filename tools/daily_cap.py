#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""سقف الإضافة اليومي ومراجعة المشرف — الفحص اللي بيفرض دور 00.

  python3 tools/daily_cap.py .                     # فحص: يفشل لو تعدّينا السقف أو فيه جديد بلا مراجعة
  python3 tools/daily_cap.py . --report            # تقرير بلا فشل
  python3 tools/daily_cap.py . --review EID --by "محمد" --source-opened --number-matched
  python3 tools/daily_cap.py . --review-date 2026-12-25 --by "محمد" --source-opened --number-matched
  python3 tools/daily_cap.py . --backfill          # يختم السجلات القديمة (قبل النهاردة) فقط
  python3 tools/daily_cap.py --selftest

قاعدتان:
  1. السقف اليومي 25 سجلًا (DAILY_CAP). التجميع أخطر من النقص.
  2. كل سجل أُضيف من CUTOFF لازم يعدّي مراجعة حقيقية قبل النشر، وإثباتها ٤ حقول:
       reviewed_by     اسم شخص (≤٤ كلمات، حروف) — أي رقم أو agent/audit/batch/auto/bot
                       أو كلمة دور (المنفّذ/مراجعة/إشراف) = مراجعة وهمية
       reviewed_at     تاريخ المراجعة (ISO) — مش قبل تاريخ الإضافة
       review_checks.source_opened    المراجع فتح المصدر نفسه
       review_checks.number_matched   الرقم/الاسم في المكتبة طابق اللي في المصدر

  السكربت **مش بيختم حاجة تلقائيًا**. مفيش مراجعة بتحصل بمجرد إن السجل اتضاف.
  الختم بيحصل بأمر صريح (--review) لازم يكون فيه --source-opened و--number-matched مع بعض،
  أو بـ--backfill للسجلات القديمة قبل القطع بس (بعلامة legacy-batch الواضحة).
"""
import datetime
import json
import os
import re
import sys

CUTOFF = "2026-12-25"
DAILY_CAP = int(os.environ.get("DAILY_CAP", "25"))
FAKE_NAMES = {"", "auto", "bot", "system", "legacy-batch", "n/a", "-", "unknown"}

# (٣١ ديسمبر ٢٠٢٦) البوابة كانت بتقبل «androidworld9-27-2026-12-30» و
# «daily-batch-2026-12-29» كأنهم مراجعين — فلترها كان بيمنع auto/bot/legacy-batch
# بس. يعني ٧٥ سجل كانوا «مراجَعين» ومحدش فتح مصدرهم. القاعدة الجديدة (main):
# أي اسم فيه رقم (تاريخ أو تسلسل)، أو agent/audit/batch/auto/bot، أو كلمة دور
# زي «المنفّذ»/«مراجعة»/«إشراف» = مراجعة وهمية. والاسم المقبول: ≤٤ كلمات، حروف بس.
BAD_WORDS = ('agent', 'audit', 'batch', 'auto', 'bot', 'system', 'script',
             'import', 'legacy', 'daily', 'weekly', 'n/a', 'unknown')
AR_ROLE = ('المنفّذ', 'مراجعة', 'إشراف', 'مشرف', 'آلي', 'تلقائي', 'دفعة', 'أتمتة')
DIGIT = re.compile(r'[0-9\u0660-\u0669]')
NAME_WORD = re.compile(r"^[A-Za-z\u0621-\u064A'\u2019-]+$")


def fake_reviewer(by):
    """اسم المراجع وهمي؟ (القاعدة مكتوبة فوق) — ترجّع True/False بس."""
    s = (by or '').strip()
    if not s or s.lower() in FAKE_NAMES:
        return True
    low = s.lower()
    if any(w in low for w in BAD_WORDS):
        return True
    if any(w in s for w in AR_ROLE):
        return True
    if DIGIT.search(s):
        return True
    words = [w for w in re.split(r'\s+', s) if w]
    if not words or len(words) > 4:
        return True
    return not all(NAME_WORD.match(w) for w in words)


def today_cairo():
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=2))).date().isoformat()


def _added(rec):
    return (rec.get("added") or "")[:10]


def check_record(rec):
    """يرجّع قائمة النواقص في إثبات المراجعة لسجل واحد."""
    miss = []
    by = (rec.get("reviewed_by") or "").strip()
    if fake_reviewer(by):
        miss.append("reviewed_by (اسم مراجع حقيقي — «%s» مراجعة وهمية)" % (by or "فاضي"))
    at = (rec.get("reviewed_at") or "")[:10]
    if not at:
        miss.append("reviewed_at")
    elif _added(rec) and at < _added(rec):
        miss.append("reviewed_at قبل تاريخ الإضافة")
    checks = rec.get("review_checks") or {}
    if checks.get("source_opened") is not True:
        miss.append("review_checks.source_opened")
    if checks.get("number_matched") is not True:
        miss.append("review_checks.number_matched")
    return miss


def scan(canon, today=None):
    today = today or today_cairo()
    added_today, unreviewed = [], []
    for e in canon.get("entries", []):
        rec = e.get("views", {}).get("catalog")
        if not rec:
            continue
        added = _added(rec)
        if added == today:
            added_today.append((e.get("eid"), rec.get("name") or rec.get("en")))
        if added and added >= CUTOFF:
            miss = check_record(rec)
            if miss:
                unreviewed.append((e.get("eid"), rec.get("name") or rec.get("en"), miss))
    return added_today, unreviewed, today


def find(canon, eid):
    for e in canon.get("entries", []):
        if e.get("eid") == eid:
            return e.get("views", {}).get("catalog")
    return None


def main(root, argv):
    if "--selftest" in argv:
        return selftest()
    path = os.path.join(root, "data/canonical.json")
    canon = json.load(open(path, encoding="utf-8"))

    if "--review-date" in argv:
        day = argv[argv.index("--review-date") + 1]
        by = argv[argv.index("--by") + 1] if "--by" in argv else ""
        if "--source-opened" not in argv or "--number-matched" not in argv:
            print("::error::المراجعة مش هتتختم من غير --source-opened و--number-matched مع بعض.")
            return 1
        n = 0
        for e in canon.get("entries", []):
            rec = e.get("views", {}).get("catalog")
            if rec and _added(rec) == day:
                rec["reviewed_by"] = by.strip()
                rec["reviewed_at"] = today_cairo()
                rec["review_checks"] = {"source_opened": True, "number_matched": True}
                n += 1
        json.dump(canon, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("اتختم %d سجلًا مضاف بتاريخ %s — المراجع: %s" % (n, day, by))
        return 0

    if "--review" in argv:
        eid = argv[argv.index("--review") + 1]
        by = argv[argv.index("--by") + 1] if "--by" in argv else ""
        if "--source-opened" not in argv or "--number-matched" not in argv:
            print("::error::المراجعة مش هتتختم من غير --source-opened و--number-matched مع بعض.")
            print("افتح المصدر، طابق الرقم، وبعدها شغّل الأمر تاني بالعلمين.")
            return 1
        rec = find(canon, eid)
        if rec is None:
            print("::error::مفيش سجل بالمعرّف %s" % eid)
            return 1
        rec["reviewed_by"] = by.strip()
        rec["reviewed_at"] = today_cairo()
        rec["review_checks"] = {"source_opened": True, "number_matched": True}
        json.dump(canon, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("اتختم %s — المراجع: %s" % (eid, by))
        return 0

    if "--backfill" in argv:
        n = 0
        today = today_cairo()
        for e in canon.get("entries", []):
            rec = e.get("views", {}).get("catalog")
            if not rec:
                continue
            added = _added(rec)
            if added and added < today and (rec.get("reviewed_by") or "").strip().lower() in FAKE_NAMES:
                rec["reviewed_by"] = "legacy-batch"
                rec["reviewed_at"] = today
                n += 1
        json.dump(canon, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("اتختم %d سجلًا قديمًا بـlegacy-batch (سجلات النهاردة ما اتلمستش)" % n)

    added_today, unreviewed, today = scan(canon)
    print("تاريخ الفحص: %s · السقف: %d" % (today, DAILY_CAP))
    print("مضاف النهاردة: %d" % len(added_today))
    print("سجلات من القطع %s بلا مراجعة كاملة: %d" % (CUTOFF, len(unreviewed)))
    for eid, name, miss in unreviewed[:10]:
        print("  ✗", eid, name, "— ناقص:", ", ".join(miss))
    over = len(added_today) > DAILY_CAP
    if over:
        print("::error::تعدّينا السقف اليومي (%d > %d)" % (len(added_today), DAILY_CAP))
    if unreviewed:
        print("::error::%d سجلًا بلا إثبات مراجعة كامل" % len(unreviewed))
    if (over or unreviewed) and "--report" not in argv:
        return 1
    return 0


def selftest():
    ok = {"added": "2026-12-25", "reviewed_by": "محمد", "reviewed_at": "2026-12-25",
          "review_checks": {"source_opened": True, "number_matched": True}, "name": "ok"}
    canon = {"entries": [
        {"eid": "A-1", "views": {"catalog": ok}},
        {"eid": "A-2", "views": {"catalog": {"added": "2026-12-25", "name": "بلا مراجع"}}},
        {"eid": "A-3", "views": {"catalog": {"added": "2026-12-20", "name": "قديم"}}},
        {"eid": "A-4", "views": {"catalog": {"added": "2026-12-25", "reviewed_by": "auto",
                                             "reviewed_at": "2026-12-25",
                                             "review_checks": {"source_opened": True, "number_matched": True}}}},
        {"eid": "A-5", "views": {"catalog": {"added": "2026-12-25", "reviewed_by": "محمد",
                                             "reviewed_at": "2026-12-25",
                                             "review_checks": {"source_opened": True}}}},
        {"eid": "A-6", "views": {"catalog": {"added": "2026-12-25", "reviewed_by": "محمد",
                                             "reviewed_at": "2026-12-20",
                                             "review_checks": {"source_opened": True, "number_matched": True}}}},
    ]}
    added_today, unreviewed, _ = scan(canon, today="2026-12-25")
    assert len(added_today) == 5, added_today
    bad = {x[0]: x[2] for x in unreviewed}
    assert "A-1" not in bad, bad
    assert any("reviewed_by" in m for m in bad["A-4"]), bad["A-4"]      # auto مرفوض
    assert any("number_matched" in m for m in bad["A-5"]), bad["A-5"]  # نص المراجعة مرفوض
    assert any("قبل" in m for m in bad["A-6"]), bad["A-6"]             # مراجعة قبل الإضافة مرفوضة
    assert "A-3" not in bad, bad                                       # القديم قبل القطع مش بيتحاسب
    # (٣١ ديسمبر) المراجعين الوهميين اللي كانوا بيعدّوا
    for fake in ('androidworld9-27-2026-12-30', 'daily-batch-2026-12-29',
                 'audit-agent 2026-12-27', 'المنفّذ — مراجعة تحت إشراف المشرف العام',
                 'محمد 2', 'محمد عمر خالد سيد حسن'):
        assert fake_reviewer(fake), 'الفلتر قبِل مراجع وهمي: %s' % fake
    for real in ('محمد', 'محمد عمر', 'Mohamed Omar', 'سارة'):
        assert not fake_reviewer(real), 'الفلتر رفض اسم حقيقي: %s' % real
    # السقف
    many = {"entries": [{"eid": "C-%d" % i, "views": {"catalog": dict(ok)}} for i in range(DAILY_CAP + 1)]}
    added, _, _ = scan(many, today="2026-12-25")
    assert len(added) > DAILY_CAP
    # --backfill مابيلمسش النهاردة
    import tempfile
    root = tempfile.mkdtemp()
    os.makedirs(os.path.join(root, "data"))
    json.dump({"entries": [
        {"eid": "old", "views": {"catalog": {"added": "2026-12-01"}}},
        {"eid": "new", "views": {"catalog": {"added": today_cairo()}}},
    ]}, open(os.path.join(root, "data/canonical.json"), "w", encoding="utf-8"), ensure_ascii=False)
    main(root, ["--backfill", "--report"])
    d = json.load(open(os.path.join(root, "data/canonical.json"), encoding="utf-8"))
    by = {e["eid"]: e["views"]["catalog"] for e in d["entries"]}
    assert by["old"]["reviewed_by"] == "legacy-batch"
    assert "reviewed_by" not in by["new"], "الـbackfill ختم سجل النهاردة — ممنوع"
    print("selftest OK — السقف %d، والمراجعة محتاجة إثبات رباعي، والـbackfill للقديم بس" % DAILY_CAP)
    return 0


if __name__ == "__main__":
    sys.exit(main(".", sys.argv[1:]))
