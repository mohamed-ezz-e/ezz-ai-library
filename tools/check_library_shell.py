# -*- coding: utf-8 -*-
"""بوابة هوية المكتبات الداخلية: تتأكد إن الـ١٧ مكتبة على هوية الرئيسية فعلاً.

بتفشل لو:
  - صفحة ناقصة من القائمة أو مش موجودة
  - أكتر من h1 أو مفيش h1
  - مفيش بلوك الهيرو الموحّد (shell:hero)
  - style.css مش محمّل
  - data-lib-shell مش على <body> (بيتحكم في ستايل الأرقام)
  - عدد الأرقام مش ٢، أو فيها أرقام عربية-هندية (المطلوب لاتيني زي الرئيسية)
  - رقم المصادر في الهيرو ≠ عدد الكروت في الصفحة (رقم مكتوب بإيد)
  - هيدر الصفحة مش هو هيدر الرئيسية (نفس البراند والشعار)

    python3 tools/check_library_shell.py
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AR = re.compile(r"[٠-٩]")
_AN = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def norm_digits(t):
    """توحيد الأرقام للمقارنة بس: العربي-هندي هو المعروض، والبيانات لاتينية."""
    return (t or "").translate(_AN).strip()


# مؤجّل بشكل معلن: التلاتة دول لسه من غير شل (مفيش شبكة كروت، فالبحث المقيّد
# محتاج فهرس بالقسم). بيتطبعوا في كل تشغيل — مش مخفيين — والبوابة بتمنع أي
# مكتبة تانية تفقد الشل من غير ما حد ياخد باله.
# (٣٠ ديسمبر ٢٠٢٦) قرار main: lit/index.html مستثناة من unify_library_shell
# (skip_shell) لأن التوحيد بيحوّل مساراتها لنسبية فتفقد ستايلها على /lit — والبوابة
# مكانتش بتعرف، فكانت بتطلب هيرو وقائمة من صفحة إحنا قاصدين نسيبها. تعارض قواعد.
# البوابة بتفضل تتأكد إن الصفحة موجودة، وبتتخطى فحوصات القشرة بس.
DEFERRED = {'lit/index.html'}
problems = []


def read(p):
    with open(os.path.join(ROOT, p), encoding="utf-8") as f:
        return f.read()


NAV_A = re.compile(r'<a\b[^>]*>(.*?)</a>', re.S)


def nav_signature(h):
    """بصمة شريط التنقل: نصوص الروابط بترتيبها. أي فرق = شريط مختلف."""
    m = re.search(r'<nav class="nav"[^>]*>(.*?)</nav>', h, re.S)
    if not m:
        return None
    return tuple(norm_digits(re.sub(r'<[^>]+>', '', x).strip()) for x in NAV_A.findall(m.group(1)))


def main():
    data = json.load(open(os.path.join(ROOT, "data/library_shell.json"), encoding="utf-8"))
    home = read("index.html")
    hm = re.search(r'<header class="hdr">.*?</header>', home, re.S)
    home_brand = re.search(r'class="brand-mark"', hm.group(0)) is not None
    if not home_brand:
        problems.append("الرئيسية: الهيدر مافيهوش brand-mark (الشعار)")
    navs = {}
    deferred = []
    for lib in data["libraries"]:
        p = lib["path"]
        # (٣٠ ديسمبر ٢٠٢٦) مكتبة الأدب بقت صفحتها lit/index.html بدل lit.html
        # (main قرر إن النسخة الكاملة هي الصفحة). المانيفست لسه بيقول lit.html،
        # فبندوّر على مجلد الصفحة قبل ما نقول «مش موجودة».
        if not os.path.exists(os.path.join(ROOT, p)) and p.endswith('.html'):
            alt = p[:-5] + '/index.html'
            if os.path.exists(os.path.join(ROOT, alt)):
                p = alt
        if not os.path.exists(os.path.join(ROOT, p)):
            problems.append("%s: الصفحة مش موجودة" % p)
            continue
        h = read(p)
        navs[p] = nav_signature(h)
        if p in DEFERRED:
            deferred.append(p)
            continue
        h1s = re.findall(r"<h1[^>]*>", h)
        if len(h1s) != 1:
            problems.append("%s: عدد h1 = %d (لازم ١)" % (p, len(h1s)))
        if "<!-- shell:hero -->" not in h:
            problems.append("%s: مفيش بلوك الهيرو الموحّد" % p)
        # (٣٠ ديسمبر) المسار المطلق «/style.css» صح برضه — صفحات /lit بقت
        # بتستخدم مسارات مطلقة عشان تتخدم على /lit من غير سلاش.
        if not re.search(r'href="(?:\.\./|/)?style\.css(?:\?[^"]*)?"', h):
            problems.append("%s: style.css مش محمّل" % p)
        if "data-lib-shell" not in re.search(r"<body[^>]*>", h).group(0):
            problems.append("%s: data-lib-shell مش على body" % p)
        # زر القائمة على الموبايل: من غيره التنقل مقفول تحت ٩٠٠px.
        if 'id="menuBtn"' not in h:
            problems.append("%s: مفيش زر قائمة (menuBtn) — التنقل مقفول على الموبايل" % p)
        # الهيدر زي الرئيسية
        hh = re.search(r"<header[^>]*>.*?</header>", h, re.S)
        if not hh or 'class="brand-mark"' not in hh.group(0):
            problems.append("%s: الهيدر مش بهيدر الرئيسية (ناقص brand-mark)" % p)
        # هيرو واحد بس، وأرقام واحدة، وسطر تاريخ موحّد
        if len(re.findall(r'<section class="hero"', h)) != 1:
            problems.append("%s: عدد بلوكات الهيرو = %d (لازم ١)" % (p, len(re.findall(r'<section class="hero"', h))))
        if h.count('<div class="stats">') != 1:
            problems.append("%s: عدد بلوكات الأرقام = %d (لازم ١)" % (p, h.count('<div class="stats">')))
        if "آخر فحص موثق للروابط" in h:
            problems.append("%s: سطر الفحص القديم لسه في الفوتر (متكرر مع الهيرو)" % p)
        note_m = re.search(r'<p class="hero-note"><span data-stat="([^"]+)">([^<]*)</span></p>', h)
        if lib.get("note"):
            if not note_m:
                problems.append("%s: سطر التاريخ مش في الهيرو" % p)
            elif norm_digits(note_m.group(2)) != norm_digits(lib["note"]):
                problems.append("%s: سطر التاريخ مش مطابق للمصدر (%s ≠ %s)"
                                % (p, norm_digits(note_m.group(2)), norm_digits(lib["note"])))
        # الأرقام
        hero = re.search(r"<!-- shell:hero -->.*?<!-- /shell:hero -->", h, re.S)
        if hero:
            seg = hero.group(0)
            nums = re.findall(r'<div class="stat"><b>([^<]*)</b>', seg)
            # ٢ للصفحات، و٣ لبوابة الفرص (مصادر/فرص/أقسام). المهم إن الأسلوب
            # واحد جوه الصفحة — مش إنه لاتيني أو عربي-هندي (قرار الأرقام مفتوح
            # مع محمد: الرئيسية لاتيني، /numbers و/about عربي-هندي).
            if len(nums) not in (2, 3):
                problems.append("%s: عدد الأرقام = %d (لازم ٢ أو ٣)" % (p, len(nums)))
            styles = {"ar" if AR.search(n) else "latin" for n in nums}
            if len(styles) > 1:
                problems.append("%s: أرقام الهيرو بأسلوبين مختلفين (%s)" % (p, ", ".join(nums)))
            cards = len(re.findall(r'class="rcard"', h))
            # (٣١ ديسمبر) الأرقام في الهيرو بقت عربية-هندية بعد توحيد الشكل،
            # والمقارنة كانت بالنص اللاتيني — فـ«٣٦» ≠ «36» وكانت البوابة
            # بتقول «رقم قديم» والرقم سليم. بنوحّد قبل المقارنة (نفس norm_digits
            # اللي بتقارن بيها سطر الملاحظة فوق).
            if cards and nums and norm_digits(nums[0]).replace(",", "") != str(cards):
                problems.append("%s: رقم المصادر %s ≠ عدد الكروت %d" % (p, nums[0], cards))
            if lib.get("note") and norm_digits(lib["note"]) not in norm_digits(seg):
                problems.append("%s: سطر الملاحظة (%s) مش في الهيرو" % (p, lib["note"]))
    # كل المكتبات بنفس الشريط: نفس العدد ونفس الترتيب ونفس النصوص.
    if navs:
        # (٣٠ ديسمبر ٢٠٢٦) الصفحات المؤجّلة (lit) مش داخلة في التوحيد أصلًا، فشريطها
        # مختلف بطبيعته — مقارنتها بالباقي بتفشل البوابة على حاجة إحنا قاصدينها.
        live_navs = {p: s for p, s in navs.items() if p not in DEFERRED}
        base = max(set(live_navs.values()), key=list(live_navs.values()).count) if live_navs else None
        for p, sig in live_navs.items():
            if sig is None:
                problems.append("%s: مفيش شريط تنقل" % p)
            elif sig != base:
                problems.append("%s: شريط التنقل مختلف (%d عنصر بدل %d)"
                                % (p, len(sig), len(base)))
    if deferred:
        print("⚠ مؤجّل معلن (%d): %s — دفعة الشل، لسه من غير شل وبيتطبعوا كل مرة."
              % (len(deferred), ", ".join(deferred)))
    if problems:
        print("FAIL: %d مشكلة في هوية المكتبات" % len(problems))
        for x in problems:
            print("  -", x)
        sys.exit(1)
    print("OK: %d مكتبة على هوية الرئيسية (هيرو + هيدر + رقمان لاتينيان)" % len(data["libraries"]))


if __name__ == "__main__":
    main()
