#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""محرك الاكتشاف — يلاقي مرشحين جدد ويحطهم في طابور، ومش بينشر حاجة.

  python3 tools/discover.py .            # يكتب data/candidates.json (بس)
  python3 tools/discover.py . --gaps     # تقرير الأقسام الناقصة (دور 05)
  python3 tools/discover.py . --dry-run  # يطبع بدون كتابة
  python3 tools/discover.py --selftest

المبادئ:
  * الاكتشاف لا الإثبات: اللي بيتولّد هنا CANDIDATE بس. مايدخلش canonical غير بعد تحقق بشري/وكيل.
  * سقف صارم (CAP=25) لكل دورة: التجميع أخطر من النقص.
  * منع التكرار بالدومين والرابط والاسم مقابل canonical، ومقابل المرشحين السابقين.
  * مفيش نموذج ذكاء اصطناعي: RSS وسايت ماب وروابط HTML، بتصنيف من إعدادات المصدر.
  * كل مرشح بيحمل مصدره وتاريخ اكتشافه — عشان أي حد يراجع يعرف منين جاء.
"""
import datetime
import html as htmllib
import json
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from html.parser import HTMLParser

CAP = 25
UA = "ezz-library-discovery/1.0 (+https://ezz-library.pages.dev/about)"
JUNK = re.compile(r"(login|signin|sign-in|cart|checkout|privacy|cookie|terms|/tag/|/category/|"
                  r"mailto:|javascript:)", re.I)
SOCIAL_HOSTS = ("facebook.com", "twitter.com", "x.com", "instagram.com", "youtube.com",
                "linkedin.com", "t.me", "whatsapp.com", "tiktok.com", "pinterest.com")


def norm_url(u):
    u = (u or "").strip().lower()
    u = re.sub(r"^https?://", "", u)
    u = re.sub(r"^www\.", "", u)
    u = u.split("#")[0]
    return re.sub(r"/+$", "", u)


def host_of(u):
    return norm_url(u).split("/")[0]


def fetch(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read(2_000_000).decode("utf-8", "replace")


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.out = []
        self._href = None
        self._text = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            d = dict(attrs)
            self._href = d.get("href")
            self._text = []

    def handle_data(self, data):
        if self._href is not None:
            self._text.append(data)

    def handle_endtag(self, tag):
        if tag == "a" and self._href:
            text = htmllib.unescape(" ".join(self._text)).strip()
            if text:
                self.out.append((self._href, text))
            self._href = None
            self._text = []


def parse_rss(xml_text):
    out = []
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return out
    for item in root.iter():
        tag = item.tag.split("}")[-1].lower()
        if tag not in ("item", "entry"):
            continue
        link = title = None
        for child in item:
            ct = child.tag.split("}")[-1].lower()
            if ct == "link":
                link = (child.text or "").strip() or child.get("href")
            elif ct == "title":
                title = (child.text or "").strip()
        if link:
            out.append((link, title or link))
    return out


def parse_sitemap(xml_text):
    return [(loc.strip(), "") for loc in re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", xml_text)]


def is_sitemap_index(xml_text):
    return "<sitemapindex" in xml_text[:2000]


def looks_like_html(body):
    head = body[:400].lstrip().lower()
    return head.startswith("<!doctype html") or head.startswith("<html")


def expand_sitemap(url, fetcher, depth=1, limit=12):
    """sitemapindex بيرجّع صفحات sitemap مش محتوى — بنفكّه مستوى واحد."""
    try:
        body = fetcher(url)
    except Exception:
        return []
    if looks_like_html(body):
        return []
    if not is_sitemap_index(body):
        return parse_sitemap(body)
    if depth <= 0:
        return []
    out = []
    for child, _ in parse_sitemap(body)[:limit]:
        try:
            cbody = fetcher(child)
        except Exception:
            continue
        if looks_like_html(cbody) or is_sitemap_index(cbody):
            continue
        out.extend(parse_sitemap(cbody))
    return out


def parse_html(html_text, base):
    p = Links()
    try:
        p.feed(html_text)
    except Exception:
        return []
    out = []
    for href, text in p.out:
        if href.startswith("//"):
            href = "https:" + href
        elif href.startswith("/"):
            href = base.rstrip("/") + href
        if href.startswith("http"):
            out.append((href, text))
    return out


def parse_markdown(text, base):
    """قوائم awesome: بناخد اللينكات اللي شكلها `- [اسم](https://...)` — كل واحد موقع أداة."""
    out = []
    for m in re.finditer(r"^\s*[-*+]\s+\[([^\]]{2,120})\]\((https?://[^)\s]+)\)", text, re.M):
        name, url = m.group(1).strip(), m.group(2).strip()
        if "awesome.re" in url or "badge" in url.lower():
            continue
        out.append((url, name))
    return out


def harvest(sources, fetcher, known_urls, known_hosts, known_names):
    cands, seen = [], set()
    errors = []
    for s in sources:
        if not s.get("enabled", True):
            continue
        try:
            raw = fetcher(s["url"])
        except Exception as e:  # مصدر وقع مايوقفش الدورة
            errors.append({"source": s["id"], "error": str(e)[:120]})
            continue
        kind = s.get("type", "rss")
        items = parse_rss(raw) if kind == "rss" else parse_sitemap(raw) if kind == "sitemap" \
            else parse_markdown(raw, s["url"]) if kind == "markdown" \
            else parse_html(raw, s["url"])
        for url, title in items:
            if len(cands) >= CAP:
                break
            nu = norm_url(url)
            if not nu or nu in seen or nu in known_urls:
                continue
            if host_of(url) in known_hosts:
                continue
            h = host_of(url)
            if any(h == s or h.endswith("." + s) for s in SOCIAL_HOSTS):
                continue
            if JUNK.search(url) or JUNK.search(title or ""):
                continue
            nm = re.sub(r"\s+", " ", (title or "").strip()).lower()
            if nm and nm in known_names:
                continue
            seen.add(nu)
            cands.append({
                "url": url.strip(),
                "title": (title or "").strip()[:140],
                "source": s["id"],
                "scope": s.get("scope", "global"),
                "section_hint": s.get("section_hint", ""),
                "found_at": datetime.date.today().isoformat(),
                "status": "CANDIDATE",
            })
    return cands, errors



def check_sources(sources, fetcher):
    """يتحقق إن كل نطاق ليه مصدر مفعّل، وإن كل مصدر بيرجع محتوى."""
    scopes = {"global": 0, "arabic": 0, "tools": 0}
    bad = []
    for s in sources:
        if not s.get("enabled", True):
            continue
        scopes[s.get("scope", "global")] = scopes.get(s.get("scope", "global"), 0) + 1
        try:
            raw = fetcher(s["url"])
            kind = s.get("type", "rss")
            items = parse_rss(raw) if kind == "rss" else expand_sitemap(s["url"], fetcher) if kind == "sitemap" \
                else parse_html(raw, s["url"])
            if not items:
                bad.append((s["id"], "مصدر بيرجع صفر عناصر"))
        except Exception as e:
            bad.append((s["id"], str(e)[:80]))
    print("تغطية النطاقات: " + " · ".join("%s=%d" % (k, v) for k, v in scopes.items()))
    empty = [k for k, v in scopes.items() if v == 0]
    for sid, why in bad:
        print("  ✗", sid, "—", why)
    if empty:
        print("::error::نطاقات بلا مصادر: %s" % ", ".join(empty))
        return 1
    if bad:
        print("::warning::%d مصدر فشل — شيله أو أصلحه" % len(bad))
    print("فحص المصادر: %d مصدرًا، %d نطاقًا مغطى" % (sum(scopes.values()), len(scopes) - len(empty)))
    return 0

def gaps(canon, threshold=20):
    counts = {}
    for e in canon.get("entries", []):
        rec = e.get("views", {}).get("catalog") or {}
        sec = rec.get("sec")
        if sec:
            counts[sec] = counts.get(sec, 0) + 1
    under = sorted(((s, n) for s, n in counts.items() if n < threshold), key=lambda x: x[1])
    return counts, under


def main(root, argv):
    if "--selftest" in argv:
        return selftest()
    os.chdir(root)
    canon = json.load(open("data/canonical.json", encoding="utf-8"))
    src = json.load(open("data/discovery_sources.json", encoding="utf-8"))

    if "--check-sources" in argv:
        return check_sources(src.get("sources", []), fetch)

    if "--gaps" in argv:
        counts, under = gaps(canon)
        print("أقسام تحت الحد: %d من %d" % (len(under), len(counts)))
        for s, n in under:
            print("  %-10s %d" % (s, n))
        return 0

    known_urls, known_hosts, known_names = set(), set(), set()
    for e in canon.get("entries", []):
        for view in ("catalog", "library"):
            rec = e.get("views", {}).get(view) or {}
            u = rec.get("url") or rec.get("u")
            if u:
                known_urls.add(norm_url(u))
                known_hosts.add(host_of(u))
            nm = rec.get("name") or rec.get("n") or rec.get("en")
            if nm:
                known_names.add(re.sub(r"\s+", " ", nm).strip().lower())

    prev = []
    out_path = "data/candidates.json"
    if os.path.exists(out_path):
        try:
            prev = json.load(open(out_path, encoding="utf-8")).get("candidates", [])
        except Exception:
            prev = []
    for c in prev:
        known_urls.add(norm_url(c.get("url")))

    cands, errors = harvest(src.get("sources", []), fetch, known_urls, known_hosts, known_names)
    # الحكم على المرشحين يفضل في الملف: اللي اتقيّم (مش CANDIDATE) بيتنقل زي ما هو،
    # عشان الوكيل اللي بعدنا يشوف الشغل اللي قبله بدل ما يبدأ من الصفر.
    judged = [c for c in prev if (c.get("status") or "CANDIDATE") != "CANDIDATE"]
    if judged:
        cands = cands + judged
    doc = {
        "generated_by": "tools/discover.py",
        "cap": CAP,
        "run_at": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=2))).strftime("%Y-%m-%d %H:%M"),
        "note": "مرشحون للمراجعة فقط. ممنوع النشر من الملف ده مباشرة — لازم يعدّوا على مدقق المصادر وبوابة المراجعة.",
        "count": len(cands),
        "errors": errors,
        "candidates": cands,
    }
    print("مرشحون جدد: %d (السقف %d) · مصادر فشلت: %d · محكوم عليهم محفوظين: %d"
          % (len(cands) - len(judged), CAP, len(errors), len(judged)))
    for c in cands[:10]:
        print("  +", c["section_hint"] or "-", "|", c["title"][:60], "|", c["url"][:60])
    if "--dry-run" not in argv:
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=1)
        print("كتب", out_path)
    return 0


def selftest():
    rss = """<?xml version="1.0"?><rss><channel>
      <item><title>أداة مجانية للترجمة</title><link>https://free.test/tool-a</link></item>
      <item><title>Privacy policy</title><link>https://free.test/privacy</link></item>
      <item><title>مكرر</title><link>https://known.test/x</link></item>
    </channel></rss>"""
    sitemap = """<urlset><url><loc>https://lib.test/page-1</loc></url>
      <url><loc>https://dup.test/same</loc></url></urlset>"""
    page = '<a href="/p/tool-b">أداة ب</a><a href="https://www.facebook.com/somepage">صفحة</a>'

    def fake_fetcher(url):
        return {"rss": rss, "sitemap": sitemap, "https://site.test": page}[url]

    sources = [
        {"id": "s-rss", "url": "rss", "type": "rss", "scope": "arabic", "section_hint": "CRS"},
        {"id": "s-map", "url": "sitemap", "type": "sitemap", "scope": "global", "section_hint": "BOOK"},
        {"id": "s-html", "url": "https://site.test", "type": "html", "scope": "tools", "section_hint": "AI"},
        {"id": "s-dead", "url": "dead", "type": "rss"},
    ]
    calls = {"n": 0}

    def fetcher(url):
        calls["n"] += 1
        if url == "dead":
            raise RuntimeError("boom")
        return fake_fetcher(url)

    known_urls = {norm_url("https://known.test/x")}
    known_hosts = set()
    known_names = set()
    cands, errors = harvest(sources, fetcher, known_urls, known_hosts, known_names)

    urls = [c["url"] for c in cands]
    assert "https://free.test/tool-a" in urls, urls
    assert not any("privacy" in u for u in urls), "مرشح تافه عدّى"
    assert not any("known.test" in u for u in urls), "مكرر مقابل canonical عدّى"
    assert not any("facebook.com" in u for u in urls), "رابط سوشيال عدّى"
    assert "https://lib.test/page-1" in urls
    assert any("site.test/p/tool-b" in u for u in urls), urls
    assert len(errors) == 1 and errors[0]["source"] == "s-dead", errors
    assert all(c["status"] == "CANDIDATE" for c in cands)

    # السقف
    big = [{"id": "big", "url": "rss", "type": "rss"}]
    many = "".join("<item><title>t%d</title><link>https://x.test/%d</link></item>" % (i, i)
                   for i in range(100))
    c2, _ = harvest(big, lambda u: "<rss><channel>%s</channel></rss>" % many, set(), set(), set())
    assert len(c2) == CAP, len(c2)

    canon = {"entries": [
        {"eid": "A-1", "views": {"catalog": {"sec": "AI"}}},
        {"eid": "B-1", "views": {"catalog": {"sec": "BOOK"}}},
        {"eid": "B-2", "views": {"catalog": {"sec": "BOOK"}}},
    ]}
    counts, under = gaps(canon, threshold=2)
    assert counts == {"AI": 1, "BOOK": 2}
    assert under == [("AI", 1)], under

    print("selftest OK — كشف %d مرشح، منع التكرار والسوشيال، سقف %d، تقرير الأقسام" % (len(cands), CAP))
    return 0


if __name__ == "__main__":
    sys.exit(main(".", sys.argv[1:]))
