# -*- coding: utf-8 -*-
"""يلتقط بيانات كل مكتبة من صفحاتها الأصلية + بياناتها، ويكتب data/library_shell.json.

الأرقام كلها مأخوذة من مصدر: كروت الصفحة نفسها، أو إحصاء الصفحة القديم،
أو data/canonical.json، أو opps/assets/data/opps-*.json.
"""
import json, re, html, os, glob, subprocess, sys

FROM_GIT = "--from-git" in sys.argv
REF = "HEAD~1"

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEC = {"ai.html": "ai", "design.html": "design", "dev.html": "dev", "marketing.html": "marketing",
       "management.html": "management", "research.html": "research", "education.html": "education",
       "engineering.html": "engineering", "languages.html": "languages", "selfdev.html": "selfdev",
       "templates.html": "templates", "earn.html": "earn", "lit.html": "lit"}
EN = {"ai.html": "AI Library", "design.html": "Design &amp; Graphics", "dev.html": "Programming &amp; Tech",
      "marketing.html": "Marketing &amp; Business", "management.html": "Management &amp; Leadership",
      "research.html": "Academic Research", "education.html": "Education &amp; Training",
      "engineering.html": "Engineering &amp; Science", "languages.html": "Languages &amp; Culture",
      "selfdev.html": "Self-Development &amp; Skills", "templates.html": "Templates &amp; Resources",
      "earn.html": "Earning Online", "lit.html": "Literature &amp; Thought",
      "islamic/index.html": "Islamic Knowledge", "life/index.html": "Life &amp; Citizen Services",
      "laws/index.html": "Legal Library", "opps/index.html": "Opportunities Gateway"}
NAME = {"islamic/index.html": "المكتبة الإسلامية", "life/index.html": "دليل الخدمات اليومية",
        "laws/index.html": "المكتبة القانونية", "opps/index.html": "بوابة الفرص"}


AR2LAT = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def latin(n):
    """أرقام لاتينية بفاصل آلاف زي 1,084 في الرئيسية."""
    t = str(n).translate(AR2LAT)
    return "{:,}".format(int(t)) if t.isdigit() else t


def txt(s):
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s))).strip()


canon = json.load(open(os.path.join(ROOT, "data/canonical.json"), encoding="utf-8"))
subs = {s["id"]: len(s.get("subs") or []) for s in canon["views"]["library"]["sections"]}

opps_files = sorted(glob.glob(os.path.join(ROOT, "opps/assets/data/opps-*.json")))
opps_n, opps_kinds = 0, set()
for f in opps_files:
    d = json.load(open(f, encoding="utf-8"))
    items = d if isinstance(d, list) else d.get("items") or d.get("opportunities") or []
    opps_n += len(items)
    for it in items:
        k = it.get("kind") or it.get("type")
        if k:
            opps_kinds.add(k)

out = []
for path in ["ai.html", "design.html", "dev.html", "marketing.html", "management.html", "research.html",
             "education.html", "engineering.html", "languages.html", "selfdev.html", "templates.html",
             "earn.html", "lit.html", "islamic/index.html", "life/index.html", "laws/index.html",
             "opps/index.html"]:
    h = open(os.path.join(ROOT, path), encoding="utf-8").read()
    if FROM_GIT:
        # النسخة الأصلية من git (قبل الهيرو الموحّد) — عشان الوصف والعنوان يفضلوا حقيقيين
        h = subprocess.run(["git", "-C", ROOT, "show", "%s:%s" % (REF, path)],
                           capture_output=True, text=True, check=True).stdout
    # الوصف يتاخد من برّه بلوك الهيرو (عشان السكربت يبقى idempotent)
    h_clean = re.sub(r"<!-- shell:hero -->.*?<!-- /shell:hero -->", "", h, flags=re.S)
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", h_clean, re.S)
    name = NAME.get(path) or (txt(h1.group(1)) if h1 else "")
    desc = ""
    if h1:
        tail = h_clean[h1.end():h1.end() + 1500]
        pm = re.search(r"<p[^>]*>(.*?)</p>", tail, re.S)
        if pm:
            desc = txt(pm.group(1))
    cards = len(re.findall(r'class="rcard"', h))
    note = ""
    stats = []
    if path in SEC:
        stats.append({"num": latin(cards), "label": "موردًا في المكتبة", "label_en": "resources"})
        n = subs.get(SEC[path], 0)
        if n:
            stats.append({"num": latin(n), "label": "تصنيفًا فرعيًا", "label_en": "sub-categories"})
    elif path == "islamic/index.html":
        stats = [{"num": "128", "label": "مصدرًا متحققًا", "label_en": "verified sources"},
                 {"num": "20", "label": "قسمًا", "label_en": "sections"}]
        note = "آخر فحص للمصادر: 2026-12-25"
    elif path == "life/index.html":
        stats = [{"num": "51", "label": "خدمة متحقق منها", "label_en": "verified services"},
                 {"num": "12", "label": "مكتبة فرعية", "label_en": "sub-libraries"}]
        note = "آخر فحص للرابط من الخدمات: 25 ديسمبر 2026"
    elif path == "laws/index.html":
        stats = [{"num": "70", "label": "نصًا قانونيًا", "label_en": "legal texts"},
                 {"num": "5,040", "label": "مادة", "label_en": "articles"}]
    elif path == "opps/index.html":
        stats = [{"num": latin(opps_n), "label": "فرصة موثقة", "label_en": "documented opportunities"},
                 {"num": latin(len(opps_kinds)), "label": "أنواع فرص", "label_en": "opportunity types"}]
    out.append({"path": path, "name": name, "en": EN[path], "desc": desc, "stats": stats, "note": note})

data = {"note": "بيانات هوية المكتبات الداخلية. الوصف والأرقام من الصفحة نفسها أو من بياناتها "
                "(data/canonical.json للتصنيفات، opps/assets/data/opps-*.json للفرص).",
        "libraries": out}
p = os.path.join(ROOT, "data/library_shell.json")
open(p, "w", encoding="utf-8").write(json.dumps(data, ensure_ascii=False, indent=1))
for o in out:
    print("%-22s %-40s %s" % (o["path"], o["name"][:38], " · ".join("%s %s" % (s["num"], s["label"]) for s in o["stats"])))
print("wrote", p, "| opps items:", opps_n, "kinds:", len(opps_kinds))
