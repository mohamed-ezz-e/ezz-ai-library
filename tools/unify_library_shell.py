# -*- coding: utf-8 -*-
"""يوحّد هوية الصفحات الداخلية (١٧ مكتبة) على هوية الصفحة الرئيسية بالحرف.

مصدر التصميم هو index.html نفسه: الهيدر بيتقرأ منه وقت التشغيل، والهيرو والأرقام
بيستخدموا نفس الكلاسات (hero / hero-in / kicker / h1en / sub / stats / stat) —
فأي تعديل على الرئيسية بيوصل للمكتبات أوتوماتيك.
بيانات كل مكتبة (الاسم/الإنجليزي/الوصف/الأرقام) في data/library_shell.json.

    python3 tools/unify_library_shell.py            # يطبّق
    python3 tools/unify_library_shell.py --check    # يفحص بس (exit 1 لو فيه فرق)
"""
import json, os, re, sys, html

# صفحة → سكوب البحث (يقراه lib-shell.js من body[data-lib-scope])
SCOPE_BY_PATH = {
    'islamic/index.html': 'islamic',
    'life/index.html': 'life',
    'laws/index.html': 'law',
}

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KICKER = "مكتبة متخصصة داخل مكتبة عز"
SUGGEST = "اقترح موردًا أو أبلغ عن رابط"
MARK_S, MARK_E = "<!-- shell:hero -->", "<!-- /shell:hero -->"


def read(p):
    with open(os.path.join(ROOT, p), encoding="utf-8") as f:
        return f.read()


def prefix_of(path):
    return "" if "/" not in path else "../"


def home_header():
    h = read("index.html")
    m = re.search(r'<header class="hdr">.*?</header>', h, re.S)
    if not m:
        raise SystemExit("header not found in index.html")
    return m.group(0)


def header_for(path, src):
    p = prefix_of(path)
    out = src
    if p:
        out = re.sub(r'href="(?!https?:|mailto:|/|#)([^"]+)"', lambda m: 'href="%s%s"' % (p, m.group(1)), out)
        out = re.sub(r'src="(?!https?:|/)([^"]+)"', lambda m: 'src="%s%s"' % (p, m.group(1)), out)
    base = path.split("/")[-1]
    if base in out:
        out = out.replace('href="%s%s"' % (p, base), 'href="%s%s" aria-current="page"' % (p, base), 1)
        out = out.replace(' aria-current="page" data-i18n="nav0"', ' data-i18n="nav0"')
    return out


AR = '٠١٢٣٤٥٦٧٨٩'


def ar(n):
    """أرقام عربية-هندية: الواجهة عربية، و«128 مصدرًا» جنب تاريخ عربي كانت
    حاجة محمد لاحظها بنفسه (٣١ ديسمبر)."""
    return ''.join(AR[int(c)] if c.isdigit() else c for c in str(n))


def hero(lib, p):
    # الإنجليزي تحت الرقم (verified sources · sections) اتشال: الصفحة عربية،
    # والنص الإنجليزي كان بيتقرأ كأنه جزء من الرقم.
    # (٢ يناير ٢٠٢٧) شريط روابط المكتبة تحت الهيرو (اختياري، من library_shell.json)
    chips_html = ""
    if lib.get("chips"):
        chips_html = ('\n  <section class="libnav"><div class="wrap chips">'
                      + ''.join('<a class="chip" href="%s">%s</a>' % (c["href"], c["label"])
                                for c in lib["chips"])
                      + '</div></section>')
    stats = "\n        ".join(
        '<div class="stat"><b data-num="1">%s</b><span>%s</span></div>' % (s["num"], s["label"])
        for s in lib["stats"])
    note = lib.get("note") or ""
    note_html = ""
    if note:
        slug = lib["path"].split("/")[0].replace(".html", "")
        key = "library_checks." + ("core" if "/" not in lib["path"] else slug)
        note_html = '\n      <p class="hero-note"><span data-stat="%s">%s</span></p>' % (key, note)
    return """%s
  <section class="hero">
    <div class="wrap hero-in">
      <span class="kicker">%s</span>
      <h1>%s</h1>
      <p class="sub">%s</p>
      <p class="hero-suggest"><a class="btn btn-gold" href="%sreport.html">%s</a></p>
      <div class="stats">
        %s
      </div>%s
    </div>
  </section>
  %s%s""" % (MARK_S, KICKER, lib["name"], lib["desc"], p, SUGGEST, stats, note_html, chips_html, MARK_E)


