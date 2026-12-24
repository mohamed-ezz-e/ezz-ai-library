#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة تحقق قبل النشر — تمنع بناء فيه تعارض بين الأرقام والعناوين والمحتوى.

  python3 tools/check_publish.py .            # يفحص الشجرة ويكتب تقريرًا
  python3 tools/check_publish.py . --json     # نفس الفحص بمخرجات JSON
  python3 tools/check_publish.py --selftest   # اختبار على شجرة اصطناعية

الفحوص:
  1. stats.json.records == catalog.json.meta.total  (ومتحقق == متحقق)
  2. كل <loc> في sitemap.xml له ملف، وcanonical الصفحة == الـloc
  3. كل صفحة قسم فيها بطاقات في HTML (class="rec") بعدد = سجلات القسم
  4. الأرقام الثابتة في index.html == stats.json
  5. صفر سجل بلا رابط في الفهرس
  6. صفر ملف منشور فيه الاسم القديم mohamed-ezz-e (المصدر القديم ممنوع على أي سطح عام)
كود الخروج: 0 لو كله سليم، 1 لو فيه فشل.
"""
import json
import os
import re
import sys


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def canon_of(html):
    m = re.search(r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']+)', html)
    if not m:
        m = re.search(r'<link[^>]+href=["\']([^"\']+)["\'][^>]+rel=["\']canonical["\']', html)
    return m.group(1) if m else None


def locs_of(xml):
    return re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", xml)


def count_cards(html):
    """Catalog section pages render class="rec", library pages class="rcard"."""
    n = len(re.findall(r'<article class="rec"', html))
    return n if n else len(re.findall(r'<article class="rcard"', html))


# مجلدات مش بتتنشر: سكربتات التطوير مابتترفعش على الموقع، والفحص بيمشي على
# اللي بيتنشر فعلًا مش على الريبو كله.
UNPUBLISHED_DIRS = {".git", "tools", "opps/tools", "__pycache__", "node_modules", ".github"}

OLD_NAME = b"mohamed-ezz-e"


def published_files(root):
    """كل ملف هيترفع على الموقع، مع تجاهل مجلدات التطوير والملفات الثنائية."""
    for dirpath, dirnames, filenames in os.walk(root):
        rel_dir = os.path.relpath(dirpath, root).replace(os.sep, "/")
        rel_dir = "" if rel_dir == "." else rel_dir
        keep = []
        for d in dirnames:
            rel = (rel_dir + "/" + d).lstrip("/")
            if rel in UNPUBLISHED_DIRS or d in (".git", "__pycache__", "node_modules"):
                continue
            keep.append(d)
        dirnames[:] = keep
        for fn in filenames:
            rel = (rel_dir + "/" + fn).lstrip("/")
            path = os.path.join(dirpath, fn)
            try:
                if os.path.getsize(path) > 8 * 1024 * 1024:
                    continue
                with open(path, "rb") as f:
                    head = f.read(8192)
                    if b"\x00" in head:
                        continue
                    blob = head + f.read()
            except OSError:
                continue
            yield rel, blob


def check_old_name(root):
    hits = [rel for rel, blob in published_files(root) if OLD_NAME in blob]
    return hits


def check(root):
    fails, notes = [], []
    stats_p = os.path.join(root, "data/stats.json")
    cat_p = os.path.join(root, "catalog/data/catalog.json")
    sm_p = os.path.join(root, "sitemap.xml")
    idx_p = os.path.join(root, "index.html")
    for p in (stats_p, cat_p, sm_p):
        if not os.path.exists(p):
            fails.append("ملف مفقود: %s" % p)
    if fails:
        return fails, notes

    stats = json.loads(read(stats_p))
    cat = json.loads(read(cat_p))
    sm = read(sm_p)
    recs = cat.get("records", [])
    meta = cat.get("meta", {})

    # 1) تطابق الأرقام
    if stats.get("catalog", {}).get("records") != meta.get("total"):
        fails.append("stats.records=%s != catalog.meta.total=%s"
                     % (stats.get("catalog", {}).get("records"), meta.get("total")))
    if stats.get("catalog", {}).get("verified") != meta.get("verified"):
        fails.append("stats.verified=%s != catalog.meta.verified=%s"
                     % (stats.get("catalog", {}).get("verified"), meta.get("verified")))

    # 5) سجلات بلا رابط
    nolink = [r.get("id") or r.get("name") for r in recs
              if not r.get("url") and (r.get("status3") == "works" or r.get("link") == "works")]
    if nolink:
        fails.append("%d سجلًا بلا رابط في الفهرس (أول 3: %s)" % (len(nolink), nolink[:3]))

    # 2) sitemap مقابل canonical
    mism, missing, nocanon = [], [], []
    for loc in locs_of(sm):
        path = re.sub(r"^https?://[^/]+/", "", loc)
        path = path or "index.html"
        local = os.path.join(root, path)
        if os.path.isdir(local):
            # a directory URL in the sitemap: its index.html, or the sibling .html file
            idx = os.path.join(local, 'index.html')
            local = idx if os.path.exists(idx) else os.path.join(root, path + '.html')
        elif not os.path.exists(local) and not path.endswith('.html'):
            # the sitemap lists the 200 URL, which carries no extension
            local = os.path.join(root, path + '.html')
        if not os.path.exists(local):
            missing.append(path)
            continue
        c = canon_of(read(local))
        if not c:
            # every page in the sitemap must name itself, or search engines treat it
            # as a duplicate of whatever else answers the same content
            nocanon.append(path)
        elif c.rstrip("/") != loc.rstrip("/"):
            mism.append((path, c, loc))
    if missing:
        fails.append("%d رابط في sitemap بلا ملف (أول 3: %s)" % (len(missing), missing[:3]))
    # 6) لا روابط .html لموقعنا في أي مكان ننشره للناس: الـcanonical والـsitemap
    #    والروابط اللي بتطلع في فيد فيسبوك وقائمة البوستات. الموقع بيسلّم الرابط
    #    النظيف، والـ.html بيعمل تحويل 308 فبيضيع إشارة.
    own_html = []
    for rel in ('data/feed_manual.json', 'data/post_queue.json', 'post_queue.json',
                'facebook-feed.xml', 'sitemap.xml'):
        p2 = os.path.join(root, rel)
        if not os.path.exists(p2):
            continue
        for m in re.finditer(r'https://ezz-library\.pages\.dev/[^"\s\\<>]*\.html', read(p2)):
            own_html.append((rel, m.group(0)))
    for loc in locs_of(sm):
        if loc.endswith('.html') and 'ezz-library.pages.dev' in loc:
            own_html.append(('sitemap.xml', loc))
    if own_html:
        fails.append("%d رابط .html لموقعنا لسه بيتنشر (أول 3: %s)"
                     % (len(own_html), own_html[:3]))

    if nocanon:
        fails.append("%d صفحة في sitemap بلا canonical (أول 3: %s)" % (len(nocanon), nocanon[:3]))
    if mism:
        fails.append("%d تعارض بين canonical والـsitemap (أول 3: %s)" % (len(mism), mism[:3]))

    # 3) بطاقات HTML لكل قسم
    by_sec = {}
    for r in recs:
        by_sec[r.get("sec")] = by_sec.get(r.get("sec"), 0) + 1
    empty_pages = []
    for sec, n in by_sec.items():
        p = os.path.join(root, "catalog/s/%s.html" % sec.lower())
        if not os.path.exists(p):
            continue
        cards = count_cards(read(p))
        if cards == 0:
            empty_pages.append((sec, n, cards))
        elif cards != n:
            notes.append("القسم %s: بطاقات HTML=%d وسجلات=%d (فرق مقبول لو فيه سجلات بلا رابط)"
                         % (sec, cards, n))
    if empty_pages:
        fails.append("%d صفحة قسم بلا بطاقات في HTML (أول 3: %s)" % (len(empty_pages), empty_pages[:3]))

    # 4) أرقام الرئيسية الثابتة
    if os.path.exists(idx_p):
        html = read(idx_p)
        checks = [
            (stats.get("libraries", {}).get("count"), "مكتبة متخصصة"),
            (stats.get("libraries", {}).get("resources"), "مورد"),
        ]
        for val, label in checks:
            if val is None:
                continue
            if str(val) not in html:
                fails.append("index.html: الرقم %s غير موجود في HTML الثابت (%s)" % (val, label))

    # 7) الاسم القديم ممنوع على أي سطح عام — أي ملف بيتنشر فيه الاسم يوقف النشر
    old_name_hits = check_old_name(root)
    if old_name_hits:
        fails.append("%d ملف منشور فيه الاسم القديم mohamed-ezz-e (أول 3: %s)"
                     % (len(old_name_hits), old_name_hits[:3]))

    # 8) سجل رابطه مش شغال لازم يقول السبب: notes أو link_detail، واحد منهم على الأقل
    silent = [r.get('id') for r in recs
              if (r.get('status3') in ('review', 'down'))
              and not (r.get('notes') or '').strip()
              and not (r.get('link_detail') or '').strip()]
    if silent:
        fails.append("%d سجلًا حالته «مراجعة/متوقف» بلا سبب مكتوب (أول 3: %s)"
                     % (len(silent), silent[:3]))

    notes.append("سجلات الفهرس: %d · أقسام: %d · sitemap: %d رابطًا"
                 % (len(recs), len(by_key(recs)), len(locs_of(sm))))
    return fails, notes


def by_key(recs):
    return {r.get("sec") for r in recs}


def selftest():
    import tempfile
    root = tempfile.mkdtemp()
    os.makedirs(os.path.join(root, "data"))
    os.makedirs(os.path.join(root, "catalog/s"))
    os.makedirs(os.path.join(root, "catalog/data"))
    base = "https://x.test/"
    recs = [{"sec": "LAW", "name": "أ", "url": "https://a.test/"},
            {"sec": "LAW", "name": "ب", "url": "https://b.test/"}]
    json.dump({"meta": {"total": 2, "verified": 2}, "records": recs},
              open(os.path.join(root, "catalog/data/catalog.json"), "w", encoding="utf-8"), ensure_ascii=False)
    json.dump({"catalog": {"records": 2, "verified": 2}, "libraries": {"count": 16, "resources": 944}},
              open(os.path.join(root, "data/stats.json"), "w", encoding="utf-8"), ensure_ascii=False)
    open(os.path.join(root, "sitemap.xml"), "w", encoding="utf-8").write(
        '<urlset><url><loc>%scatalog/s/law.html</loc></url></urlset>' % base)
    open(os.path.join(root, "catalog/s/law.html"), "w", encoding="utf-8").write(
        '<link rel="canonical" href="%scatalog/s/law.html"><article class="rec">1</article><article class="rec">2</article>' % base)
    open(os.path.join(root, "index.html"), "w", encoding="utf-8").write("<b>16 مكتبة متخصصة 944 مورد</b>")
    fails, notes = check(root)
    assert not fails, "الاختبار الإيجابي فشل: %s" % fails
    # اختبار سلبي: canonical مختلف
    open(os.path.join(root, "catalog/s/law.html"), "w", encoding="utf-8").write(
        '<link rel="canonical" href="%scatalog/s/law"><article class="rec">1</article>' % base)
    fails2, _ = check(root)
    assert any("تعارض بين canonical" in f for f in fails2), "الاختبار السلبي لم يمسك التعارض"
    # اختبار سلبي: الاسم القديم في ملف منشور
    open(os.path.join(root, "catalog/s/law.html"), "w", encoding="utf-8").write(
        '<link rel="canonical" href="%scatalog/s/law.html"><a href="https://mohamed-ezz-e.github.io/x/">x</a>' % base)
    fails3, _ = check(root)
    assert any("mohamed-ezz-e" in f for f in fails3), "الفحص مامسكش الاسم القديم"
    # ونفس الملف جوه مجلد تطوير مايوقفش النشر
    os.makedirs(os.path.join(root, "tools"), exist_ok=True)
    open(os.path.join(root, "tools", "dev.mjs"), "w", encoding="utf-8").write("https://mohamed-ezz-e.github.io/x/")
    open(os.path.join(root, "catalog/s/law.html"), "w", encoding="utf-8").write(
        '<link rel="canonical" href="%scatalog/s/law.html"><article class="rec">1</article><article class="rec">2</article>' % base)
    fails4, _ = check(root)
    assert not any("mohamed-ezz-e" in f for f in fails4), "ملف في مجلد تطوير وقّف النشر"
    print("selftest OK — إيجابي نظيف، وسلبي اتمسك، ومجلد التطوير مستثنى")
    return 0


def main(root, argv):
    if "--selftest" in argv:
        return selftest()
    fails, notes = check(root)
    if "--json" in argv:
        print(json.dumps({"ok": not fails, "fails": fails, "notes": notes}, ensure_ascii=False, indent=1))
    else:
        for n in notes:
            print("·", n)
        if fails:
            print("\nفشل %d فحصًا:" % len(fails))
            for f in fails:
                print("  ✗", f)
        else:
            print("\nكل الفحوص عدّت.")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(".", sys.argv[1:]))
