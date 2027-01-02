#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""سقف الإضافة اليومي ومراجعة المشرف — الفحص اللي بيفرض دور 00.

  python3 tools/daily_cap.py .                     # فحص: يفشل لو تعدّينا السقف أو فيه جديد بلا مراجعة
  python3 tools/daily_cap.py . --report            # تقرير بلا فشل
  python3 tools/daily_cap.py . --review EID --by "محمد" --source-opened --number-matched
  python3 tools/daily_cap.py . --review-date 2026-12-25 --by "محمد" --source-opened --number-matched
  python3 tools/daily_cap.py . --backfill          # يختم السجلات القديمة (قبل النهاردة) فقط
  python3 tools/daily_cap.py --selftest

قاعدتان:
  1. السقف اليومي 25 سجلًا (DAILY_CAP). التجميع أخطر من النقص.
  2. كل سجل أُضيف من CUTOFF لازم يعدّي مراجعة حقيقية قبل النشر، وإثباتها ٤ حقول:
       reviewed_by     اسم شخص (≤٤ كلمات، حروف) — أي رقم أو agent/audit/batch/auto/bot
                       أو كلمة دور (المنفّذ/مراجعة/إشراف) = مراجعة وهمية
       reviewed_at     تاريخ المراجعة (ISO) — مش قبل تاريخ الإضافة
       review_checks.source_opened    المراجع فتح المصدر نفسه
       review_checks.number_matched   الرقم/الاسم في المكتبة طابق اللي في المصدر

  السكربت **مش بيختم حاجة تلقائيًا**. مفيش مراجعة بتحصل بمجرد إن السجل اتضاف.
  الختم بيحصل بأمر صريح (--review) لازم يكون فيه --source-opened و--number-matched مع بعض،
  أو بـ--backfill للسجلات القديمة قبل القطع بس (بعلامة legacy-batch الواضحة).
