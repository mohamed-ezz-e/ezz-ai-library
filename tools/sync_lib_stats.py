# -*- coding: utf-8 -*-
"""مزامنة رقم المصادر في هيرو كل مكتبة مع عدد الكروت الفعلي.

السبب (٢٩ ديسمبر ٢٠٢٦): خمس مكتبات كان فيها رقمين للزائر — «موردًا في المكتبة: 86»
فوق شبكة فيها 92 كارت. الرقم كان مكتوب بإيد في الهيرو وفي data/library_shell.json
وبيتفرّق عن الكروت مع كل إضافة. هنا الرقم بيتحسب من الكروت نفسها، والاتنين
(الصفحة والبيانات) بيتكتبوا من نفس الحساب.

    python3 tools/sync_lib_stats.py          # يكتب
    python3 tools/sync_lib_stats.py --check   # يتأكد بس (rc=1 لو فيه فرق)
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK = "--check" in sys.argv

STAT_RE = re.compile(r'(<div class="stat"><b>)([^<]*)(</b>)')


def main():
    path = os.path.join(ROOT, "data/library_shell.json")
    data = json.load(open(path, encoding="utf-8"))
    changed = []
    for lib in data["libraries"]:
        p = lib["path"]
        full = os.path.join(ROOT, p)
        if not os.path.exists(full):
            continue
        h = open(full, encoding="utf-8").read()
        cards = len(re.findall(r'class="rcard"', h))
        if not cards:
            continue  # صفحة أقسام/بوابة: مفيش كروت، مفيش رقم مصادرهنا
        m = STAT_RE.search(h)
        if not m:
            continue
        current = m.group(2).replace(",", "").strip()
        if current == str(cards):
            continue
        changed.append((p, current, cards))
        if CHECK:
            continue
        h = h[:m.start(2)] + str(cards) + h[m.end(2):]
        open(full, "w", encoding="utf-8").write(h)
        if lib.get("stats"):
            lib["stats"][0]["num"] = str(cards)
    if changed and not CHECK:
        json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    if changed:
        print(("FAIL: " if CHECK else "") + "رقم المصادر ≠ عدد الكروت في %d مكتبة:" % len(changed))
        for p, cur, cards in changed:
            print("  - %s: %s → %d" % (p, cur, cards))
        if CHECK:
            sys.exit(1)
    else:
        print("OK: رقم المصادر = عدد الكروت في كل مكتبة")


if __name__ == "__main__":
    main()
