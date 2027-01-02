# -*- coding: utf-8 -*-
"""فهرس القسم الإسلامي — الموارد اللي جوّه صفحات islamic/*.html.

القسم الإسلامي مش في data/sa-index.json، فمحرك البحث المقيّد (lib-shell.js)
مكانش يقدر يبحث جوّاه. الفهرس ده بيتولّد من الصفحات نفسها — من كل
<article class="src"> — فمفيش قائمة مكتوبة بإيد تفرّق عن الصفحة.

    python3 tools/gen_islamic_index.py            # يكتب data/islamic-index.json
    python3 tools/gen_islamic_index.py --check    # rc=1 لو الملف قديم
"""
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "islamic-index.json")
CHECK = "--check" in sys.argv

SRC = re.compile(r'<article class="src">(.*?)</article>', re.S)
H3 = re.compile(r"<h3[^>]*>(.*?)</h3>", re.S)
EN = re.compile(r'<span class="en">(.*?)</span>', re.S)
SID = re.compile(r'<span class="src-id">(.*?)</span>', re.S)
DESC = re.compile(r"<p>(.*?)</p>", re.S)
TAGS = re.compile(r'<span class="tag[^"]*">(.*?)</span>', re.S)
URL = re.compile(r'<a href="([^"]+)"', re.S)
TITLE = re.compile(r"<title>(.*?)</title>", re.S)


# الفقرة الأولى في الكارت كتير بتبقى «الرابط شغال على الأرجح…» أو سطر فحص،
# مش وصف. الوصف الحقيقي هو اللي مش سطر فحص؛ ولو مفيش، بنستخدم الوسوم.
CHECKY = ("الرابط شغال", "آخر فحص", "فُحص", "لم يُتحقق", "اتأكدش")


def desc_of(block):
    for m in DESC.finditer(block):
        t = txt(m.group(1))
        if t and not any(k in t for k in CHECKY):
            return t
    return ""


def txt(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()


def main():
    items = []
    pages = sorted(f for f in os.listdir(os.path.join(ROOT, "islamic")) if f.endswith(".html"))
    for page in pages:
        if page in ("search.html", "booksearch.html", "assistant.html", "index.html"):
            continue
        full = os.path.join(ROOT, "islamic", page)
        h = open(full, encoding="utf-8").read()
        tm = TITLE.search(h)
        section = txt(tm.group(1)).split("—")[0].strip() if tm else page
        for m in SRC.finditer(h):
            b = m.group(1)
            name = txt(H3.search(b).group(1)) if H3.search(b) else ""
            url = URL.search(b).group(1) if URL.search(b) else ""
            if not name or not url:
                continue
            items.append({
                "id": txt(SID.search(b).group(1)) if SID.search(b) else "",
                "n": name,
                "e": txt(EN.search(b).group(1)) if EN.search(b) else "",
                "d": desc_of(b),
                "tags": [txt(t) for t in TAGS.findall(b)],
                "u": url,
                "page": "islamic/" + page,
                "cat": section,
                "s": "islamic",
            })
    data = {"generated_from": "islamic/*.html", "count": len(items), "items": items}
    blob = json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True)
    old = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
    if blob == old:
        print("OK: فهرس القسم الإسلامي محدّث (%d مورد)" % len(items))
        return
    if CHECK:
        print("FAIL: data/islamic-index.json قديم — شغّل python3 tools/gen_islamic_index.py")
        sys.exit(1)
    open(OUT, "w", encoding="utf-8").write(blob)
    print("wrote data/islamic-index.json — %d مورد من %d صفحة" % (len(items), len(pages)))


if __name__ == "__main__":
    main()