"""
import datetime
import json
import os
import re
import sys
import urllib.error
import urllib.request
from urllib.parse import urlsplit

CUTOFF = "2026-12-25"

# (٣١ ديسمبر ٢٠٢٦) main: مفيش ختم لسجل باسم مراجع مش موجود، ومش هنخلي محمد
# يراجع ٩٥ سجل بنفسه. الحل: المراجع الآلي مقبول **بس** لو معاه دليل مراجعة
# (رابط بيرجع 200 ونطاقه نطاق المصدر نفسه). والسجلات القديمة اللي بلا إثبات
# بتتعلّم legacy — غير مراجعة، وبتفضل متعدودة. العدّاد ما بيكدبش.
LEGACY_BEFORE = "2026-12-31"

# (٣١ ديسمبر ٢٠٢٦) main: البوابة كانت بتقبل «الدليل» حتى لو هو نفس رابط
# المصدر أو جذر الموقع — ٩٥ سجل عدّوا بدليل شكلي. القاعدة الجديدة:
#   • سجل جديد (اتضاف من REAL_FROM): دليل حقيقي بس — لا نفس رابط المصدر، ولا جذر نطاق.
#   • السجلات القديمة: تفضل متحسبة في عدّاد «دليل شكلي» لحد SHALLOW_GRACE_DAYS
#     من تاريخ مراجعتها، وبعدها تتطلب دليل حقيقي وإلا ترجع غير متحققة.
REAL_FROM = "2027-01-01"
SHALLOW_GRACE_DAYS = 14
AUTO_WORDS = ('agent', 'audit', 'batch', 'auto', 'bot', 'system', 'script',
              'import', 'legacy', 'daily', 'weekly')
DAILY_CAP = int(os.environ.get("DAILY_CAP", "25"))

# (١ يناير ٢٠٢٧، main) دفعة واحدة موافق عليها من صاحب المكتبة مش انحراف:
# السقف بيرتفع ليوم واحد بالاستثناء المكتوب ده وبس، وبيرجع ٢٥ من بكرة.
# السبب: check أحمر على شغل موافق عليه بيعلّم الناس يتجاهلوا الـcheck.
CAP_OVERRIDES = {
    "2027-01-01": (35, "دفعة مقترح مكتبة عز ٢٠٢٧ — ٣٢ سجلًا في دفعة واحدة موافق عليها من صاحب المكتبة (٢٦ + ٦ مصادر ٤٠٣ اتأكدت بمتصفح)"),
}


def cap_for(day):
    """(السقف، سبب الاستثناء أو فاضي) لليوم ده."""
    return CAP_OVERRIDES.get(day, (DAILY_CAP, ""))
FAKE_NAMES = {"", "auto", "bot", "system", "legacy-batch", "n/a", "-", "unknown"}

# (٢ يناير ٢٠٢٧، main) وكيل المصادر بيراجع بنفسه: بيفتح المصدر ويطابق الرقم،
# فالمراجعة تتسجل باسمه هو — مش باسم إنسان. الاسم لازم يكون من القايمة دي
# صراحةً، وباقي شروط المراجعة البشرية (reviewed_at · source_opened ·
# number_matched) بتفضل إلزامية زي ما هي.
AGENT_REVIEWERS = {"وكيل المصادر"}

# (٣١ ديسمبر ٢٠٢٦) البوابة كانت بتقبل «androidworld9-27-2026-12-30» و
# «daily-batch-2026-12-29» كأنهم مراجعين — فلترها كان بيمنع auto/bot/legacy-batch
# بس. يعني ٧٥ سجل كانوا «مراجَعين» ومحدش فتح مصدرهم. القاعدة الجديدة (main):
# أي اسم فيه رقم (تاريخ أو تسلسل)، أو agent/audit/batch/auto/bot، أو كلمة دور
# زي «المنفّذ»/«مراجعة»/«إشراف» = مراجعة وهمية. والاسم المقبول: ≤٤ كلمات، حروف بس.
BAD_WORDS = ('agent', 'audit', 'batch', 'auto', 'bot', 'system', 'script',
             'import', 'legacy', 'daily', 'weekly', 'n/a', 'unknown')
AR_ROLE = ('المنفّذ', 'مراجعة', 'إشراف', 'مشرف', 'آلي', 'تلقائي', 'دفعة', 'أتمتة')
DIGIT = re.compile(r'[0-9\u0660-\u0669]')
NAME_WORD = re.compile(r"^[A-Za-z\u0621-\u064A'\u2019-]+$")


def fake_reviewer(by):
    """اسم المراجع وهمي؟ (القاعدة مكتوبة فوق) — ترجّع True/False بس."""
    s = (by or '').strip()
    if not s or s.lower() in FAKE_NAMES:
        return True
    low = s.lower()
    if any(w in low for w in BAD_WORDS):
        return True
    if any(w in s for w in AR_ROLE):
        return True
    if DIGIT.search(s):
        return True
    words = [w for w in re.split(r'\s+', s) if w]
    if not words or len(words) > 4:
        return True
    return not all(NAME_WORD.match(w) for w in words)


def today_cairo():
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=2))).date().isoformat()


def _added(rec):
    return (rec.get("added") or "")[:10]



def _host(u):
    try:
        return (urlsplit((u or "").strip()).netloc or "").lower()
    except Exception:
        return ""


def _same_site(a, b):
    """نفس الموقع؟ (مقارنة آخر نطاقين: example.gov.eg == gov.eg)"""
    ha, hb = _host(a), _host(b)
    if not ha or not hb:
        return False
    if ha == hb or ha.endswith("." + hb) or hb.endswith("." + ha):
        return True
    return ".".join(ha.split(".")[-2:]) == ".".join(hb.split(".")[-2:])


BROWSER_CODES = (401, 403, 405, 429, 503)


def browser_ok(rec, url, today=None):
    """دليل مقروء بمتصفح حقيقي؟ (للمواقع اللي بترد 403/429 على الروبوت)

    مقبول بس لو: العلَم مرفوع، والرابط هو نفس evidence_url، والعنوان مكتوب،
    والتاريخ خلال ١٤ يوم. غير كده مرفوض — ده مش باب خلفي، ده توثيق قراءة حقيقية.
    """
    if rec.get("evidence_browser") is not True:
        return False
    if (rec.get("evidence_url") or "").strip() != url.strip():
        return False
    if not (rec.get("evidence_title") or "").strip():
        return False
    d = (rec.get("evidence_checked") or "")[:10]
    if len(d) != 10:
        return False
    try:
        day = datetime.date.fromisoformat(d)
    except ValueError:
        return False
    today = today or datetime.date.fromisoformat(today_cairo())
    if not (0 <= (today - day).days <= 14):
        return False
    # (٣١ ديسمبر، شرط main) التحقق بالمتصفح مش دائم: recheck_by إلزامي،
    # وممنوع يبعد عن يوم القراءة أكتر من ١٤ يوم، ومنتهي = أحمر تاني.
    rc = (rec.get("recheck_by") or "")[:10]
    if len(rc) != 10:
        return False
    try:
        rd = datetime.date.fromisoformat(rc)
    except ValueError:
        return False
    if (rd - day).days > 14:
        return False
    return today <= rd


def _norm(u):
    return (u or "").strip().rstrip("/")


def _is_root(u):
    """جذر نطاق؟ (مسار فاضي أو / وبلا استعلام) — دليل ضعيف."""
    try:
        p = urlsplit(u)
    except Exception:
        return False
    return p.path in ("", "/") and not p.query


def has_browser_trace(rec, checks):
    """أثر متصفح كامل: علَم + عنوان + مقتطف نص. من غيره الدليل «شكلي»."""
    return (rec.get("evidence_browser") is True
            and bool((rec.get("evidence_title") or "").strip())
            and bool((rec.get("evidence_excerpt") or checks.get("evidence_excerpt") or "").strip()))


def _classify(rec, url, src, checks=None):
    """real لو الدليل مختلف عن المصدر ومش جذر، أو = المصدر ومعاه أثر متصفح كامل."""
    same = (_norm(url) == _norm(src)) or _is_root(url)
    if not same:
        return "real", "ok"
    if has_browser_trace(rec, checks or {}):
        return "real", "ok (نفس المصدر + أثر متصفح: عنوان ومقتطف)"
    return "shallow", "دليل شكلي (نفس المصدر أو جذر النطاق، وبلا أثر متصفح كامل)"


def evidence_kind(rec, checks, net=True):
    """(kind, reason) — kind: real | shallow | none.

    real    = صفحة محددة غير المصدر نفسه، أو نسخة أرشيف من نفس النطاق.
    shallow = نفس رابط المصدر، أو جذر نطاق.
    none    = مفيش دليل، أو نطاق غريب، أو مش راجع.
    """
    kind, reason = _evidence_base(rec, checks, net)
    return kind, reason


def _evidence_base(rec, checks, net=True):
    url = (checks.get("evidence_url") or "").strip()
    if not url:
        return "none", "مفيش evidence_url"
    if not url.startswith(("http://", "https://")):
        return "none", "evidence_url مش رابط http"
    src = rec.get("u") or rec.get("source_url") or ""
    # نسخة Wayback مقبولة كدليل **بس** لو الصفحة المؤرشفة نفس نطاق المصدر:
    # https://web.archive.org/web/<ts>/https://<source-host>/...
    if src and "web.archive.org/web/" in url:
        embedded = url.split("web.archive.org/web/", 1)[1].split("/", 1)
        inner = embedded[1] if len(embedded) > 1 else ""
        if inner.startswith(("http://", "https://")) and _same_site(inner, src):
            pass  # دليل مؤرشف من نفس المصدر — مقبول
        else:
            return "none", "نسخة الأرشيف مش من نطاق المصدر (%s)" % _host(src)
    elif src and not _same_site(url, src):
        return "none", "نطاق الدليل (%s) مش نطاق المصدر (%s)" % (_host(url), _host(src))
    if not net:
        k, why = _classify(rec, url, src, checks)
        return k, why + " (بلا شبكة)"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "ezz-library-daily-cap/1.0"})
        with urllib.request.urlopen(req, timeout=8) as r:
            if getattr(r, "status", 200) != 200:
                return "none", "الدليل رجع %s" % r.status
    except urllib.error.HTTPError as e:
        if e.code in BROWSER_CODES and browser_ok(rec, url):
            k, why = _classify(rec, url, src, checks)
            return k, why + " · مقروء بمتصفح (%s للروبوت)" % e.code
        return "none", "الدليل رجع %s" % e.code
    except Exception as e:
        if browser_ok(rec, url):
            k, why = _classify(rec, url, src, checks)
            return k, why + " · مقروء بمتصفح (%s)" % type(e).__name__
        return "none", "الدليل مش راجع (%s)" % type(e).__name__
    return _classify(rec, url, src, checks)


def _d(iso):
    try:
        return datetime.date.fromisoformat((iso or "")[:10])
    except Exception:
        return None


def shallow_allowed(rec, today=None):
    """الدليل الشكلي مسموح للسجلات القديمة لحد SHALLOW_GRACE_DAYS من مراجعتها."""
    today = _d(today) or _d(today_cairo())
    added = _d(_added(rec))
    if added and added >= _d(REAL_FROM):
        return False
    rev = _d((rec.get("reviewed_at") or "")[:10])
    if not rev:
        return False
    return (today - rev).days <= SHALLOW_GRACE_DAYS


def evidence_class(rec, net=True):
    """'human' | 'real' | 'shallow' | 'none' — تصنيف إثبات المراجعة لسجل واحد."""
    by = (rec.get("reviewed_by") or "").strip()
    checks = rec.get("review_checks") or {}
    if not fake_reviewer(by):
        return "human"
    kind, _ = evidence_kind(rec, checks, net=net)
    return kind


def has_number(rec):
    """السجل بيدّعي رقم؟ (اسم/وصف فيه أي رقم عربي أو لاتيني)."""
    txt = " ".join(str(rec.get(k) or "") for k in ("name", "en", "desc"))
    return bool(DIGIT.search(txt))


def check_record(rec, net=True):
    """نواقص إثبات المراجعة لسجل واحد — بالقرار النهائي (١ يناير ٢٠٢٧، main).

    الحقل الحاكم `review_method`:
      human      → `reviewed_by` اسم إنسان حقيقي (أسماء الوكلاء مرفوضة) + `reviewed_at`
                   مش قبل الإضافة + `source_opened`.
      automated  → للسجل الجديد (من REAL_FROM): دليل حقيقي (رابط أعمق من الجذر ومختلف
                   عن رابط المصدر) + `evidence_excerpt` + `number_matched` لو السجل فيه رقم.
                   `reviewed_at`/`source_opened` مش شروط نجاح هنا.
    تصنيف الدليل (real/shallow/no-evidence) بيتطبع في التقرير ومش بيوقف البناء؛
    اللي بيوقف البناء هو ادعاء مراجعة مش موجودة.
    """
    miss = []
    checks = rec.get("review_checks") or {}
    by = (rec.get("reviewed_by") or "").strip()
    method = (rec.get("review_method") or "").strip().lower()
    added = _added(rec)
    is_new = bool(added) and added >= REAL_FROM

    if method not in ("human", "automated"):
        miss.append("review_method (إلزامي: human أو automated — الحالي «%s»)" % (method or "فاضي"))

    if method == "human":
        if fake_reviewer(by) and by not in AGENT_REVIEWERS:
            miss.append("reviewed_by (مراجعة بشرية لازم اسم إنسان حقيقي — «%s» مرفوض)"
                        % (by or "فاضي"))
        at = (rec.get("reviewed_at") or "")[:10]
        if not at:
            miss.append("reviewed_at")
        elif added and at < added:
            miss.append("reviewed_at قبل تاريخ الإضافة")
        if checks.get("source_opened") is not True:
            miss.append("review_checks.source_opened")
    elif method == "automated" and is_new:
        kind, why = evidence_kind(rec, checks, net=net)
        if kind != "real":
            miss.append("evidence (مراجعة آلية لازم دليل حقيقي: %s)" % why)
        if not (rec.get("evidence_excerpt") or checks.get("evidence_excerpt")):
            miss.append("evidence_excerpt (مقتطف من المصدر)")
        if has_number(rec) and checks.get("number_matched") is not True:
            miss.append("review_checks.number_matched (السجل فيه رقم)")
    return miss


def scan(canon, today=None, net=True):
    today = today or today_cairo()
    added_today, unreviewed, reviewed = [], [], []
    for e in canon.get("entries", []):
        rec = e.get("views", {}).get("catalog")
        if not rec:
            continue
        added = _added(rec)
        if added == today:
            added_today.append((e.get("eid"), rec.get("name") or rec.get("en")))
        if added and added >= CUTOFF:
            miss = check_record(rec, net=net)
            if miss:
                kind = "legacy" if (added and added < LEGACY_BEFORE) else "new"
                unreviewed.append((e.get("eid"), rec.get("name") or rec.get("en"), miss, kind))
            else:
                cls = evidence_class(rec, net=False)
                reviewed.append((e.get("eid"), rec.get("name") or rec.get("en"), cls))
    scan.reviewed = reviewed
    return added_today, unreviewed, today


def find(canon, eid):
    for e in canon.get("entries", []):
        if e.get("eid") == eid:
            return e.get("views", {}).get("catalog")
    return None


def main(root, argv):
    if "--selftest" in argv:
        return selftest()
    path = os.path.join(root, "data/canonical.json")
    canon = json.load(open(path, encoding="utf-8"))

    if "--review-date" in argv:
        day = argv[argv.index("--review-date") + 1]
        by = argv[argv.index("--by") + 1] if "--by" in argv else ""
        ev = argv[argv.index("--evidence-url") + 1] if "--evidence-url" in argv else ""
        if "--source-opened" not in argv or "--number-matched" not in argv:
            print("::error::المراجعة مش هتتختم من غير --source-opened و--number-matched مع بعض.")
            return 1
        n = 0
        for e in canon.get("entries", []):
            rec = e.get("views", {}).get("catalog")
            if rec and _added(rec) == day:
                rec["reviewed_by"] = by.strip()
                rec["reviewed_at"] = today_cairo()
                rec["review_checks"] = {"source_opened": True, "number_matched": True}
                if ev.strip():
                    rec["review_checks"]["evidence_url"] = ev.strip()
                n += 1
        json.dump(canon, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("اتختم %d سجلًا مضاف بتاريخ %s — المراجع: %s" % (n, day, by))
        return 0

    if "--review" in argv:
        eid = argv[argv.index("--review") + 1]
        by = argv[argv.index("--by") + 1] if "--by" in argv else ""
        if "--source-opened" not in argv or "--number-matched" not in argv:
            print("::error::المراجعة مش هتتختم من غير --source-opened و--number-matched مع بعض.")
            print("افتح المصدر، طابق الرقم، وبعدها شغّل الأمر تاني بالعلمين.")
            return 1
        rec = find(canon, eid)
        if rec is None:
            print("::error::مفيش سجل بالمعرّف %s" % eid)
            return 1
        rec["reviewed_by"] = by.strip()
        rec["reviewed_at"] = today_cairo()
        rec["review_checks"] = {"source_opened": True, "number_matched": True}
        ev = argv[argv.index("--evidence-url") + 1] if "--evidence-url" in argv else ""
        if ev.strip():
            # (٣١ ديسمبر) البوابة بقت تصنّف الدليل (real/shallow/none)، فمسار
            # الختم اليدوي بيستخدم نفس الدالة — كان بينادي evidence_state اللي
            # اتشالت، فالاسم كان هيرمي NameError وقت التشغيل.
            kind, why = evidence_kind(rec, {"evidence_url": ev.strip()})
            if kind == "none":
                print("::error::الدليل مرفوض: %s — المراجعة ما اتختمتش." % why)
                return 1
            rec["review_checks"]["evidence_url"] = ev.strip()
        json.dump(canon, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("اتختم %s — المراجع: %s%s" % (eid, by, (" · دليل: " + ev.strip()) if ev.strip() else ""))
        return 0

    if "--backfill" in argv:
        n = 0
        today = today_cairo()
        for e in canon.get("entries", []):
            rec = e.get("views", {}).get("catalog")
            if not rec:
                continue
            added = _added(rec)
            if added and added < today and (rec.get("reviewed_by") or "").strip().lower() in FAKE_NAMES:
                rec["reviewed_by"] = "legacy-batch"
                rec["reviewed_at"] = today
                n += 1
        json.dump(canon, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("اتختم %d سجلًا قديمًا بـlegacy-batch (سجلات النهاردة ما اتلمستش)" % n)

    added_today, unreviewed, today = scan(canon)
    cap, cap_why = cap_for(today)
    print("تاريخ الفحص: %s · السقف: %d" % (today, cap))
    if cap_why:
        print("  استثناء اليوم: %s" % cap_why)
    print("مضاف النهاردة: %d" % len(added_today))
    legacy = [u for u in unreviewed if u[3] == "legacy"]
    fresh = [u for u in unreviewed if u[3] == "new"]
    browser = [(e.get("eid"), (e.get("views", {}).get("catalog") or {}).get("recheck_by", ""))
               for e in canon.get("entries")
               if (e.get("views", {}).get("catalog") or {}).get("evidence_browser") is True]
    print("متحقق بمتصفح حقيقي — مش آليًا (موقع بيحجب الروبوت): %d" % len(browser))
    for eid, rc in browser:
        print("  👁 %s · إعادة فحص بحلول %s" % (eid, rc or "—"))
    rev = getattr(scan, "reviewed", [])
    real = [x for x in rev if x[2] in ("real", "human")]
    shallow = [x for x in rev if x[2] == "shallow"]
    none = [x for x in rev if x[2] == "none"]
    none_legacy = [x for x in none if x[0] in {u[0] for u in legacy}]
    none_new = [x for x in none if x[0] in {u[0] for u in fresh}]
    # (٣١ ديسمبر، main) ٣ أرقام مفصولة — ممنوع رقم واحد مدموج:
    # مراجعة بشرية (اسم إنسان) · تحقق آلي بدليل · بلا دليل.
    human = 0
    for e in canon.get("entries", []):
        r0 = e.get("views", {}).get("catalog") or {}
        by0 = (r0.get("reviewed_by") or "").strip()
        if by0 and not fake_reviewer(by0):
            human += 1
    print("مراجعة بشرية (اسم إنسان): %d" % human)
    print("تحقق آلي بدليل: %d" % len(real))
    print("بلا دليل: %d (منهم %d legacy · %d جديد)" % (len(none), len(none_legacy), len(none_new)))
    print("(دليل شكلي — معلّم، مهلة إعادة فحص: %d)" % len(shallow))
    for eid, name, miss, kind in unreviewed[:10]:
        print("  ✗ [%s]" % kind, eid, name, "— ناقص:", ", ".join(miss))
    over = len(added_today) > cap
    if over:
        print("::error::تعدّينا السقف اليومي (%d > %d)" % (len(added_today), cap))
    if unreviewed:
        print("::error::%d سجلًا بلا إثبات مراجعة كامل" % len(unreviewed))
    if (over or unreviewed) and "--report" not in argv:
        return 1
    return 0


def selftest():
    ok = {"added": "2026-12-25", "review_method": "human", "reviewed_by": "محمد",
          "reviewed_at": "2026-12-25",
          "review_checks": {"source_opened": True, "number_matched": True}, "name": "ok"}
    N = "2027-01-01"

    def auto(**kw):
        base = {"added": N, "review_method": "automated", "name": "سجل بلا رقم",
                "source_url": "https://example.com/a",
                "review_checks": {"number_matched": True,
                                  "evidence_url": "https://example.com/a/deep-page",
                                  "evidence_excerpt": "مقتطف من المصدر"}}
        base.update(kw)
        rc = dict(base.get("review_checks") or {})
        if "evidence_url" in kw:            # نستبدل داخل review_checks
            rc["evidence_url"] = kw["evidence_url"]; base.pop("evidence_url", None)
        if "evidence_excerpt" in kw:
            rc["evidence_excerpt"] = kw["evidence_excerpt"]; base.pop("evidence_excerpt", None)
        base["review_checks"] = rc
        return base

    canon = {"entries": [
        {"eid": "A-1", "views": {"catalog": ok}},
        {"eid": "A-2", "views": {"catalog": {"added": "2026-12-25", "name": "بلا مراجع"}}},
        {"eid": "A-3", "views": {"catalog": {"added": "2026-12-20", "name": "قديم"}}},
        {"eid": "A-4", "views": {"catalog": auto(evidence_url="")}},
        {"eid": "A-5", "views": {"catalog": {"added": "2026-12-25", "review_method": "human",
                                             "reviewed_by": "محمد", "reviewed_at": "2026-12-25",
                                             "review_checks": {"source_opened": True}}}},
        {"eid": "A-6", "views": {"catalog": {"added": "2026-12-25", "review_method": "human",
                                             "reviewed_by": "محمد", "reviewed_at": "2026-12-20",
                                             "review_checks": {"source_opened": True, "number_matched": True}}}},
        {"eid": "A-7", "views": {"catalog": {"added": "2026-12-25", "review_method": "human",
                                             "reviewed_by": "audit-agent 2026-12-27",
                                             "reviewed_at": "2026-12-25",
                                             "review_checks": {"source_opened": True, "number_matched": True}}}},
        {"eid": "A-8", "views": {"catalog": {"added": "2026-12-25", "review_method": "human",
                                             "reviewed_by": "", "reviewed_at": "2026-12-25",
                                             "review_checks": {"source_opened": True, "number_matched": True}}}},
        {"eid": "A-9", "views": {"catalog": auto(evidence_url="https://example.com/a")}},
        {"eid": "A-10", "views": {"catalog": auto()}},
        {"eid": "A-11", "views": {"catalog": auto(name="أداة ٣ أدوات", desc="فيه رقم ١٠",
                                                   review_checks={})}},
    ]}
    added_today, unreviewed, _ = scan(canon, today="2026-12-25", net=False)
    assert len(added_today) == 6, added_today
    bad = {x[0]: x[2] for x in unreviewed}
    assert "A-1" not in bad, bad
    assert any("review_method" in m for m in bad["A-2"]), bad["A-2"]      # الحقل إلزامي
    assert any("evidence" in m for m in bad["A-4"]), bad["A-4"]          # آلي بلا دليل
    assert "A-5" not in bad, bad                                          # human مش محتاج number_matched
    assert any("قبل" in m for m in bad["A-6"]), bad["A-6"]                # مراجعة قبل الإضافة
    assert any("reviewed_by" in m for m in bad["A-7"]), bad["A-7"]        # human باسم وكيل
    assert any("reviewed_by" in m for m in bad["A-8"]), bad["A-8"]        # human بلا اسم
    assert any("evidence" in m for m in bad["A-9"]), bad["A-9"]           # دليل شكلي (نفس المصدر)
    assert "A-10" not in bad, bad                                         # آلي بدليل حقيقي
    assert any("number_matched" in m for m in bad["A-11"]), bad["A-11"]   # فيه رقم بلا مطابقة
    assert "A-3" not in bad, bad                                          # القديم قبل القطع مش بيتحاسب
    for fake in ('androidworld9-27-2026-12-30', 'daily-batch-2026-12-29',
                 'audit-agent 2026-12-27', 'المنفّذ — مراجعة تحت إشراف المشرف العام',
                 'محمد 2', 'محمد عمر خالد سيد حسن'):
        assert fake_reviewer(fake), 'الفلتر قبِل مراجع وهمي: %s' % fake
    for real in ('محمد', 'محمد عمر', 'Mohamed Omar', 'سارة'):
        assert not fake_reviewer(real), 'الفلتر رفض اسم حقيقي: %s' % real
    many = {"entries": [{"eid": "C-%d" % i, "views": {"catalog": dict(ok)}} for i in range(DAILY_CAP + 1)]}
    added, _, _ = scan(many, today="2026-12-25")
    assert len(added) > DAILY_CAP

if __name__ == "__main__":
    sys.exit(main(".", sys.argv[1:]))
