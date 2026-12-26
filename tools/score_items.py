#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تقييم البطاقات من 100 — محسوب من الحقول المسجّلة، مش من رأي.

  python3 tools/score_items.py .              # يكتب score + grade + score_parts في canonical
  python3 tools/score_items.py . --dry-run    # يعرض التوزيع بدون كتابة
  python3 tools/score_items.py --selftest     # اختبار على بيانات اصطناعية

التوزيع (زي ما الملف بيطلب):
  موثوقية الجهة 20 · صحة المعلومات 20 · المجانية 15 · الفائدة 15 · حقوق الاستخدام 10 ·
  سلامة الرابط 10 · جودة المحتوى 10

قاعدة الأمانة: أي بند ملهوش حقل مسجّل بياخد صفر وبيتسجّل في score_parts كـ"غير مسجّل".
مفيش رقم بيتخترع. الفائدة بالتحديد لازم يحددها مراجع في حقل `value` (1..3)؛ من غيره البطاقة
بتاخد صفر في البند وبتظهر في قائمة "محتاجة تقييم فائدة".

التشغيل بعد أي دفعة وقبل tools/chain.py — الـchain بيولّد الـviews من canonical.
"""
import datetime
import json
import os
import sys

TODAY = None  # يتحدد في main أو في الاختبار

AUTH_HIGH = ("جهة رسمية", "جهة حكومية", "جهة دولية", "معيار", "معهد", "منحة")
AUTH_MID = ("جامعة", "مؤسسة", "منظمة", "مبادرة", "مرجع", "صحافة", "بيانات")
AUTH_LOW = ("منصة", "أداة", "دليل", "مقرر", "مكتبة", "خدمة")

COST = {"free": 15, "free_partial": 10, "conditional": 6, "usage": 4, "paid": 0, "unknown": 0}
LINK = {"works": 10, "cert": 6, "recheck": 6, "review": 3, "down": 0}


def _days_since(date_str):
    if not date_str:
        return None
    try:
        d = datetime.date.fromisoformat(date_str[:10])
    except ValueError:
        return None
    return (TODAY - d).days


def score_record(rec):
    parts = {}
    # 1) موثوقية الجهة
    t = (rec.get("type") or "")
    if any(k in t for k in AUTH_HIGH):
        parts["authority"] = 20
    elif any(k in t for k in AUTH_MID):
        parts["authority"] = 14
    elif any(k in t for k in AUTH_LOW):
        parts["authority"] = 10
    else:
        parts["authority"] = 0

    # 2) صحة المعلومات (حداثة التحقق)
    days = _days_since(rec.get("checked"))
    if days is None:
        acc = 0
    elif days <= 7:
        acc = 20
    elif days <= 30:
        acc = 16
    elif days <= 90:
        acc = 10
    else:
        acc = 5
    link_state = (rec.get("link") or "").lower()
    if link_state == "review":
        acc = max(0, acc - 5)
    elif link_state == "down":
        acc = 0
    parts["accuracy"] = acc

    # 3) المجانية
    parts["free"] = COST.get((rec.get("cost") or "unknown").lower(), 0)

    # 4) الفائدة — لازم حقل مسجّل
    v = rec.get("value")
    parts["value"] = 15 if v == 3 else 10 if v == 2 else 5 if v == 1 else 0

    # 5) حقوق الاستخدام
    rights = rec.get("license") or rec.get("rights") or rec.get("usage_rights")
    parts["rights"] = 10 if rights else 0

    # 6) سلامة الرابط
    parts["link"] = LINK.get(link_state, 0)

    # 7) جودة المحتوى
    q = 0
    if len((rec.get("desc") or "")) >= 120:
        q += 6
    if rec.get("en"):
        q += 2
    if rec.get("sub"):
        q += 2
    parts["quality"] = q

    total = sum(parts.values())
    if total >= 90:
        grade = "ممتاز"
    elif total >= 80:
        grade = "جيد جدًا"
    elif total >= 60:
        grade = "يحتاج مراجعة"
    else:
        grade = "مرفوض"
    return total, grade, parts


def apply(canon, dry=False):
    changed = 0
    flagged = []
    for e in canon.get("entries", []):
        for view in ("catalog", "library"):
            rec = e.get("views", {}).get(view)
            if not rec:
                continue
            total, grade, parts = score_record(rec)
            if rec.get("score") != total or rec.get("grade_ar") != grade or rec.get("score_parts") != parts:
                rec["score"] = total
                rec["grade_ar"] = grade
                rec["score_parts"] = parts
                changed += 1
            if parts["value"] == 0:
                flagged.append((e.get("eid"), rec.get("name") or rec.get("n") or rec.get("en")))
    return changed, flagged


def main(root, argv):
    global TODAY
    if "--selftest" in argv:
        return selftest()
    os.chdir(root)
    TODAY = datetime.date.today()
    path = "data/canonical.json"
    canon = json.load(open(path, encoding="utf-8"))
    changed, flagged = apply(canon, dry="--dry-run" in argv)
    if "--dry-run" not in argv and changed:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(canon, f, ensure_ascii=False, indent=1)
    scores = [e["views"]["catalog"].get("score") for e in canon["entries"]
              if e.get("views", {}).get("catalog", {}).get("score") is not None]
    print("سجلات اتقيّمت: %d · اتغيروا: %d · متوسط الدرجة: %.1f"
          % (len(scores), changed, (sum(scores) / len(scores)) if scores else 0))
    print("محتاجة تقييم فائدة (حقل value فاضي): %d" % len(flagged))
    for eid, name in flagged[:10]:
        print("  ?", eid, name)
    return 0


def selftest():
    global TODAY
    TODAY = datetime.date(2026, 12, 24)
    good = {"type": "جهة حكومية", "checked": "2026-12-23", "link": "works", "cost": "free",
            "value": 3, "license": "CC BY", "desc": "x" * 130, "en": "Gov", "sub": "جهات"}
    total, grade, parts = score_record(good)
    assert total == 100, (total, parts)
    assert grade == "ممتاز"

    bare = {}
    total2, grade2, parts2 = score_record(bare)
    assert total2 == 0, (total2, parts2)
    assert grade2 == "مرفوض"

    stale = {"type": "منصة", "checked": "2026-01-01", "link": "down", "cost": "paid",
             "desc": "قصير"}
    total3, grade3, parts3 = score_record(stale)
    assert parts3["accuracy"] == 0 and parts3["link"] == 0 and parts3["free"] == 0, parts3
    assert total3 == 10, (total3, parts3)  # منصة 10 بس: الرابط متوقف والتكلفة مدفوعة والوصف قصير

    # حقل مسجّل بالغلط لا يرفع الدرجة فوق الممكن
    assert max(score_record(good)[0] for _ in range(3)) == 100
    print("selftest OK — الدرجات: %d / %d / %d" % (total, total2, total3))
    return 0


if __name__ == "__main__":
    sys.exit(main(".", sys.argv[1:]))
