# -*- coding: utf-8 -*-
"""اختبارات انحدار على ثوابت المستودع — بتشتغل في CI على كل PR.

الهدف: تمسك الانحراف قبل النشر، مش تغطية كل سطر.
  python3 -m pytest -q
"""
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(p):
    with open(os.path.join(ROOT, p), encoding="utf-8") as f:
        return f.read()


def jload(p):
    return json.loads(read(p))


def norm_url(u):
    u = (u or "").strip().lower()
    u = re.sub(r"^https?://", "", u)
    u = re.sub(r"^www\.", "", u)
    return re.sub(r"/+$", "", u)


# ---------- الكتالوج ----------

def test_canonical_parses_and_has_entries():
    c = jload("data/canonical.json")
    assert c.get("entries"), "canonical.json مفيهوش entries"
    assert c["views"]["library"]["order"], "ترتيب عرض المكتبة فاضي"
    assert c["views"]["catalog"]["order"], "ترتيب عرض الفهرس فاضي"


def test_no_duplicate_urls():
    c = jload("data/canonical.json")
    # السجل الواحد بيظهر في العرضين (catalog وlibrary) بنفس الرابط — ده مش تكرار،
    # ده نفس المصدر من منظورين. التكرار الحقيقي: مصدرين مختلفين بنفس الرابط.
    seen, dups = {}, []
    for e in c["entries"]:
        urls = set()
        for view in ("catalog", "library"):
            rec = e.get("views", {}).get(view)
            if not rec:
                continue
            u = norm_url(rec.get("url") or rec.get("u"))
            if u:
                urls.add(u)
        for u in urls:
            if u in seen:
                dups.append(u)
            else:
                seen[u] = e.get("eid")
    assert not dups, "روابط مكررة بين سجلات مختلفة: %s" % dups[:5]

def test_every_catalog_record_has_required_fields():
    c = jload("data/canonical.json")
    bad = []
    for e in c["entries"]:
        rec = e.get("views", {}).get("catalog")
        if not rec:
            continue
        for field in ("sec", "sub", "name"):
            if not rec.get(field):
                bad.append((e.get("eid"), field))
    assert not bad, "سجلات ناقصة الحقول: %s" % bad[:5]


def test_stats_match_catalog():
    stats = jload("data/stats.json")
    cat = jload("catalog/data/catalog.json")
    assert stats["catalog"]["records"] == cat["meta"]["total"], "stats.records مش مطابق للفهرس"
    assert stats["catalog"]["verified"] == cat["meta"]["verified"], "stats.verified مش مطابق للفهرس"


# ---------- العناوين ----------

def test_sitemap_canonical_consistent():
    sm = read("sitemap.xml")
    locs = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", sm)
    assert locs, "sitemap.xml مفيهوش روابط"
    problems = []
    for loc in locs:
        path = re.sub(r"^https?://[^/]+/", "", loc) or "index.html"
        local = os.path.join(ROOT, path)
        # الـsitemap بيحمل الرابط النظيف (/assistants) والملف ممكن يكون
        # assistants/index.html — الحالة دي مش ملف مفقود.
        if os.path.isdir(local):
            # ممكن يكون فيه مجلد بنفس الاسم (زي management/) والصفحة الحقيقية
            # هي management.html — فبندوّر على index.html الأول وبعدها الـ.html
            idx = os.path.join(local, "index.html")
            local = idx if os.path.exists(idx) else os.path.join(ROOT, path + ".html")
        elif not os.path.exists(local) and not path.endswith(".html"):
            local = os.path.join(ROOT, path + ".html")
        if not os.path.exists(local):
            problems.append(("ملف مفقود", path))
            continue
        html = open(local, encoding="utf-8").read()
        m = re.search(r'rel="canonical"[^>]*href="([^"]+)"', html) or \
            re.search(r'href="([^"]+)"[^>]*rel="canonical"', html)
        if m and m.group(1).rstrip("/") != loc.rstrip("/"):
            problems.append(("canonical مختلف", path, m.group(1), loc))
    assert not problems, "مشاكل في sitemap/canonical: %s" % problems[:3]



# ---------- الفريق ----------

def test_team_roles_complete():
    d = jload("data/team_roles.json")
    roles = d["roles"]
    # العدد مش مكتوب بالإيد: السجل هو المرجع، والفحص بيتأكد إنه متصل من 00 بلا فجوات
    assert len(roles) >= 26, "عدد الأدوار %d أقل من 26" % len(roles)
    codes = [r["code"] for r in roles]
    assert len(set(codes)) == len(roles), "أكواد مكررة في السجل"
    assert codes == ["%02d" % i for i in range(len(roles))], "ترقيم الأدوار مش متصل من 00"
    engines = set(d["engines"])
    for r in roles:
        assert r["engine"] in engines, "محرك غير معروف في الدور %s" % r["code"]
        assert int(r["risk"]) in (1, 2, 3), "خطورة غير صالحة في الدور %s" % r["code"]
        assert r.get("evidence") is not None, "دور بلا حقل أدلة: %s" % r["code"]


def test_team_status_is_generated_not_handwritten():
    st = jload("data/team_status.json")
    assert st.get("generated_by") == "tools/team_status.py", "team_status.json مش مولّد بالأداة"
    roles = jload("data/team_roles.json")["roles"]
    assert len(st["roles"]) == len(roles), "حالة الفريق مش مغطية كل دور"
    assert sum(st["counts"].values()) == len(roles)


# ---------- الفحوص الذاتية للسكربتات ----------

def run_selftest(script):
    r = subprocess.run([sys.executable, os.path.join("tools", script), "--selftest"],
                       cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, "%s --selftest فشل:\n%s\n%s" % (script, r.stdout, r.stderr)
    assert "selftest OK" in r.stdout, "%s مطلعش selftest OK" % script


def test_check_publish_selftest():
    run_selftest("check_publish.py")


def test_score_items_selftest():
    run_selftest("score_items.py")


def test_team_status_selftest():
    run_selftest("team_status.py")


def test_gen_team_page_selftest():
    run_selftest("gen_team_page.py")
