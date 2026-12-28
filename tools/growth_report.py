#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تقرير النمو — من عدّاد الزيارات الموجود فعلًا (abacus)، مش من تقديرات.

  python3 tools/growth_report.py .            # يكتب data/growth.json ويطبع جدول
  python3 tools/growth_report.py . --dry-run  # يطبع بدون كتابة
  python3 tools/growth_report.py --selftest

المصدر: العدّاد اللي الموقع بيرسله من count.js وapp.js — خدمة مجانية بلا كوكيز
(abacus.jasoncameron.dev) بالمفاتيح: total · dYYYY-MM-DD · p-<slug> · c-report.

قاعدة الأمانة: أي قراءة فشلت بتتسجّل في errors، ومفيش رقم بيتخترع مكانها.
اللي بيتقاس: زيارات مجمّعة بس — مفيش زوار فريدين ولا مسارات تحويل.
"""
import datetime
import json
import sys
import urllib.request

NS = "ezz-ai-library"
BASE = "https://abacus.jasoncameron.dev/get/%s/" % NS
PAGES = ["home", "catalog", "latest", "team", "about", "catalog-s-ai", "catalog-s-jobs", "catalog-s-law"]
UA = "ezz-library-growth/1.0 (+https://ezz-library.pages.dev/about)"


def get_counter(key, fetcher):
    try:
        raw = fetcher(BASE + key)
        return int(json.loads(raw).get("value", 0)), None
    except urllib.error.HTTPError as e:
        # the counter service answers 404 for a key nobody has hit yet: that is 0 visits, not a failure
        if e.code == 404:
            return 0, None
        return None, str(e)[:120]
    except Exception as e:
        return None, str(e)[:120]


def collect(fetcher, today=None):
    today = today or datetime.date.today()
    errors = []
    total, err = get_counter("total", fetcher)
    if err:
        errors.append({"key": "total", "error": err})
    days = []
    for i in range(6, -1, -1):
        d = today - datetime.timedelta(days=i)
        key = "d" + d.isoformat()
        v, err = get_counter(key, fetcher)
        if err:
            errors.append({"key": key, "error": err})
        days.append({"date": d.isoformat(), "visits": v})
    pages = []
    for slug in PAGES:
        v, err = get_counter("p-" + slug, fetcher)
        if err:
            errors.append({"key": "p-" + slug, "error": err})
        pages.append({"page": slug, "visits": v})
    known = [d["visits"] for d in days if d["visits"] is not None]
    med = sorted(known)[len(known) // 2] if known else 0
    suspect = []
    if med:
        for d in days:
            if d["visits"] is not None and d["visits"] > 5 * med:
                d["suspect"] = True
                suspect.append(d["date"])
    clean = [d["visits"] for d in days if d["visits"] is not None and not d.get("suspect")]
    pages_known = [p for p in pages if p["visits"] is not None]
    return {
        "generated_by": "tools/growth_report.py",
        "note": "أرقام من عدّاد الزيارات المجاني على الموقع. زيارات مجمّعة بلا كوكيز — مفيش زوار فريدين.",
        "as_of": today.isoformat(),
        "total_visits": total,
        "last_7_days": days,
        "week_total": sum(known) if known else None,
        "week_total_clean": sum(clean) if clean else None,
        "suspect_days": suspect,
        "top_pages": sorted(pages_known, key=lambda p: -p["visits"])[:5],
        "errors": errors,
    }


def table(doc):
    out = ["إجمالي الزيارات: %s" % (doc["total_visits"] if doc["total_visits"] is not None else "—")]
    out.append("آخر ٧ أيام: %s" % (doc["week_total"] if doc["week_total"] is not None else "—"))
    if doc.get("suspect_days"):
        out.append("بدون الأيام المشكوكة: %s" % (doc["week_total_clean"] if doc["week_total_clean"] is not None else "—"))
    for d in doc["last_7_days"]:
        mark = "  ← مشكوك (تلوث آلي)" if d.get("suspect") else ""
        out.append("  %s  %s%s" % (d["date"], d["visits"] if d["visits"] is not None else "—", mark))
    if doc["top_pages"]:
        out.append("أكثر الصفحات:")
        for p in doc["top_pages"]:
            out.append("  %-16s %d" % (p["page"], p["visits"]))
    if doc["errors"]:
        out.append("قراءات فشلت: %d" % len(doc["errors"]))
    return "\n".join(out)


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=15) as r:
        return r.read(20000).decode("utf-8", "replace")


def main(root, argv):
    if "--selftest" in argv:
        return selftest()
    doc = collect(fetch)
    print(table(doc))
    if "--dry-run" not in argv:
        import os
        with open(os.path.join(root, "data/growth.json"), "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=1)
        print("كتب data/growth.json")
    return 0


def selftest():
    values = {"total": 1000, "d2026-12-23": 40, "d2026-12-24": 60, "p-home": 300, "p-catalog": 120}

    def fake(url):
        key = url.rsplit("/", 1)[-1]
        if key == "d2026-12-20":
            raise RuntimeError("timeout")
        return json.dumps({"value": values.get(key, 0)})

    doc = collect(fake, today=datetime.date(2026, 12, 24))
    assert doc["total_visits"] == 1000, doc["total_visits"]
    assert len(doc["last_7_days"]) == 7
    assert any(e["key"] == "d2026-12-20" for e in doc["errors"]), doc["errors"]
    assert doc["top_pages"][0]["page"] == "home"
    assert doc["week_total"] == sum(d["visits"] for d in doc["last_7_days"] if d["visits"] is not None)

    def dead(url):
        raise RuntimeError("down")

    doc2 = collect(dead, today=datetime.date(2026, 12, 24))
    assert doc2["total_visits"] is None and doc2["week_total"] is None
    assert all(d["visits"] is None for d in doc2["last_7_days"])
    assert len(doc2["errors"]) == 1 + 7 + len(PAGES), len(doc2["errors"])
    print("selftest OK — جمع صحيح، فشل مسجّل بلا أرقام مخترعة")
    return 0


if __name__ == "__main__":
    sys.exit(main(".", sys.argv[1:]))
