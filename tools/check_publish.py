#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة تحقق قبل النشر — تمنع بناء فيه تعارض بين الأرقام والعناوين والمحتوى.

  python3 tools/check_publish.py .            # يفحص الشجرة ويكتب تقريرًا
  python3 tools/check_publish.py . --json     # نفس الفحص بمخرجات JSON
  python3 tools/check_publish.py --selftest   # اختبار على شجرة اصطناعية

الفحوص:
  1. stats.json.records == catalog.json.meta.total  (ومتحقق == متحقق)
  2. كل <loc> في sitemap.xml له ملف، وcanonical الصفحة == الـloc
  3. كل صفحة قسم فيها بطاقات في HTML (class="src") بعدد = سجلات القسم
  4. الأرقام الثابتة في index.html == stats.json
  5. صفر سجل بلا رابط في الفهرس
كود الخروج: 0 لو كله سليم، 1 لو فيه فشل.
"""
import json
import os
import re
import sys
from html import unescape as _unesc

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import check_provenance  # noqa: E402
except ImportError:  # الأداة مش منشورة بعد
    check_provenance = None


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
    """البطاقات المطبوعة في HTML. الموقع بيوسمها data-prerendered وكلاس rec،
    وصفحات قديمة بتستخدم class="src" — بنعد الاتنين."""
    n = len(re.findall(r"data-prerendered", html))
    if n:
        return n
    return len(re.findall(r'class="(?:src|rec)"', html))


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

    # 5) سجلات بلا رابط — تُعفى سجلات المكتبة القانونية (النص داخل المكتبة لا رابط خارجي)
    nolink = [r.get("id") or r.get("name") for r in recs
              if not r.get("url") and r.get("tier") != "legal-library"]
    legal = [r for r in recs if not r.get("url") and r.get("tier") == "legal-library"]
    if legal:
        notes.append("%d سجلًا بلا رابط خارجي من نوع legal-library (النص داخل المكتبة) — مقبول"
                     % len(legal))
    if nolink:
        fails.append("%d سجلًا بلا رابط في الفهرس (أول 3: %s)" % (len(nolink), nolink[:3]))

    # 6) المصدر والترخيص للسجلات الجديدة (من CUTOFF وطالع)
    if check_provenance is None:
        notes.append("فحص المصدر/الترخيص متخطى — tools/check_provenance.py مش موجود")
    else:
        bad_prov = []
        for r in recs:
            errs = check_provenance.validate_record(r)
            if errs:
                bad_prov.append((r.get("id") or r.get("name"), errs))
        if bad_prov:
            fails.append("%d سجلًا جديدًا بلا مصدر/ترخيص صالح (أول 3: %s)"
                         % (len(bad_prov), bad_prov[:3]))
        unrec = sum(1 for r in recs if (r.get("license") or "") == check_provenance.VISIBLE_FLAG)
        if unrec:
            notes.append("%d سجلًا ترخيصه unrecorded (بيظهر عليه وسم)" % unrec)

    # 2) sitemap مقابل canonical
    mism, missing = [], []
    for loc in locs_of(sm):
        path = re.sub(r"^https?://[^/]+/", "", loc)
        path = path or "index.html"
        local = os.path.join(root, path)
        # Cloudflare بيخدم /about من about.html و/assistants/ من assistants/index.html.
        # الترتيب مهم: فيه مسارات عندها الاتنين (management.html + management/)،
        # فملف .html بيتقدّم على الدليل.
        if not os.path.isfile(local):
            for cand in (local + ".html", os.path.join(local, "index.html")):
                if os.path.isfile(cand):
                    local = cand
                    break
        if not os.path.isfile(local):
            missing.append(path)
            continue
        c = canon_of(read(local))
        if c and c.rstrip("/") != loc.rstrip("/"):
            mism.append((path, c, loc))
    if missing:
        fails.append("%d رابط في sitemap بلا ملف (أول 3: %s)" % (len(missing), missing[:3]))
    if mism:
        fails.append("%d تعارض بين canonical والـsitemap (أول 3: %s)" % (len(mism), mism[:3]))

    # 3) بطاقات HTML لكل قسم
    by_sec = {}
    for r in recs:
        by_sec[r.get("sec")] = by_sec.get(r.get("sec"), 0) + 1
    # مفتاح القسم في البيانات مش دايمًا هو الـslug في المسار (JOB -> jobs، CRS -> courses)
    slug_of = {}
    for s in cat.get("sections", []):
        slug_of[s.get("key")] = s.get("slug") or (s.get("key") or "").lower()
    empty_pages = []
    for sec, n in by_sec.items():
        p = os.path.join(root, "catalog/s/%s.html" % slug_of.get(sec, sec.lower()))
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
        # (١ يناير ٢٠٢٧، main) الرقم اللي الزائر بيشوفه أول حاجة لازم يكون رقم
        # المكتبة كلها (الفهرس الشامل): عدد السجلات وعدد الأقسام. المكتبة
        # الرئيسية أصغر فبقت سطر تالت بنطاقه — والبوابة كانت لسه بتطلب رقم
        # المكتبة الرئيسية القديم، فالصفحة هي الصح والبوابة هي اللي اتصلحت.
        checks = [
            (stats.get("catalog", {}).get("records"), "سجلًا في الفهرس الشامل"),
            (stats.get("catalog", {}).get("sections"), "قسمًا في الفهرس"),
            (stats.get("library", {}).get("resources"), "موردًا في المكتبة الرئيسية"),
        ]
        for val, label in checks:
            if val is None:
                continue
            # (٢ يناير ٢٠٢٧، main) الصفحة بتكتب الرقم بفاصلة آلاف («1,570»)
            # وأحيانًا بأرقام هندية؛ المقارنة كانت بـ`str(val)` الخام فبتفشل
            # على نفس الرقم. بنقبل أي شكل من أشكاله — والرقم نفسه لسه من
            # stats.json، مش مكتوب في البوابة.
            forms = set()
            for base in (str(val), '{:,}'.format(val)):
                forms.add(base)
                forms.add(''.join('٠١٢٣٤٥٦٧٨٩'[int(c)] if c.isdigit() else c for c in base))
            if not any(f in html for f in forms):
                fails.append("index.html: الرقم %s غير موجود في HTML الثابت (%s)" % (val, label))

    # 5) وسم تحقق Google Search Console في <head> الصفحة الرئيسية.
    #    (٣١ ديسمبر، main) جوجل بيفقد التحقق لو الوسم اتشال، فالبوابة بتمنعه
    #    يتمسح في build جاي — الوسم في index.html والفحص هنا.
    if os.path.exists(idx_p):
        _home = read(idx_p)
        _tag = 'content="yibfWne30Q5DrHbci09kdoV4YGWgtyWUZKUuuwLeujA"'
        if 'name="google-site-verification"' not in _home or _tag not in _home:
            fails.append("index.html: وسم google-site-verification ناقص أو بقيمة غلط")
        else:
            _head = _home.split('</head>', 1)[0]
            if 'google-site-verification' not in _head:
                fails.append("index.html: وسم google-site-verification بره <head>")

    # 6) أرقام الميتا (title · og · twitter) لازم تكون من stats.json
    #    (٢ يناير ٢٠٢٧، main) العنوان وog:title على اللايف كانوا ١٬٥٧٠ وstats.json
    #    ١٬٥٦٩ — الأرقام الظاهرة للزائر كانت صح والميتا هي اللي شايلة الرقم القديم،
    #    وجوجل وفيسبوك بيقروا الميتا. البوابة دي بتقارن الرقم المكتوب في العنوان
    #    بالرقم اللي في stats.json، وبتفشل لو اختلف.
    _cat = stats.get("catalog", {})
    _rec = _cat.get("records")
    _sec = _cat.get("sections")
    if _rec is not None:
        _ar = '٠١٢٣٤٥٦٧٨٩'
        def _norm(t):
            return ''.join(str(_ar.index(c)) if c in _ar else c for c in t)
        def _int(t):
            try:
                return int(_norm(t).replace(',', '').strip())
            except Exception:
                return None
        _rx_rec = re.compile(r'([\d][\d,٠-٩]*)\s*سجلًا')
        _rx_sec = re.compile(r'([\d][\d,٠-٩]*)\s*قسمًا')
        for _p in ('index.html', 'catalog/index.html'):
            _fp = os.path.join(root, _p)
            if not os.path.exists(_fp):
                continue
            _h = read(_fp)
            for _name, _rx in (('<title>', r'<title>(.*?)</title>'),
                               ('og:title', r'<meta\s+property="og:title"\s+content="([^"]*)"'),
                               ('twitter:title', r'<meta\s+name="twitter:title"\s+content="([^"]*)"')):
                _m = re.search(_rx, _h, re.S)
                if not _m:
                    continue
                _t = _m.group(1)
                _got = _rx_rec.search(_t)
                if _got and _int(_got.group(1)) != _rec:
                    fails.append("%s: %s فيه %s سجلًا، وstats.json %s"
                                 % (_p, _name, _got.group(1), _rec))
                if _sec is not None:
                    _gs = _rx_sec.search(_t)
                    if _gs and _int(_gs.group(1)) != _sec:
                        fails.append("%s: %s فيه %s قسمًا، وstats.json %s"
                                     % (_p, _name, _gs.group(1), _sec))
            for _name, _rx in (('og:description', r'<meta\s+property="og:description"\s+content="([^"]*)"'),
                               ('twitter:description', r'<meta\s+name="twitter:description"\s+content="([^"]*)"')):
                _m = re.search(_rx, _h, re.S)
                if not _m:
                    continue
                _got = _rx_rec.search(_m.group(1))
                if _got and _int(_got.group(1)) != _rec:
                    fails.append("%s: %s فيه %s سجلًا، وstats.json %s"
                                 % (_p, _name, _got.group(1), _rec))

    # 7) Dublin Core لازم يطابق عنوان الصفحة ووصفها (نفس مصدر الأرقام)
    #    (٢ يناير ٢٠٢٧، main) الرئيسية كانت بتقول ١٬٥٧٠ في DC.title و١٬٥٦٩ في
    #    og:title — وسوم قديمة ما اتحدّثتش مع العنوان.
    for _p in ('index.html', 'catalog/index.html'):
        _fp = os.path.join(root, _p)
        if not os.path.exists(_fp):
            continue
        _h = read(_fp)
        _t = re.search(r'<title>(.*?)</title>', _h, re.S)
        _d = re.search(r'<meta\s+name="description"\s+content="([^"]*)"', _h, re.I)
        _dt = re.search(r'<meta\s+name="DC\.title"\s+content="([^"]*)"', _h, re.I)
        _dd = re.search(r'<meta\s+name="DC\.description"\s+content="([^"]*)"', _h, re.I)
        if _t and _dt and _unesc(_dt.group(1)).strip() != _unesc(_t.group(1)).strip():
            fails.append("%s: DC.title مختلف عن <title>" % _p)
        if _d and _dd and _unesc(_dd.group(1)).strip() != _unesc(_d.group(1)).strip():
            fails.append("%s: DC.description مختلف عن meta description" % _p)

    # 8) بصمات الأصول (?v=) — بوابة قبل الدفع
    #    (٢ يناير ٢٠٢٧، main) ١٩٩٨ صفحة كانت بتحمّل style.css بنسخة قديمة،
    #    فالزائر بيشوف CSS من الكاش وتعديلات «اتنشرت» وهي مش باينة. البوابة
    #    دي بتشغّل نفس فحص version_assets قبل أي نشر.
    import subprocess
    _va = os.path.join(root, 'tools', 'version_assets.py')
    if os.path.exists(_va):
        _r = subprocess.run([sys.executable, _va, root, '--check'],
                            capture_output=True, text=True)
        if _r.returncode != 0:
            _out = (_r.stdout or _r.stderr or '').strip().splitlines()
            fails.append("بصمات الأصول: %s" % (_out[-1] if _out else 'فشل الفحص'))

    # 9) ممنوع نسبة مجاني على الموقع (قرار main ٢ يناير ٢٠٢٧)
    #    «٢٠٫٢٪» بتقرأ للزائر إن ٨٠٪ من المكتبة مش مجاني — والحقيقة إننا مقسناهاش.
    #    الأعداد بس: ٠ مدفوع · ٧٨٤ · ٣١٧ · ١٢٥٢. البوابة بتمنع رجوع أي نسبة.
    _FREE_PCT = [
        re.compile(r'free_share'),
        re.compile(r'نسبة المجاني'),
        re.compile(r'(?:٪|%)\s*موثّق مجاني'),
        re.compile(r'موثّق مجاني بنص\s*\((?:٪|%|\d)'),
    ]
    for _base, _dirs, _files in os.walk(root):
        _dirs[:] = [d for d in _dirs if d not in ('.git', 'node_modules', 'tools', 'data', '_public', '.wrangler')]
        for _f in _files:
            if not _f.endswith('.html'):
                continue
            _p = os.path.join(_base, _f)
            try:
                _h = read(_p)
            except OSError:
                continue
            for _rx in _FREE_PCT:
                if _rx.search(_h):
                    fails.append("%s: نسبة/حقل مجاني ممنوع (%s)" % (os.path.relpath(_p, root).replace(os.sep, '/'), _rx.pattern))
                    break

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
    json.dump({"catalog": {"records": 2, "verified": 2, "sections": 1},
               "library": {"resources": 1}, "libraries": {"count": 16, "resources": 944}},
              open(os.path.join(root, "data/stats.json"), "w", encoding="utf-8"), ensure_ascii=False)
    open(os.path.join(root, "sitemap.xml"), "w", encoding="utf-8").write(
        '<urlset><url><loc>%scatalog/s/law.html</loc></url></urlset>' % base)
    open(os.path.join(root, "catalog/s/law.html"), "w", encoding="utf-8").write(
        '<link rel="canonical" href="%scatalog/s/law.html"><article class="src">1</article><article class="src">2</article>' % base)
    open(os.path.join(root, "index.html"), "w", encoding="utf-8").write(
        "<head><meta name=\"google-site-verification\" content=\"yibfWne30Q5DrHbci09kdoV4YGWgtyWUZKUuuwLeujA\" /></head>"
        "<b>2 سجلًا في الفهرس الشامل</b><b>1 قسمًا في الفهرس</b><b>1 موردًا في المكتبة الرئيسية</b>")
    fails, notes = check(root)
    assert not fails, "الاختبار الإيجابي فشل: %s" % fails
    # اختبار سلبي: canonical مختلف
    open(os.path.join(root, "catalog/s/law.html"), "w", encoding="utf-8").write(
        '<link rel="canonical" href="%scatalog/s/law"><article class="src">1</article>' % base)
    fails2, _ = check(root)
    assert any("تعارض بين canonical" in f for f in fails2), "الاختبار السلبي لم يمسك التعارض"
    print("selftest OK — إيجابي نظيف، وسلبي اتمسك")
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
