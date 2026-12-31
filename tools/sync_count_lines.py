# -*- coding: utf-8 -*-
"""يخلّي «عدد الموارد: N» المكتوب في صفحات المكتبات مساوي لعدد الكروت الفعلي.

الرقم ده بيظهر للزائر قبل ما الـJS يشتغل (prerender / بلا جافاسكريبت)، وكان
مكتوب بإيد فبيقدم. المصدر الوحيد هو الكروت نفسها.

    python3 tools/sync_count_lines.py           # يصلّح
    python3 tools/sync_count_lines.py --check   # يفحص (exit 1 لو فيه فرق)
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = ["ai.html", "design.html", "dev.html", "marketing.html", "management.html", "research.html",
         "education.html", "engineering.html", "languages.html", "selfdev.html", "templates.html",
         "earn.html"]
# (٣٠ ديسمبر ٢٠٢٦) lit.html اتشال من القائمة: صفحة مكتبة الأدب بقت
# lit/index.html، وهي صفحة هبوط مكتبة (هيرو + أقسام) مش صفحة بطاقات،
# فمفيش «عدد الموارد» بطاقات تتزامن معاه. العدّاد بيظهر في إحصاءات الهيرو.
# (٣١ ديسمبر) ar_digits_render بيحوّل الأرقام لعربية قبل prepare_publish،
# فالنمط لازم يقبل المجموعتين — وإلا البوابة بتقول «مفيش سطر عدد الموارد»
# على صفحة سليمة. المقارنة بتتم على القيمة بعد فك الترميز.
PAT = re.compile(r'(<p class="count-line" id="countLine">عدد الموارد: )([0-9\u0660-\u0669]+)')


def _int(txt):
    return int(txt.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')))


def main():
    check = "--check" in sys.argv
    bad, fixed = [], []
    for p in PAGES:
        path = os.path.join(ROOT, p)
        # (٣٠ ديسمبر ٢٠٢٦) صفحة مكتبة الأدب بقت lit/index.html بدل lit.html.
        if not os.path.exists(path) and p.endswith('.html'):
            alt = os.path.join(ROOT, p[:-5], 'index.html')
            if os.path.exists(alt):
                path = alt
        if not os.path.exists(path):
            bad.append((p, "الصفحة مش موجودة", None, None))
            continue
        h = open(path, encoding="utf-8").read()
        cards = len(re.findall(r'class="rcard"', h))
        m = PAT.search(h)
        if not m:
            bad.append((p, "مفيش سطر عدد الموارد", None, None))
            continue
        old = int(m.group(2))
        if old == cards:
            continue
        if check:
            bad.append((p, "مكتوب %d والكروت %d" % (old, cards), old, cards))
        else:
            h = h[:m.start(2)] + str(cards) + h[m.end(2):]
            open(path, "w", encoding="utf-8").write(h)
            fixed.append((p, old, cards))
    if check:
        if bad:
            print("FAIL: %d صفحة فيها رقم قديم" % len(bad))
            for p, why, _, _ in bad:
                print("  - %s: %s" % (p, why))
            sys.exit(1)
        print("OK: عدد الموارد في %d صفحة مطابق للكروت" % len(PAGES))
        return
    if bad:
        print("تحذير:")
        for p, why, _, _ in bad:
            print("  - %s: %s" % (p, why))
    print("اتصلّح %d صفحة:" % len(fixed))
    for p, old, new in fixed:
        print("  %-18s %d → %d" % (p, old, new))


if __name__ == "__main__":
    main()
