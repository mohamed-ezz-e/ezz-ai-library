#!/usr/bin/env python3
"""Generate data/stats.json - every number the site displays - from the canonical DB.

Inputs: data/canonical.json (the only source of data) plus the studies and laws
pages for the counts that live in their own HTML. No number is typed by hand.

Usage (repo root): python3 tools/build_stats.py
"""
import collections
import evidence_class
import json
import os
import re
import sys
from datetime import date, timedelta

CANON = 'data/canonical.json'


AR_DIGITS = "٠١٢٣٤٥٦٧٨٩"


def arabic(n):
    return "".join(AR_DIGITS[int(c)] if c.isdigit() else c for c in str(n))


def read(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


def articles(html, cls='rec src'):
    return len(re.findall(r'<article[^>]*class="%s"' % cls, html))



_AR_MONTHS = {'يناير': 1, 'فبراير': 2, 'مارس': 3, 'أبريل': 4, 'ابريل': 4, 'مايو': 5,
              'يونيو': 6, 'يوليو': 7, 'أغسطس': 8, 'اغسطس': 8, 'سبتمبر': 9,
              'أكتوبر': 10, 'اكتوبر': 10, 'نوفمبر': 11, 'ديسمبر': 12}
_TO_AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')


def _newest_check(values):
    """أحدث تاريخ فحص بين قيم نصية زي «27 ديسمبر 2026» — بلا اعتماد على الترتيب."""
    best, best_key = None, None
    for v in values:
        m = re.match(r'(\d{1,2})\s+(\S+)\s+(\d{4})', v or '')
        if not m:
            continue
        mon = _AR_MONTHS.get(m.group(2))
        if not mon:
            continue
        key = (int(m.group(3)), mon, int(m.group(1)))
        if best_key is None or key > best_key:
            best, best_key = v, key
    if best is None:
        return values[0] if values else ''
    return best.translate(_TO_AR)

def main(root):
    os.chdir(root)
    canon = json.load(open(CANON, encoding='utf-8'))
    entries = {e['eid']: e for e in canon['entries']}
    lib_v, cat_v = canon['views']['library'], canon['views']['catalog']
    lib_recs = [entries[e]['views']['library'] for e in lib_v['order']]
    cat_recs = [entries[e]['views']['catalog'] for e in cat_v['order']]

    # ---- canonical.counts must describe the records it sits next to ----
    # build_canonical.py writes this summary; a batch applied through add_batch.py
    # appends entries without touching it, so a stale summary can sit next to correct
    # data and get quoted as if it were the live number. Recompute it here, from the
    # file itself, and refuse to publish anything that disagrees with the cards.
    groups = collections.defaultdict(set)
    for e in canon['entries']:
        for u in e.get('links') or []:
            groups[u].add(e['eid'])
    counts = {
        "entries": len(canon['entries']),
        "library_records": len(lib_v['order']),
        "catalog_records": len(cat_v['order']),
        "matched_exact": sum(1 for e in canon['entries'] if e.get('match') == 'exact'),
        "matched_by_name": sum(1 for e in canon['entries'] if e.get('match') == 'name'),
        "library_only": sum(1 for e in canon['entries'] if e.get('match') == 'none'),
        "shared_link_groups": sum(1 for v in groups.values() if len(v) > 1),
    }
    if counts['entries'] != counts['catalog_records'] + counts['library_only']:
        sys.exit('ERROR: canonical entries (%d) != catalog records (%d) + library-only (%d)'
                 % (counts['entries'], counts['catalog_records'], counts['library_only']))
    if len(cat_recs) != counts['catalog_records'] or len(lib_recs) != counts['library_records']:
        sys.exit('ERROR: card lists disagree with the counts: catalog %d/%d, library %d/%d'
                 % (len(cat_recs), counts['catalog_records'], len(lib_recs), counts['library_records']))
    if canon.get('counts') != counts:
        old = canon.get('counts') or {}
        canon['counts'] = counts
        with open(CANON, 'w', encoding='utf-8') as f:
            json.dump(canon, f, ensure_ascii=False, indent=1)
        print('canonical.counts refreshed: entries %s -> %s, catalog %s -> %s, library %s -> %s'
              % (old.get('entries'), counts['entries'], old.get('catalog_records'),
                 counts['catalog_records'], old.get('library_records'), counts['library_records']))

    out = {
        "version": 2,
        "as_of": None,
        "note_ar": ("مصدر واحد لكل الأرقام المعروضة في الموقع. بيتولّد من "
                    "data/canonical.json آليًا، وممنوع تعديله باليد."),
        "sources": {"canonical": CANON, "studies": "studies/*.html",
                    "laws": "laws/index.html (مشتق، ملك وكيل القانون)"},
    }

    # ---------- library view ----------
    subs = sum(len(s.get('subs') or []) for s in lib_v['sections'])
    # free share is computed from the records themselves, never written by hand
    def _freeish(e):
        cv = e['views'].get('catalog')
        if cv and cv.get('cost'):
            return cv['cost'] in ('free', 'free_partial')
        f = (e['views']['library'].get('f') or '')
        return any(k in f for k in ('مجان', 'مفتوح', 'free', 'Free'))
    lib_entries = [e for e in canon['entries'] if 'library' in e['views']]
    lib_free = sum(1 for e in lib_entries if _freeish(e))
    lib_paid = sum(1 for e in lib_entries
                   if ((e['views'].get('catalog') or {}).get('cost') == 'paid'))
    lib_unknown = sum(1 for e in lib_entries
                      if ((e['views'].get('catalog') or {}).get('cost') == 'unknown'))
    arn = lambda n: ''.join('٠١٢٣٤٥٦٧٨٩'[int(ch)] for ch in str(n))
    out['library'] = {
        "resources": len(lib_recs),
        "sections": len(lib_v['sections']),
        "subcategories": subs,
        "free_count": lib_free,
        "paid_count": lib_paid,
        "unknown_cost_count": lib_unknown,
        # integer percent, floored unless the share is exactly 100: a paid card must never read as 100%
        "free_share": (100 if lib_entries and lib_free == len(lib_entries)
                       else int(100.0 * lib_free / len(lib_entries)) if lib_entries else 0),
        "free_basis_ar": ("%s من %s موردًا في المكتبة الرئيسية مجانية الاستخدام أو فيها خطة مجانية؛ "
                          "و%s مدفوع و%s غير محدد التكلفة. النسبة محسوبة من تصنيف التكلفة على البطاقات نفسها."
                          % (arn(lib_free), arn(len(lib_entries)), arn(lib_paid), arn(lib_unknown))),
        "scope_ar": ("المكتبة الرئيسية: أدوات ومراجع مجانية في %s مكتبة متخصصة" % arn(len(lib_v['sections']))),
        "updated": lib_v['meta'].get('updated'),
    }

    # ---------- sections shown in the UI = the cards the home page actually renders ----------
    try:
        home = read('index.html')
        out['library']['ui_sections'] = len(re.findall(r'<a class="scard"', home))
        out['library']['ui_sections_source'] = 'index.html (بطاقات الأقسام المرسومة)'
    except FileNotFoundError:
        pass

    # ---------- catalog view ----------
    # حالة الرابط بتتحسب على السجلات اللي ليها رابط خارجي بس (url يبدأ بـhttp).
    # سجل رابطه داخلي (‎/law/...) أو بلا رابط مالوش رابط خارجي يتفحص، فمش داخل في
    # مقام «الروابط السليمة» ولا في «يحتاج مراجعة».
    def is_external(r):
        return (r.get('url') or '').strip().lower().startswith('http')
    url_recs = [r for r in cat_recs if is_external(r)]
    link = collections.Counter(r.get('status3') for r in url_recs)
    # الشارات على صفحات الأقسام بتتحسب على كل السجلات (سجل بلا رابط خارجي ممكن يكون
    # نصّه لسه مش منشور، فبياخد شارة «قيد المراجعة» برضه).
    link_all = collections.Counter(r.get('status3') for r in cat_recs)
    no_url = collections.Counter(r.get('status3') for r in cat_recs if not is_external(r))
    cost = collections.Counter(r.get('cost') for r in cat_recs)
    # التصنيف المشتق من الدليل (cost_class) منفصل عن الحقل الخام (cost).
    cost_class = collections.Counter(str(r.get('cost_class') or 'unknown') for r in cat_recs)
    tiers = collections.Counter(r.get('tier') for r in cat_recs)
    _ev = evidence_class.counts(cat_recs)
    # (٢ يناير ٢٠٢٧، main — مراجعة مجلس الذكاء الاصطناعي) ٥٥ سجل بلا حقل cost_class
    # خالص، والعدّاد بيحسبهم 'unknown' مع اللي متصنّفين unknown صريح. بنفصلهم عشان
    # السطر اللي بيشرح الفرق يقول الحقيقة من غير ما يخترع فئة سادسة.
    _cc_blank = sum(1 for r in cat_recs if not str(r.get('cost_class') or '').strip())
    _cc_explicit_unknown = cost_class.get('unknown', 0) - _cc_blank
    # (٢ يناير ٢٠٢٧، main) قرار محمد: كتب وزارة التربية والتعليم تفضل في المكتبة
    # بلافتة حقوق، لكنها **مش مصدر حر** — ممنوع تتحسب في أي عدّاد للمجاني.
    _fd = sum(1 for r in cat_recs
               if (r.get('cost_class') or '') in ('free', 'free_partial')
               and r.get('license_state') != 'rights_reserved')
    st = collections.Counter(s.get('status') for s in cat_v['sections'])
    m = cat_v['meta']
    out['catalog'] = {
        "records": len(cat_recs),
        "sections": len(cat_v['sections']),
        "sections_live": st.get('live', 0),
        "sections_partial": st.get('partial', 0),
        "sections_with_records": len({r.get('sec') for r in cat_recs}),
        # (٣١ ديسمبر، main) «متحقق» = real بس (تصنيف الدليل)، والتير legacy
        # بيتحفظ في مفتاح منفصل عشان محدش يجمعه بالغلط.
        "verified": _ev['real'],
        "shallow": _ev['shallow'],
        "no_evidence": _ev['no-evidence'],
        # (٢ يناير ٢٠٢٧، main) عدّاد منفصل عشان «دليل كامل» مايتجمّعش مع «دليل ضعيف»:
        # full_evidence = فيه مقتطف وevidence_weak مش True · weak_evidence = عليه وسم ضعف.
        "full_evidence": sum(1 for r in cat_recs
                             if str(r.get('evidence_excerpt') or '').strip()
                             and not r.get('evidence_weak')),
        # التقسيم لازم يقفل على عدد السجلات: فيه ١٩ سجل عليهم وسم ضعف من غير
        # مقتطف أصلاً (حالة أرشيف)، فبيتعدّوا في no_evidence ومش هنا.
        "weak_evidence": sum(1 for r in cat_recs
                             if str(r.get('evidence_excerpt') or '').strip()
                             and r.get('evidence_weak')),
        "weak_flagged_total": sum(1 for r in cat_recs if r.get('evidence_weak')),
        "checked": tiers.get('checked', 0),
        "pending_links": m.get('pending_links'),
        "link_works": link.get('works', 0),
        "link_review": link.get('review', 0),
        "link_recheck": link.get('recheck', 0),
        "link_manual": link.get('manual', 0),
        "link_down": link.get('down', 0),
        "links_measured": len(url_recs),
        "links_ok": link.get('works', 0),
        "links_cert": link.get('cert', 0),
        "links_recheck": link.get('recheck', 0),
        "links_manual": link.get('manual', 0),
        "links_down": link.get('down', 0),
        "link_ok_ratio": (int(100.0 * link.get('works', 0) / len(url_recs)) if url_recs else 0),
        "link_no_url": len(cat_recs) - len(url_recs),
        # الـ٣٥ اللي بلا رابط خارجي مش «حالة مجهولة» — حالتهم معروفة
        # (works/review) لكن مفيش رابط خارجي يتفحص. بنفصلهم بنوعهم عشان
        # الجمع يقفل: works + review + recheck + down + no_url = records.
        "link_no_url_works": no_url.get('works', 0),
        "link_no_url_review": no_url.get('review', 0),
        # بادج البطاقة على كل السجلات، وlink_* على اللي ليه رابط خارجي — نفس
        # الحقل (status3) ومساحة مختلفة، والفرق مكتوب صريح عشان محدش يجمعهم.
        "review_badges": link_all.get('review', 0),
        "review_badges_basis": "كل السجلات (%d) — بادج على البطاقة" % len(cat_recs),
        "link_review_basis": "السجلات اللي ليها رابط خارجي (%d) — نتيجة فحص" % len(url_recs),
        "recheck_badges": link_all.get('recheck', 0),
        "manual_badges": link_all.get('manual', 0),
        "down_badges": link_all.get('down', 0),
        "link_basis": ("الروابط الخارجية بس: %d سجل من %d رابطهم يبدأ بـhttp؛ و%d سجل رابطه داخلي أو بلا رابط، "
                       "فمش داخلين في أي نسبة روابط. "
                       "link_* = على السجلات اللي ليها رابط خارجي · *_badges = على كل السجلات."
                       % (len(url_recs), len(cat_recs), len(cat_recs) - len(url_recs))),
        # (٢ يناير ٢٠٢٧، main) «verified» كان بيبان بمعنيين: تصنيف الدليل (catalog.verified)
        # وحالة الرابط (حقل tier). اللابل اللي الزائر بيشوفه من tier هو «رابط شغال»،
        # لكن الاسم في الداتا كان واحد — فالسطرين دول بيفصلوا المعنيين صريح.
        "verified_meaning_ar": ("«متحقق» في stats = تصنيف الدليل real بس: مقتطف غير فاضي + رابط أعمق "
                               "من جذر النطاق + الأرقام متطابقة. مش حالة الرابط، ومش حقل tier."),
        "link_tier_verified": tiers.get('link-ok', 0),
        "link_tier_basis_ar": ("حقل tier في السجل = حالة الرابط (شغال/متحقق آليًا) — مقياس تاني خالص، "
                               "وممنوع يتجمع مع verified. اللي بيظهر للزائر منه لابل «رابط شغال»."),
        "review_math_ar": ("link_review (%d) بيتعدّ على السجلات اللي ليها رابط خارجي (%d) · review_badges (%d) "
                           "بيتعدّ على كل السجلات (%d). الفرق %d سجل بلا رابط خارجي حالته review، "
                           "فمجموعهم %d — مش تناقض."
                           % (link.get('review', 0), len(url_recs), link_all.get('review', 0), len(cat_recs),
                              link_all.get('review', 0) - link.get('review', 0), link_all.get('review', 0))),
        # (٢ يناير ٢٠٢٧، main) الإكسل اتصلّح: اللي مجانيته مش موثّقة مابقاش
        # «مجاني» — بقى «غير مقيس». القاعدة الوحيدة الباقية:
        #   مجاني بنص موثّق = cost_class في {free, free_partial}  (٣٧٣ من ١٥٧١)
        #   غير مقيس        = الباقي كله                            (١١٩٨)
        # نسبة المجاني = الموثّق ÷ كل السجلات. ممنوع أي نسبة تفترض إن
        # «غير المحدد» مجاني — ده اللي كان بيطلّع ١٠٠٪.
        "free_documented": _fd,
        "cost_unmeasured": len(cat_recs) - _fd,
        "free_share": (int(1000.0 * _fd / len(cat_recs)) / 10.0 if cat_recs else 0),
        "free_share_basis": ("نسبة المجاني = المجاني بنص موثّق ÷ كل السجلات. "
                             "«مجاني بنص موثّق» = تصنيف التكلفة free أو free_partial بس. "
                             "أي سجل مجانيته مش موثّقة بيتحسب «غير مقيس» ومش داخل النسبة."),
        "cost_free": cost.get('free', 0),
        "cost_free_partial": cost.get('free_partial', 0),
        "cost_paid": cost.get('paid', 0),
        "cost_conditional": cost.get('conditional', 0),
        "cost_unknown": cost.get('unknown', 0),
        "cost_class_unknown": cost_class.get('unknown', 0),
        "cost_raw_unknown": cost.get('unknown', 0),
        "cost_class_note_ar": ("cost_class_unknown عدّاد مش فئة سادسة: %d سجل متصنّف unknown صريح + "
                               "%d سجل بلا تصنيف = %d. الفئات بتتعدّ من الحقل الخام cost، "
                               "ومجموعها = كل السجلات (%d). ممنوع جمع العدّاد مع الفئات."
                               % (_cc_explicit_unknown, _cc_blank, cost_class.get('unknown', 0), len(cat_recs))),
        # الرقم بيتحسب من الأقسام نفسها: كان مكتوب بالإيد «٢٦ قسمًا»، وأول ما
        # اتضاف قسم «بيانات مفتوحة» بقى الـscope في `stats.json` بيكدب، والكابشن
        # المولّد منه بيكدب معاه (بوابة الكابشنات مسكتها ٣١ ديسمبر).
        "scope_ar": "الفهرس الشامل: تعليم وتدريب ومنح ووظائف وقانون واستثمار في %s قسمًا" % arabic(len(cat_v["sections"])),
        "built": m.get('built'),
        "daily": m.get('daily'),
    }


    # ---------- literature library (/lit/): counted from the records themselves ----------
    lit_recs = [r for r in cat_recs if r.get('lit')]
    if lit_recs:
        rc = collections.Counter(r.get('rights_code') for r in lit_recs)
        last = max((r.get('review') or r.get('checked') or '') for r in lit_recs)
        months_ar = ['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر']
        yy, mo, dd = last.split('-')
        out['lit'] = {
            "resources": len(lit_recs),
            "sections": len(next(s for s in lib_v['sections'] if s.get('id') == 'lit').get('subs') or []),
            "sections_with_records": len({r.get('lit') for r in lit_recs}),
            "countries": len({r.get('country') for r in lit_recs if r.get('country')}),
            "languages": len({r.get('lang') for r in lit_recs if r.get('lang')}),
            "rights": {k: rc.get(k, 0) for k in ('pd', 'cc', 'licensed', 'read-only')},
            "downloadable": sum(1 for r in lit_recs if r.get('download') == 'source'),
            "last_check": last,
            "last_check_ar": arn(int(dd)) + ' ' + months_ar[int(mo) - 1] + ' ' + arn(yy),
            "scope_ar": "مكتبة الأدب والفكر والثقافة والإبداع: أعمال ومصادر أدبية وثقافية بلغات العالم",
        }

    # ---------- latest check date across the catalog ----------
    checked = sorted(r.get('checked') for r in cat_recs if r.get('checked'))
    if checked:
        months = ['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر']
        y, mo, d = checked[-1].split('-')
        ar = str(int(d)).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')) + ' ' + months[int(mo) - 1] + ' ' + \
             y.translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))
        out['catalog']['last_check'] = checked[-1]
        out['catalog']['last_check_ar'] = ar

    # ---------- reconciliation between the two views ----------
    def norm(u):
        u = (u or '').strip().lower()
        u = re.sub(r'^https?://', '', u)
        u = re.sub(r'^www\.', '', u)
        u = u.split('#')[0]
        u = re.sub(r'/+$', '', u)
        return re.sub(r'^([^/?]+)\?.*$', r'\1', u)

    exact = sum(1 for e in canon['entries'] if e['match'] == 'exact' and 'library' in e['views'])
    byname = [e for e in canon['entries'] if e['match'] == 'name']
    lib_only = sum(1 for e in canon['entries'] if e['match'] == 'none')
    lib_links = {norm(r.get('u')) for r in lib_recs if r.get('u')}
    cat_links = {norm(r.get('url')) for r in cat_recs if r.get('url')}
    # الجمع لازم يقفل: كل سجل إما له رابط خارجي (وحالته واحدة من أربع) أو بلا
    # رابط خارجي. لو ماقفلش، رقمين هيتناقضوا على الصفحة ومحدش هيعرف ليه.
    _c = out['catalog']
    _sum = (_c['link_works'] + _c['link_review'] + _c['link_recheck']
            + _c['link_manual'] + _c['link_down'] + _c['link_no_url'])
    if _sum != _c['records']:
        sys.exit('ERROR: link buckets do not close: %d + %d + %d + %d + %d + %d = %d, records = %d'
                 % (_c['link_works'], _c['link_review'], _c['link_recheck'],
                    _c['link_manual'], _c['link_down'], _c['link_no_url'], _sum, _c['records']))

    out['reconcile'] = {
        "library_resources": len(lib_recs),
        "catalog_records": len(cat_recs),
        "catalog_distinct_links": len(cat_links),
        "exact_link_matches": exact,
        "matched_by_name_only": len(byname),
        "matched_by_name_names": [(e['views']['library'].get('n') or '').strip() for e in byname],
        "library_only": lib_only,
        "catalog_only": len(cat_links - lib_links),
        "catalog_only_entries": sum(1 for e in canon['entries'] if 'library' not in e['views']),
        "shared_link_groups": canon['counts'].get('shared_link_groups', 0),
        "note_ar": ("المكتبة الرئيسية والفهرس مش رقمين متضاربين: كل مورد في المكتبة الرئيسية "
                    "موجود في الفهرس، والفهرس بيزيد عليه مصادر التعليم والمنح والوظائف والقانون. "
                    "المطابقة بتجمّع للعرض بس — مفيش سجل بيتحذف."),
        "method": ("مقارنة الروابط بعد توحيد http/https وwww والشرطة الأخيرة؛ عند اختلاف الرابط "
                   "بنطابق بالاسم الرسمي ونعلّم إن المطابقة بالاسم؛ والتجميع للعرض فقط."),
    }

    # ---------- pulse (7-day window from record dates) ----------
    added = [r.get('added') for r in cat_recs if r.get('added')]
    if added:
        end = max(added)
        start = (date.fromisoformat(end) - timedelta(days=6)).isoformat()
        out['pulse'] = {
            "window_start": start, "window_end": end,
            "added_7d": sum(1 for a in added if start <= a <= end),
            "note_ar": "حالة الروابط ونشاط الإضافة في نافذة ٧ أيام، محسوبة من سجلات الفهرس نفسها",
        }

    # ---------- studies (counted from the pages that list them) ----------
    field_pages = ['business', 'entrepreneurship', 'ai', 'automation', 'security']
    field_sources = sum(articles(read('studies/%s.html' % s)) for s in field_pages)
    idx, tools_html = read('studies/index.html'), read('studies/tools.html')
    tools = articles(tools_html)
    out['studies'] = {
        "sources": field_sources + tools + articles(idx),
        "field_sources": field_sources,
        "tools": tools,
        "prompts": articles(read('studies/prompts.html'), 'prompt'),
        "fields": len(field_pages),
        "index_sources": articles(idx),
        "scope_ar": "مكتبة الدراسات: كتب ورسائل ومجلات وأدوات بحث",
    }

    # ---------- laws (read only, owned by the law agent) ----------
    # الصفحة اتغيّر شكل هيروها في توحيد الشل (#491/#493) من
    #   <div class="stat"><div><b>N</b><span>..
    # لـ  <div class="stat"><b>N</b><span>..
    # والريجيكس القديم بقى مابيطابقش، فالأرقام كانت بتسقط بصمت ويطلع الإجمالي ناقص ٧٠.
    # بقى بيقرا أي <div class="stat"><b>N</b> أياً كان الشكل الداخلي، وبيشيل الفواصل.
    prev_stats_path = 'data/stats.json'
    prev_stats = {}
    try:
        prev_stats = json.load(open(prev_stats_path, encoding='utf-8'))
    except (FileNotFoundError, ValueError):
        prev_stats = {}
    try:
        lh = read('laws/index.html')
        # الأرقام جوه بلوك laws-stat (٧١ نص · ٥٢٢٣ مادة · ٥١ رابط) — الشكل
        # اتغيّر في نسخة ٦٦ (div.stat واحد فيه تلات div)، فبنقرا البلوك نفسه.
        block = lh
        m = re.search(r'<!--laws-stat:start-->(.*?)<!--laws-stat:end-->', lh, re.S)
        if m:
            block = m.group(1)
        # (٢ يناير ٢٠٢٧) باتش laws بقى بيحط data-num على <b>، فالوسم مش
        # `<b>` بالحرف — من غير التعديل ده الرقم مكانش بيتقرأ وstats.laws
        # بقى None وبوابة الكانونيكال فشلت.
        nums = [int(n.replace(',', '')) for n in re.findall(r'<b[^>]*>([\d,٠-٩]+)</b>', block)]
        if len(nums) >= 2:
            # official_links مكانه الصفحة قبل كده؛ لو مش معروض فيها بنحافظ على آخر رقم
            # متحقق (مش بنخترع صفر ولا رقم جديد) - والمصدر القانوني بيملك الرقم ده.
            prev_official = ((prev_stats.get('laws') or {}).get('official_links'))
            official = nums[2] if len(nums) >= 3 else (prev_official if prev_official is not None else 0)
            out['laws'] = {"texts": nums[0], "articles": nums[1],
                           "official_links": official,
                           "scope_ar": "مكتبة القوانين: نصوص ولوائح وقرارات",
                           "derived_from": "laws/index.html"}
    except FileNotFoundError:
        pass

    # ---------- library_checks: تواريخ آخر فحص، مصدرها data/library_shell.json ----------
    # قبل كده كانت بتتحقن في stats.json من برّه المولّد، فالحارس
    # «stats.json reproducible from canonical» كان بيفشل على main.
    try:
        shell = json.load(open('data/library_shell.json', encoding='utf-8'))
        checks = {}
        for lib in shell.get('libraries') or []:
            note = (lib.get('note') or '').strip()
            m = re.match(r'^آخر فحص(?: للروابط)?:\s*(.+)$', note)
            if not m:
                continue
            path = lib.get('path') or ''
            # (٣٠ ديسمبر ٢٠٢٦) صفحة مكتبة بقت مجلد (lit/index.html): المفتاح
            # اسم المجلد، وإلا بتروح على 'core' وسطر التاريخ في الهيرو بيطلع
            # «undefined» لأن library_checks.lit مش موجود.
            if '/' not in path and path.endswith('.html'):
                _dir = path[:-5]
                if os.path.isdir(_dir):
                    path = _dir + '/index.html'
            slug = 'core' if '/' not in path else path.split('/')[0]
            # أرقام عربية: «27 ديسمبر 2026» كانت تظهر «2026 ديسمبر 27» في الـbidi
            _d = m.group(1).strip()
            # (٣٠ ديسمبر ٢٠٢٦) `setdefault` كان بيخلّي **أول مكتبة** تكسب، فالقيمة
            # كانت دالة على ترتيب الوصول مش على الداتا. بنجمع كل القيم لكل slug
            # وبعدين ناخد الأحدث — دالة على مجموعة محددة، ومستقلة عن الترتيب.
            checks.setdefault(slug, []).append(_d)
        if checks:
            out['library_checks'] = {k: _newest_check(v) for k, v in checks.items()}
            out['library_checks']['note_ar'] = 'تاريخ آخر فحص للروابط، بصيغة موحّدة (أرقام عربية).'
    except FileNotFoundError:
        pass

    # ---------- the fifteen libraries ----------
    # Eleven come from the canonical library view; four live in their own data files
    # and used to be presented as "sections". Their own records are counted here so
    # the totals cover all fifteen - nothing is typed by hand.
    isl = json.load(open('data/islamic_sources.json', encoding='utf-8'))
    isl_res = isl['totals']['verified']
    isl_subs = len(isl['subsections'])
    life = json.load(open('data/life_services.json', encoding='utf-8'))
    life_res = len(life.get('services') or [])
    life_subs = len(life.get('subsections') or [])
    laws_res = (out.get('laws') or {}).get('texts', 0)
    opps_res = 0
    opps_kinds = set()
    import glob
    for f in sorted(glob.glob('opps/assets/data/opps-*.json')):
        d = json.load(open(f, encoding='utf-8'))
        for o in d.get('opportunities') or []:
            opps_res += 1
            if o.get('kind'):
                opps_kinds.add(o['kind'])
    out['libraries'] = {
        "count": len(lib_v['sections']) + 4,
        "resources": len(lib_recs) + isl_res + life_res + laws_res + opps_res,
        "subcategories": subs + isl_subs + life_subs,
        "note_ar": ("%s مكتبة: %s مكتبة من الفهرس الشامل + المكتبة الإسلامية ودليل الخدمات "
                    "اليومية والمكتبة القانونية وبوابة الفرص، وكل واحدة بعدد سجلاتها الموثقة."
                    % (arn(len(lib_v['sections']) + 4), arn(len(lib_v['sections'])))),
        "breakdown": [
            {"id": "core", "name_ar": "المكتبات الأساسية", "libraries": len(lib_v['sections']),
             "resources": len(lib_recs), "subcategories": subs, "source": CANON},
            {"id": "islamic", "name_ar": "المكتبة الإسلامية", "libraries": 1,
             "resources": isl_res, "subcategories": isl_subs, "source": "data/islamic_sources.json"},
            {"id": "life", "name_ar": "دليل الخدمات اليومية", "libraries": 1,
             "resources": life_res, "subcategories": life_subs, "source": "data/life_services.json"},
            {"id": "laws", "name_ar": "المكتبة القانونية", "libraries": 1,
             "resources": laws_res, "subcategories": 0, "source": "laws/index.html"},
            {"id": "opps", "name_ar": "بوابة الفرص", "libraries": 1,
             "resources": opps_res, "subcategories": 0,
             "kinds": sorted(opps_kinds), "source": "opps/assets/data/opps-*.json"},
        ],
        "method": ("كل رقم بيتحسب من ملف بيانات المكتبة نفسها: المكتبات الأساسية من "
                   "data/canonical.json، الإسلامية من data/islamic_sources.json، الخدمات من "
                   "data/life_services.json، القانونية من عدّ نصوص laws/index.html، والفرص من "
                   "opps/assets/data/opps-*.json. التصنيفات الفرعية بتُعدّ للمكتبات اللي بتعرّف "
                   "تصنيفات فرعية في بياناتها."),
    }

    # ---------- education paths (/catalog/paths/): the pages that actually exist ----------
    paths_dir = 'catalog/paths'
    paths_pages = sorted(p[:-5] for p in (os.listdir(paths_dir) if os.path.isdir(paths_dir) else [])
                         if p.endswith('.html') and p != 'index.html')
    out['edu'] = {"paths": len(paths_pages), "list": paths_pages, "source": "catalog/paths/*"}

    # ---------- counters that say how much is measured, not what the answer is ----------
    # (٣١ ديسمبر ٢٠٢٦) العدّاد كان بيقرا card_required — وده unknown في كل الـ١٣٧٦
    # سجل، فالرقم كان دايمًا صفر مقيس. المصدر الصح للشارة هو signup_required.
    # (٣١ ديسمبر ٢٠٢٦) المفاتيح كانت اسمها no_signup_* وهي بتقيس card_required —
    # تسمية غلط بتخلي «unknown» تتقرا كأنها «التسجيل غير معروف». بقى فيه مجموعتين
    # باسم صريح: card_required_* (البطاقة البنكية) وsignup_required_* (التسجيل).
    card = collections.Counter(str(r.get('card_required') or 'unknown') for r in cat_recs)
    signup = collections.Counter(
        'yes' if r.get('signup_required') is True else
        'no' if r.get('signup_required') is False else 'unknown'
        for r in cat_recs)
    lic = collections.Counter(str(r.get('license') or 'unrecorded') for r in cat_recs)
    # الترخيص «واضح» لو مكتوب على السجل أو منصوص عليه على صفحة المصدر نفسها
    # (external-link = الترخيص مذكور عند الجهة، مش ناقص). الناقص هو unrecorded/الفاضي بس.
    LIC_MISSING = ('unrecorded', '')
    lic_missing = sum(1 for r in url_recs if str(r.get('license') or 'unrecorded') in LIC_MISSING)
    lic_present = len(url_recs) - lic_missing
    out['catalog'].update({
        # بطاقة مطلوبة؟ free_terms.py بيمنع التخمين، فالـunknown هو الغالب — الرقم بيقيس التغطية.
        "card_required_no": card.get('no', 0),
        "card_required_yes": card.get('yes', 0),
        "card_required_measured": card.get('no', 0) + card.get('yes', 0),
        "card_required_unknown": card.get('unknown', 0),
        "signup_required_no": signup.get('no', 0),
        "signup_required_yes": signup.get('yes', 0),
        "signup_required_measured": signup.get('no', 0) + signup.get('yes', 0),
        "signup_required_unknown": signup.get('unknown', 0),
        # الترخيص: المسجّل فعليًا بس، والمقام هو السجلات اللي ليها رابط خارجي.
        "license_present": lic_present,
        "license_present_unclassified": lic.get('license-present-unclassified', 0),
        "license_unrecorded": lic.get('unrecorded', 0),
        "license_external_only": lic.get('external-link', 0),
        "license_missing": lic_missing,
        "license_basis": ("نسبة الترخيص بتتحسب على السجلات اللي ليها رابط خارجي (%d): %d ترخيصها واضح "
                          "(مكتوب على السجل أو منصوص عليه عند الجهة) و%d ناقص." % (len(url_recs), lic_present, lic_missing)),
        # (٢ يناير ٢٠٢٧، main) الرقم ٩٩٪ كان مضلّل: أغلب اللي اتعدّ «عنده إشارة
        # ترخيص» إشارته external-link — يعني إحنا ماقريناش نص ترخيصه. الرقم
        # بقى بيتباع بالحقيقة جنبه، وممنوع يتنشر لوحده.
        "license_ratio": (int(100.0 * lic_present / len(url_recs)) if url_recs else 0),
        "license_ratio_reading": ("إشارة ترخيص موجودة على %d سجل — منها %d لم يُقرأ نصها "
                                  "(external-link). المسمّى فعليًا: %d."
                                  % (lic_present, lic.get('external-link', 0),
                                     lic_present - lic.get('external-link', 0))),
        "license_ratio_publishable": False,
    })

    # as_of = تاريخ آخر تغيير فعلي في بيانات الموقع (قرار main ٢٩ ديسمبر).
    # قبل كده كان = أحدث تاريخ فحص، فبعد ما الأرقام تتغير (٧٨٧→٧٩٠ موردًا،
    # ١٣٣٤→١٣٤٢ سجلًا) و«آخر فحص» يفضل ٢٨ ديسمبر، الصفحة تقول للزائر
    # «آخر تحديث ٢٨ ديسمبر» والنهاردة ٢٩ — نفس عيب /islamic بالظبط: تاريخ
    # مكتوب مش متحسوب. المصدر بقى كوميت البيانات نفسه (git) + علامات الداتا،
    # والأحدث بيفوز. لو الـcheckout بلا تاريخ (shallow) بنرجع لعلامات الداتا.
    # (٣١ ديسمبر ٢٠٢٦) شيلنا قراءة تاريخ آخر كوميت من git: نفس البيانات كانت
    # بتطلع as_of مختلف حسب عمق النسخة (shallow في Actions / كامل محليًا) وحسب
    # توقيت الكوميت، فبوابة «stats.json reproducible» كانت بتفشل أو تنجح حسب
    # البيئة. as_of بقى من البيانات نفسها بس: أحدث تاريخ في مصادرها.
    # (٣١ ديسمبر ٢٠٢٦) main: «as_of يتحسب من أحدث checked/added في البيانات نفسها».
    # كان بياخد library.updated (تاريخ في meta) — فبعد ما سجلات نزلت النهاردة
    # (BOOK-136/137) الصفحة فضلت تقول ٣٠ ديسمبر. دلوقتي بنقرا كل السجلات.
    ISO = re.compile(r'^20\d\d-\d\d-\d\d$')
    dates = []
    for rec in list(lib_recs) + list(cat_recs):
        for k in ('checked', 'added', 'last_checked'):
            v = rec.get(k)
            if isinstance(v, str) and ISO.match(v):
                dates.append(v)
    for extra in (out['library'].get('updated'), out['catalog'].get('built')):
        if isinstance(extra, str) and ISO.match(extra):
            dates.append(extra)
    out['as_of'] = max(dates) if dates else None
    # (١ يناير ٢٠٢٧، main) library.updated كان تاريخ مكتوب في meta الملف
    # (2026-12-28) بينما as_of محسوب من أحدث checked — فالصفحة كانت بتقول
    # تاريخين مختلفين لنفس المكتبة. بقى مشتق من نفس المصدر.
    if out['as_of']:
        out['library']['updated'] = out['as_of']

    # (٢ يناير ٢٠٢٧، main) اتجاه واحد للأرقام: record_scores.json ← stats.json ←
    # numbers.html. قبل كده numbers.html كان بيقرا record_scores مباشرة وstats.json
    # مفيهوش قسم تقييم، فأي تغيير في التقييم كان بيخلّي الصفحة والبوابة يتعارضوا.
    scores_src = 'data/record_scores.json'
    if os.path.exists(scores_src):
        with open(scores_src, encoding='utf-8') as fh:
            sd = json.load(fh)
        measured = set()
        for r in sd.get('rows', []):
            measured.update(r.get('measured') or [])
        out['scores'] = {
            'source': scores_src,
            'as_of': sd.get('as_of'),
            'records': sd.get('records'),
            'scored': sd.get('scored'),
            'unscored': sd.get('unscored'),
            'bands': sd.get('bands', {}),
            'max_possible_measured': sd.get('max_possible_measured'),
            'criteria': [{'key': c['key'], 'name': c['name'],
                          'weight': c['weight'],
                          'measured': c['key'] in measured}
                         for c in sd.get('criteria', [])],
        }

    with open('data/stats.json', 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(json.dumps({k: out[k] for k in ('library', 'catalog', 'reconcile', 'pulse', 'edu')},
                     ensure_ascii=False)[:600])


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.')