def ensure_css(h, p):
    # (٣٠ ديسمبر ٢٠٢٦) بوابة idempotency: version_assets.py بتحط ?v=<hash> على
    # لينك style.css بعد أول تشغيل، والمقارنة الحرفية (href="style.css") مكانتش
    # بتلاقيه، فكل تشغيل كان بيضيف لينك جديد — ٤ نسخ في ai.html وlaws/index.html
    # والبوابة حمرا كل يوم. بنقبل النسخة مع أو من غير ?v=، وبنشيل أي تكرار
    # (نفس سبب lib-shell.js تحت).
    _css = re.compile(r'\n?<link rel="stylesheet" href="%sstyle\.css(?:\?v=[^"]*)?">' % re.escape(p))
    _found = _css.findall(h)
    if _found:
        first = True

        def _keep(m):
            nonlocal first
            if first:
                first = False
                return m.group(0)
            return ''
        h = _css.sub(_keep, h)
    else:
        # version_assets.py بتحط ?v=<hash> على لينك fonts.css، والمقارنة الحرفية
        # كانت بتوقّف الأداة (٢٩ ديسمبر ٢٠٢٦). بنقبل النسخة مع أو من غير ?v=.
        m = re.search(r'<link rel="stylesheet" href="%sfonts\.css(?:\?v=[^"]*)?">' % re.escape(p), h)
        if not m:
            raise SystemExit("fonts.css link not found")
        h = h[:m.end()] + '\n<link rel="stylesheet" href="%sstyle.css">' % p + h[m.end():]
    # ستايل وبحث/بوت المكتبة
    # (٢ يناير ٢٠٢٧) lib-shell.css بقى في قايمة version_assets، فلينكه بقى
    # lib-shell.css?v=<hash> — والمقارنة الحرفية كانت بتحقن لينك تاني كل تشغيل
    # (البوابة: laws/index.html وai.html و١٤ صفحة).
    if not re.search(r'href="%slib-shell\.css[^"]*"' % re.escape(p), h):
        m = re.search(r'<link rel="stylesheet" href="%sstyle\.css(?:\?v=[^"]*)?">' % re.escape(p), h)
        h = h[:m.end()] + '\n<link rel="stylesheet" href="%slib-shell.css">' % p + h[m.end():]
    # ?v=... جزء من نفس الملف: المقارنة الحرفية كانت بتضيف سكربت تاني فوق
    # الموجود، وlib-shell.js بيحقن مربع بحث في كل تحميل → مربعين على الصفحة.
    if not re.search(r'src="%slib-shell\.js[^"]*"' % re.escape(p), h):
        m = re.search(r'</body>', h)
        h = h[:m.start()] + '<script src="%slib-shell.js" defer></script>\n' % p + h[m.start():]
    return h


def strip_old_head(h, path):
    for cls in ("page-head", "isl-hero", "life-hero"):
        m = re.search(r'<section class="%s"[^>]*>.*?</section>\s*' % cls, h, re.S)
        if m:
            return h[:m.start()] + h[m.end():], cls
    # أي هيرو قديم على أي صفحة مكتبة (lit/index.html و opps كانوا بيستخدموا .hero)
    m = re.search(r'<section class="hero">.*?</section>\s*', h, re.S)
    if m:
        return h[:m.start()] + h[m.end():], "hero قديم"
    return h, None


def strip_footer_check(h):
    """يشيل سطر «آخر فحص موثق للروابط» من الفوتر (بقى في الهيرو) عشان ميتكررش."""
    pat = (r'\s*<span data-i18n="lastUpdate">آخر فحص موثق للروابط</span>\s*'
           r'<b data-stat="catalog\.last_check_ar"[^>]*>[^<]*</b>')
    return re.sub(pat, '', h)


def dedupe_old_title(h):
    """يشيل العنوان القديم اللي بقى مكرر مع الهيرو (h1 تاني + وصفه + إحصاءه)."""
    out = h
    m = re.search(r"<!-- shell:hero -->.*?<!-- /shell:hero -->", out, re.S)
    hero = m.group(0) if m else ""
    body_wo_hero = out.replace(hero, "", 1) if hero else out
    h1s = list(re.finditer(r"<h1[^>]*>.*?</h1>", body_wo_hero, re.S))
    if not h1s:
        return out, ""
    h1 = h1s[0]
    seg_end = h1.end()
    tail = body_wo_hero[seg_end:seg_end + 3000]
    m2 = re.match(r"\s*<p class=\"sub\"[^>]*>.*?</p>", tail, re.S)
    if m2:
        seg_end += m2.end()
    tail = body_wo_hero[seg_end:seg_end + 3000]
    m3 = re.match(r"\s*<!--laws-stat:start-->.*?<!--laws-stat:end-->", tail, re.S)
    if m3:
        seg_end += m3.end()
    cut = body_wo_hero[h1.start():seg_end]
    out = out.replace(cut, "", 1)
    return out, "عنوان قديم"


