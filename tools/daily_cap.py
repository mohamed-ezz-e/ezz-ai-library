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
import urllib.request
from urllib.parse import urlsplit

CUTOFF = "2026-12-25"

# (٣١ ديسمبر ٢٠٢٦) main: مفيش ختم لسجل باسم مراجع مش موجود، ومش هنخلي محمد
# يراجع ٩٥ سجل بنفسه. الحل: المراجع الآلي مقبول **بس** لو معاه دليل مراجعة
# (رابط بيرجع 200 ونطاقه نطاق المصدر نفسه). والسجلات القديمة اللي بلا إثبات
# بتتعلّم legacy — غير مراجعة، وبتفضل متعدودة. العدّاد ما بيكدبش.
LEGACY_BEFORE = "2026-12-31"
AUTO_WORDS = ('agent', 'audit', 'batch', 'auto', 'bot', 'system', 'script',
              'import', 'legacy', 'daily', 'weekly')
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



def _host(u):
    try:
        return (urlsplit((u or "").strip()).netloc or "").lower()
    except Exception:
        return ""


def _same_site(a, b):
    """نفس الموقع؟ (مقارنة آخر نطاقين: example.gov.eg == gov.eg)"""
    ha, hb = _host(a), _host(b)
    if not ha or not hb:
        return False
    if ha == hb or ha.endswith("." + hb) or hb.endswith("." + ha):
        return True
    return ".".join(ha.split(".")[-2:]) == ".".join(hb.split(".")[-2:])


BROWSER_CODES = (401, 403, 405, 429, 503)


def browser_ok(rec, url, today=None):
    """دليل مقروء بمتصفح حقيقي؟ (للمواقع اللي بترد 403/429 على الروبوت)

    مقبول بس لو: العلَم مرفوع، والرابط هو نفس evidence_url، والعنوان مكتوب،
    والتاريخ خلال ١٤ يوم. غير كده مرفوض — ده مش باب خلفي، ده توثيق قراءة حقيقية.
    """
    if rec.get("evidence_browser") is not True:
        return False
    if (rec.get("evidence_url") or "").strip() != url.strip():
        return False
    if not (rec.get("evidence_title") or "").strip():
        return False
    d = (rec.get("evidence_checked") or "")[:10]
    if len(d) != 10:
        return False
    try:
        day = datetime.date.fromisoformat(d)
    except ValueError:
        return False
    today = today or datetime.date.fromisoformat(today_cairo())
    if not (0 <= (today - day).days <= 14):
        return False
    # (٣١ ديسمبر، شرط main) التحقق بالمتصفح مش دائم: recheck_by إلزامي،
    # وممنوع يبعد عن يوم القراءة أكتر من ١٤ يوم، ومنتهي = أحمر تاني.
    rc = (rec.get("recheck_by") or "")[:10]
    if len(rc) != 10:
        return False
    try:
        rd = datetime.date.fromisoformat(rc)
    except ValueError:
        return False
    if (rd - day).days > 14:
        return False
    return today <= rd


def evidence_state(rec, checks, net=True):
    """(ok, reason) — دليل المراجعة: موجود، بيرجع 200، ونطاقه نطاق المصدر."""
    url = (checks.get("evidence_url") or "").strip()
    if not url:
        return False, "مفيش evidence_url"
    if not url.startswith(("http://", "https://")):
        return False, "evidence_url مش رابط http"
    src = rec.get("u") or rec.get("source_url") or ""
    # نسخة Wayback مقبولة كدليل **بس** لو الصفحة المؤرشفة نفس نطاق المصدر:
    # https://web.archive.org/web/<ts>/https://<source-host>/...
    if src and "web.archive.org/web/" in url:
        embedded = url.split("web.archive.org/web/", 1)[1].split("/", 1)
        inner = embedded[1] if len(embedded) > 1 else ""
        if inner.startswith(("http://", "https://")) and _same_site(inner, src):
            pass  # دليل مؤرشف من نفس المصدر — مقبول
        else:
            return False, "نسخة الأرشيف مش من نطاق المصدر (%s)" % _host(src)
    elif src and not _same_site(url, src):
        return False, "نطاق الدليل (%s) مش نطاق المصدر (%s)" % (_host(url), _host(src))
    if not net:
        return True, "ok (بلا شبكة)"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "ezz-library-daily-cap/1.0"})
        with urllib.request.urlopen(req, timeout=8) as r:
            if getattr(r, "status", 200) != 200:
                return False, "الدليل رجع %s" % r.status
    except urllib.error.HTTPError as e:
        if e.code in BROWSER_CODES and browser_ok(rec, url):
            return True, "ok (مقروء بمتصفح — %s للروبوت)" % e.code
        return False, "الدليل رجع %s" % e.code
    except Exception as e:
        if browser_ok(rec, url):
            return True, "ok (مقروء بمتصفح — %s)" % type(e).__name__
        return False, "الدليل مش راجع (%s)" % type(e).__name__
    return True, "ok"


