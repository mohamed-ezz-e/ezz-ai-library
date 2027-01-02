#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""صفحة /team — مولّدة من سجل الأدوار وحالتهم المحسوبة.

  python3 tools/gen_team_page.py .            # يكتب team.html — يخدم على /team
  python3 tools/gen_team_page.py --selftest   # يبني نسخة على بيانات اصطناعية ويتحقق

الصفحة ثابتة (HTML كامل) زي باقي الموقع: مفيش JS بيبني المحتوى.
مفيش رقم مكتوب بالإيد: كل عدد من data/team_status.json.
"""
import datetime
import json
import os
import sys

BASE = "https://ezz-library.pages.dev"
CSP = ("default-src 'self'; script-src 'self' 'unsafe-inline' https:; style-src 'self' 'unsafe-inline'; "
       "img-src 'self' data: https:; connect-src 'self' https: wss:; font-src 'self' data:; "
       "object-src 'none'; base-uri 'self'; form-action 'self'")
STATUS_LABEL = {"working": ("شغال", "working"), "partial": ("جزئي", "partial"), "missing": ("غير موجود", "missing")}
RISK_LABEL = {1: "منخفض", 2: "متوسط", 3: "مرتفع"}


def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;"))


def build(roles, status, verified_at):
    st = {r["code"]: r for r in status["roles"]}
    counts = status["counts"]
    engines = []
    for r in roles:
        if r["engine"] not in engines:
            engines.append(r["engine"])

    head = """<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8"><meta name="google" content="notranslate">
<meta http-equiv="Content-Security-Policy" content="%s">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>فريق المكتبة — %d دورًا في %d محركات | مكتبة عز</title>
<meta name="description" content="سجل أدوار فريق مكتبة عز: %d دورًا موزعين على %d محركات، وحالة كل دور محسوبة من الدليل في المستودع لا مكتوبة باليد.">
<meta name="theme-color" content="#0A1A33">
<meta property="og:title" content="فريق المكتبة — مكتبة عز">
<meta property="og:description" content="%d دورًا في %d محركات، والحالة محسوبة من الدليل.">
<meta property="og:type" content="website">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="icon" href="logo.svg" type="image/svg+xml">
<link rel="stylesheet" href="fonts.css">
<link rel="stylesheet" href="style.css">
<link rel="canonical" href="%s/team">
<style>
/* بطاقات فريق المكتبة — كلاسات بدل الأنماط السطرية عشان الوضع الليلي
   والتباين العالي يقدروا يغيّروها. الألوان من توكنز النظام. */