def apply_one(lib, header_src, check):
    path = lib["path"]
    p = prefix_of(path)
    h = read(path)
    orig = h
    hm = re.search(r"<header[^>]*>.*?</header>", h, re.S)
    if not hm:
        raise SystemExit("no header in %s" % path)
    h = h[:hm.start()] + header_for(path, header_src) + h[hm.end():]
    h = ensure_css(h, p)
    if "data-lib-shell" not in h:
        h = re.sub(r"<body([^>]*)>", lambda m: '<body%s data-lib-shell="1">' % m.group(1), h, count=1)
    # السكوب بيقول لصندوق البحث يقرا فهرس القسم ده، مش فهرس الفرص/الأقسام.
    # صفحة القسم الإسلامي كانت من غير سكوب، فالبحث كان بيروح على بيانات تانية
    # و«الصلاة» بترجّع «لا نتائج» (٣١ ديسمبر ٢٠٢٦).
    _scope_key = next((k for k in SCOPE_BY_PATH if path.endswith(k)), None)
    if _scope_key:
        want = SCOPE_BY_PATH[_scope_key]
        if 'data-lib-scope="%s"' % want not in h:
            h = re.sub(r'data-lib-scope="[^"]*"', 'data-lib-scope="%s"' % want, h, count=1)
            if 'data-lib-scope="%s"' % want not in h:
                h = re.sub(r"<body([^>]*)>", lambda m: '<body%s data-lib-scope="%s">' % (m.group(1), want), h, count=1)
    h = re.sub(re.escape(MARK_S) + r".*?" + re.escape(MARK_E) + r"\s*", "", h, flags=re.S)
    h, removed = strip_old_head(h, path)
    anchor = h.find("</header>")
    j = h.find("data-ezz-follow", anchor)
    if j > 0 and j - anchor < 60000:
        nav = h.find("</nav>", j)
        # لو </nav> مش موجود، find بترجع -1 وده كان بيحط الهيرو جوه <!DOCTYPE>
        # نفسه (opps) — الصفحة كانت بتطلع مكسورة: الهيرو فوق <html> والهيدر القديم تحته.
        if nav > 0:
            anchor = nav + len("</nav>")
    if anchor < 0:
        raise SystemExit("no insertion anchor in %s" % path)
    else:
        anchor = anchor + len("</header>")
    h = h[:anchor] + "\n\n" + hero(lib, p) + "\n" + h[anchor:]
    h, deduped = dedupe_old_title(h)
    if deduped:
        removed = (removed + " + " + deduped) if removed else deduped
    h = strip_footer_check(h)
    if h == orig:
        print("  = %-22s بلا تغيير" % path)
        return
    if check:
        print("  ! %-22s فيه فرق" % path)
        FAIL.append(path)
        return
    with open(os.path.join(ROOT, path), "w", encoding="utf-8") as f:
        f.write(h)
    print("  ✓ %-22s (قديم: %s)" % (path, removed or "لا شيء"))


FAIL = []


def main():
    check = "--check" in sys.argv
    # --only <path> يطبّق على صفحة واحدة بس. السبب (٢٨ ديسمبر): صفحات
    # islamic/lit/life بتتولّد من مولّدات مش بتعرف الهيدر، فتشغيل التوحيد على
    # الـ18 كلهم بيمسح صور الهيرو من التلاتة دول. التحديث الجزئي بيخلّي
    # تعديل رقم مكتبة واحدة مش بيلمس الباقي.
    only = None
    if "--only" in sys.argv:
        only = sys.argv[sys.argv.index("--only") + 1]
    data = json.load(open(os.path.join(ROOT, "data/library_shell.json"), encoding="utf-8"))
    header_src = home_header()
    print("توحيد هوية المكتبات على هوية الرئيسية" + (" (فحص)" if check else ""))
    for lib in data["libraries"]:
        # صفحات ليها هيدرها الخاص (skip_shell) — متتلمسش
        if lib.get('skip_shell'):
            print('  - %-22s (مستثناة: skip_shell)' % lib['path'])
            continue
        if only and lib["path"] != only:
            continue
        apply_one(lib, header_src, check)
    if check and FAIL:
        print("FAIL: %d صفحة محتاجة توحيد" % len(FAIL))
        sys.exit(1)
    print("OK: %d مكتبة على هوية واحدة" % len(data["libraries"]))


if __name__ == "__main__":
    main()