def check_record(rec, net=True):
    """يرجّع قائمة النواقص في إثبات المراجعة لسجل واحد."""
    miss = []
    checks0 = rec.get("review_checks") or {}
    by = (rec.get("reviewed_by") or "").strip()
    if fake_reviewer(by):
        # مراجع آلي: مقبول **بس** بدليل مراجعة صالح. غير كده وهمي زي الأول.
        ok, why = evidence_state(rec, checks0, net=net)
        if not ok:
            miss.append("reviewed_by (اسم مراجع حقيقي، أو مراجع آلي بدليل — «%s»: %s)"
                        % (by or "فاضي", why))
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
                kind = "legacy" if (added and added < LEGACY_BEFORE) else "new"
                unreviewed.append((e.get("eid"), rec.get("name") or rec.get("en"), miss, kind))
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
        ev = argv[argv.index("--evidence-url") + 1] if "--evidence-url" in argv else ""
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
                if ev.strip():
                    rec["review_checks"]["evidence_url"] = ev.strip()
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
        ev = argv[argv.index("--evidence-url") + 1] if "--evidence-url" in argv else ""
        if ev.strip():
            ok, why = evidence_state(rec, {"evidence_url": ev.strip()})
            if not ok:
                print("::error::الدليل مرفوض: %s — المراجعة ما اتختمتش." % why)
                return 1
            rec["review_checks"]["evidence_url"] = ev.strip()
        json.dump(canon, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("اتختم %s — المراجع: %s%s" % (eid, by, (" · دليل: " + ev.strip()) if ev.strip() else ""))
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
    legacy = [u for u in unreviewed if u[3] == "legacy"]
    fresh = [u for u in unreviewed if u[3] == "new"]
    browser = [(e.get("eid"), (e.get("views", {}).get("catalog") or {}).get("recheck_by", ""))
               for e in canon.get("entries")
               if (e.get("views", {}).get("catalog") or {}).get("evidence_browser") is True]
    print("متحقق بمتصفح حقيقي — مش آليًا (موقع بيحجب الروبوت): %d" % len(browser))
    for eid, rc in browser:
        print("  👁 %s · إعادة فحص بحلول %s" % (eid, rc or "—"))
    print("سجلات من القطع %s بلا مراجعة كاملة: %d (منهم %d legacy — غير مراجعة، مش مقفولة، و%d جديدة)"
          % (CUTOFF, len(unreviewed), len(legacy), len(fresh)))
    for eid, name, miss, kind in unreviewed[:10]:
        print("  ✗ [%s]" % kind, eid, name, "— ناقص:", ", ".join(miss))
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
    # (٣١ ديسمبر) المراجع الآلي: مقبول بدليل صالح، مرفوض بلا دليل أو بنطاق غريب
    auto_ok = {"added": "2026-12-25", "name": "auto+evidence", "u": "https://www.mcit.gov.eg/x",
               "reviewed_by": "audit-agent", "reviewed_at": "2026-12-25",
               "review_checks": {"source_opened": True, "number_matched": True,
                                 "evidence_url": "https://www.mcit.gov.eg/page"}}
    assert check_record(auto_ok, net=False) == [], check_record(auto_ok, net=False)
    auto_bad = dict(auto_ok, review_checks={"source_opened": True, "number_matched": True,
                                            "evidence_url": "https://example.com/x"})
    assert any("نطاق" in m for m in check_record(auto_bad, net=False)), check_record(auto_bad, net=False)
    auto_none = dict(auto_ok, review_checks={"source_opened": True, "number_matched": True})
    assert any("evidence_url" in m for m in check_record(auto_none, net=False))
    # legacy بيتعلّم ومش بيتحسب مقفول
    leg = {"entries": [{"eid": "L-1", "views": {"catalog": {"added": "2026-12-26", "name": "قديم"}}}]}
    _, un, _ = scan(leg, today="2026-12-31")
    assert un and un[0][3] == "legacy", un
    # (٣١ ديسمبر) دليل المتصفح: مقبول بس بنفس الرابط + عنوان + تاريخ حديث
    brow = {"added": "2026-12-25", "name": "b", "u": "https://open.africa/",
            "reviewed_by": "audit-agent", "reviewed_at": "2026-12-31",
            "evidence_url": "https://open.africa/", "evidence_title": "Welcome",
            "evidence_checked": "2026-12-31", "evidence_browser": True,
            "recheck_by": "2027-01-14",
            "review_checks": {"source_opened": True, "number_matched": True,
                              "evidence_url": "https://open.africa/"}}
    assert browser_ok(brow, "https://open.africa/", today=datetime.date(2026, 12, 31))
    assert not browser_ok(brow, "https://other.africa/", today=datetime.date(2026, 12, 31))
    assert not browser_ok(dict(brow, evidence_checked="2026-12-01"), "https://open.africa/",
                          today=datetime.date(2026, 12, 31))
    assert not browser_ok(dict(brow, evidence_title=""), "https://open.africa/",
                          today=datetime.date(2026, 12, 31))
    assert not browser_ok(dict(brow, evidence_browser=False), "https://open.africa/",
                          today=datetime.date(2026, 12, 31))
    # (شرط main) recheck_by إلزامي على دليل المتصفح
    no_rc = {k: v for k, v in brow.items() if k != "recheck_by"}
    assert not browser_ok(no_rc, "https://open.africa/", today=datetime.date(2026, 12, 31)), "recheck_by ناقص"
    fresh = dict(brow, recheck_by="2027-01-14")
    assert browser_ok(fresh, "https://open.africa/", today=datetime.date(2026, 12, 31))
    assert not browser_ok(fresh, "https://open.africa/", today=datetime.date(2027, 1, 15)), "recheck_by منتهي"
    assert not browser_ok(dict(brow, recheck_by="2027-03-28"), "https://open.africa/",
                          today=datetime.date(2026, 12, 31)), "recheck_by أبعد من ١٤ يوم"
    print("selftest OK — السقف %d، والمراجعة محتاجة إثبات رباعي، والـbackfill للقديم بس" % DAILY_CAP)
    return 0


if __name__ == "__main__":
    sys.exit(main(".", sys.argv[1:]))