.tm-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:12px;margin-top:12px}
.tm-card{border:var(--bw-1,1px) solid var(--border-gold-soft,rgba(212,175,55,.28));border-radius:14px;padding:14px;background:var(--bg-surface-2,rgba(255,255,255,.02))}
.tm-head{display:flex;justify-content:space-between;gap:8px;align-items:flex-start}
.tm-h{margin:0;font-size:16px}
.tm-code{font-size:13px;color:var(--text-muted,#5C6F87)}
.tm-st{white-space:nowrap;font-size:12px;padding:3px 9px;border-radius:999px;border:1px solid currentColor}
.tm-st--working{color:var(--tm-working,#1f7a4d)}
.tm-st--partial{color:var(--tm-partial,var(--text-gold,var(--c-gold-700)))}
/* (١ يناير ٢٠٢٧) الشارة «جزئي» كانت بتقع على --c-gold-700 = #8A6E1C على
   كارت #EDF0F5 = ٤٫٢٥:١ — تحت AA لنص ١٢px. --text-gold = #7A611C = ٥٫١٧:١.
   الإصلاح ده كان في team.html بإيد وضاع لما المولّد أعاد بناء الملف (395cdee02). */
.tm-st--missing{color:var(--tm-missing,#8a2b2b)}
.tm-note{margin:8px 0 6px;font-size:14px;opacity:.85}
.tm-meta{font-size:12px;opacity:.7;line-height:1.9}
.tm-count{font-size:14px;font-weight:400;opacity:.7}
html[data-theme="dark"]{--tm-working:#7BE0A8;--tm-partial:#F0C868;--tm-missing:#FF9B95;--bg-surface-2:rgba(255,255,255,.04);--text-muted:#A9BAD1}
html[data-hc="1"]{--tm-working:#8CFFBE;--tm-partial:#FFE08A;--tm-missing:#FFB3AD;--text-muted:#FFFFFF}
</style>
</head>
<body data-page="team">
<a class="skip" href="#main">تخطي إلى المحتوى</a>
<header class="hdr">
  <div class="wrap hdr-in">
    <a class="brand" href="index.html">
      <img src="logo.svg" alt="" width="42" height="42">
      <span class="brand-t"><strong>مكتبة عز</strong><small>للذكاء الاصطناعي</small></span>
    </a>
    <nav class="nav" aria-label="التنقل الرئيسي">
      <a href="index.html">الرئيسية</a>
      <a href="latest.html">أحدث الإضافات</a>
      <a href="catalog/index.html">الفهرس الشامل</a>
      <a href="about.html">عن المكتبة</a>
    </nav>
  </div>
</header>
<main id="main">
  <section class="page-head">
    <div class="wrap">
      <div class="crumb"><a href="index.html">الرئيسية</a> / فريق المكتبة</div>
      <h1>فريق المكتبة</h1>
      <p class="tm-lead"><a href="/team-work.html">كيف يعمل الفريق — سلسلة العمل من الاكتشاف للنشر ←</a></p>
      <p>%d دورًا موزعين على %d محركات. الحالة محسوبة من وجود الدليل في المستودع، مش مكتوبة باليد.</p>
    </div>
  </section>
""" % (CSP, len(roles), len(engines), len(roles), len(engines), len(roles), len(engines), BASE, len(roles), len(engines))

    summary = """  <section class="block">
    <div class="wrap">
      <div class="prose">
        <p><strong>%d شغال</strong> · <strong>%d جزئي</strong> · <strong>%d غير موجود</strong> — آخر فحص للرابط: %s</p>
        <p>الحالة بتتغير لوحدها: أول ما ملف الدليل ينتشر في المستودع، الدور بيتحول من «غير موجود» لـ«شغال» في التوليد الجاي. مفيش حد بيعدّل الحالة بإيده.</p>
      </div>
    </div>
  </section>
""" % (counts["working"], counts["partial"], counts["missing"], esc(verified_at))

    body = []
    for eng in engines:
        group = [r for r in roles if r["engine"] == eng]
        if not group:
            continue
        body.append('  <section class="block"><div class="wrap">')
        body.append('    <h2>%s <span class="tm-count">(%d)</span></h2>'
                    % (esc(eng), len(group)))
        body.append('    <div class="tm-grid">')
        for r in group:
            s = st.get(r["code"], {})
            label, color = STATUS_LABEL.get(s.get("status", "missing"), ("—", "#666"))
            ev = ", ".join(s.get("evidence_found", [])) or "—"
            body.append('      <article class="tm-card">')
            body.append('        <div class="tm-head">')
            body.append('          <h3 class="tm-h">%s <span class="tm-code">%s</span></h3>'
                        % (esc(r["name"]), esc(r["code"])))
            body.append('          <span class="tm-st tm-st--%s">%s</span>'
                        % (color, esc(label)))
            body.append('        </div>')
            body.append('        <p class="tm-note">%s</p>' % esc(r.get("note") or ""))
            body.append('        <div class="tm-meta">'
                        'المالك: %s<br>خطورة: %s<br>الدليل: %s</div>'
                        % (esc(r.get("owner", "—")), esc(RISK_LABEL.get(int(r.get("risk", 1)), "—")), esc(ev)))
            body.append('      </article>')
        body.append('    </div>')
        body.append('  </div></section>')

    foot = """  <section class="block">
    <div class="wrap">
      <div class="prose">
        <p>الأدوار الـ""" + str(len(roles)) + """ معرّفة في <code>data/team_roles.json</code>، وحالتها المحسوبة في <code>data/team_status.json</code>، والشرح الكامل في <code>docs/TEAM.md</code>.</p>
      </div>
    </div>
  </section>
</main>
<footer class="ftr">
  <div class="wrap">
    <div class="copy"><span>© ٢٠٢٦ مكتبة عز — إعداد فريق مكتبة عز — جميع الحقوق محفوظة</span>
      <span class="f-follow"><a class="tg-follow" href="https://t.me/Ezz_library" target="_blank" rel="noopener noreferrer">تابع القناة على تيليجرام</a><a class="wa-follow" href="https://whatsapp.com/channel/0029Vb93muy0rGiRNYxEbl0K" target="_blank" rel="noopener noreferrer" aria-label="قناة مكتبة عز على واتساب"><svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true" focusable="false"><path fill="currentColor" d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.872.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413"/></svg>قناة واتساب</a></span>
    </div>
  </div>
</footer>
<script src="a11y.js" defer></script>
</body>
</html>
"""
    return head + summary + "\n".join(body) + "\n" + foot


def main(root, argv):
    if "--selftest" in argv:
        return selftest()
    roles = json.load(open(os.path.join(root, "data/team_roles.json"), encoding="utf-8"))["roles"]
    status = json.load(open(os.path.join(root, "data/team_status.json"), encoding="utf-8"))
    html = build(roles, status, status.get("verified_at", ""))
    out = os.path.join(root, "team.html")
    # الصفحة بتعدّي بعد كده على preload الخط والعدّاد ووسوم og في الـchain،
    # فلو المولّد اشتغل لوحده ميجوزش يمسحهم (وإلا check_counter وفحص العدّاد يفشلوا).
    from chain_post import post as _post, preserve_og as _keep_og
    _old = open(out, encoding="utf-8").read() if os.path.exists(out) else None
    with open(out, "w", encoding="utf-8") as f:
        f.write(_keep_og(_post(html, "team.html"), _old))
    print("كتب team.html (يخدم على /team) — %d دورًا · الحالات: %s" % (len(roles), status["counts"]))
    return 0


def selftest():
    roles = [
        {"code": "00", "name": "المدير العام", "engine": "التنسيق", "owner": "طبقة", "risk": 2,
         "note": "شرح", "evidence": [{"path": "x", "proves": "partial"}]},
        {"code": "20", "name": "خبير SEO", "engine": "النشر", "owner": "مولّدات", "risk": 1,
         "note": "شرح <&>", "evidence": [{"path": "tools/gen_sitemap.py", "proves": "working"}]},
    ]
    status = {"counts": {"working": 1, "partial": 1, "missing": 0}, "verified_at": "2026-12-24",
              "roles": [{"code": "00", "status": "partial", "evidence_found": ["x"], "evidence_missing": []},
                        {"code": "20", "status": "working", "evidence_found": ["tools/gen_sitemap.py"], "evidence_missing": []}]}
    html = build(roles, status, "2026-12-24")
    assert html.count("<article") == 2, html.count("<article")
    assert "شغال" in html and "جزئي" in html
    assert "شرح &lt;&amp;&gt;" in html, "التهريب فشل"
    assert "None" not in html
    assert html.count("<h1>") == 1
    print("selftest OK — صفحة بـ2 أدوار، تهريب سليم، مفيش None")
    return 0


if __name__ == "__main__":
    sys.exit(main(".", sys.argv[1:]))
