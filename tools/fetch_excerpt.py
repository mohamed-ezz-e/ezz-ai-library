#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مقتطف دليل من المصدر نفسه — للسجلات اللي معهاش `evidence_excerpt`.

  python3 tools/fetch_excerpt.py . --limit 250           # دفعة
  python3 tools/fetch_excerpt.py . --limit 10 --dry-run  # معاينة
  python3 tools/fetch_excerpt.py . --report              # تغطية بس

بياخد السجل اللي ليه رابط http ومفيهوش مقتطف، بيفتح الصفحة، وبياخد:
  <title> + أول وصف/فقرة حقيقية من الصفحة (مش من هيدر ولا منيو).
بيكتب: evidence_excerpt · evidence_url (الرابط النهائي بعد التحويل) ·
        evidence_checked (تاريخ المحاولة) · evidence_by = fetch-script.

قواعد ثابتة:
  • مفيش reviewed_by ولا number_matched — السكربت مش مراجع، والعدّاد «real»
    مايتحركش بيه إلا لو الرابط النهائي أعمق من رابط السجل (وده صحيح فعلًا).
  • النص بيتاخد من الصفحة زي ما هو، ومفيش صياغة ولا تكميل.
  • الصفحة اللي مش راجعة نص مقروء مايتكتبلهاش مقتطف — المحاولة بس.
"""
import datetime
import io
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

UA = 'Mozilla/5.0 (compatible; ezz-library-evidence/1.0; +https://ezz-library.pages.dev)'
TAG = re.compile(r'<(script|style|noscript|svg)[^>]*>.*?</\1>', re.S | re.I)
TITLE = re.compile(r'<title[^>]*>(.*?)</title>', re.S | re.I)
META = re.compile(r'<meta[^>]+(?:name|property)=["\'](?:description|og:description)["\'][^>]*content=["\'](.*?)["\']', re.S | re.I)
PARA = re.compile(r'<p[^>]*>(.*?)</p>', re.S | re.I)
ENT = {'&amp;': '&', '&lt;': '<', '&gt;': '>', '&quot;': '"', '&#39;': "'", '&nbsp;': ' ', '&mdash;': '—', '&ndash;': '–', '&hellip;': '…', '&rsquo;': '’', '&lsquo;': '‘'}


def today():
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=2))).date().isoformat()


def clean(html):
    txt = TAG.sub(' ', html)
    txt = re.sub(r'<[^>]+>', ' ', txt)
    for k, v in ENT.items():
        txt = txt.replace(k, v)
    txt = re.sub(r'&#\d+;', ' ', txt)
    return re.sub(r'\s+', ' ', txt).strip()


def fetch(url):
    """يرجّع (final_url, excerpt, reason). reason = سبب عدم وجود مقتطف."""
    try:
        return _fetch(url)
    except urllib.error.HTTPError as e:
        return None, None, 'http_%d' % e.code
    except Exception as e:
        return None, None, type(e).__name__


def _fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'ar,en;q=0.7'})
    with urllib.request.urlopen(req, timeout=20) as r:
        final = r.geturl()
        ctype = (r.headers.get('Content-Type') or '').lower()
        if 'html' not in ctype and 'text' not in ctype:
            return final, None, 'not_html'
        raw = r.read(400000)
        enc = 'utf-8'
        m = re.search(r'charset=([\w-]+)', ctype)
        if m:
            enc = m.group(1)
        else:
            m2 = re.search(rb'charset=["\']?([\w-]+)', raw[:4000])
            if m2:
                enc = m2.group(1).decode('ascii', 'replace')
    html = raw.decode(enc, 'replace')
    title = clean((TITLE.search(html) or ['', ''])[1])[:120] if TITLE.search(html) else ''
    body = TAG.sub(' ', html)
    cand = ''
    m = META.search(html)
    if m:
        cand = clean(m.group(1))
    if len(cand) < 60:
        for p in PARA.finditer(body):
            t = clean(p.group(1))
            if len(t) >= 60:
                cand = t
                break
    if len(cand) < 40 and title:
        cand = title
    if len(cand) < 40:
        return final, None, 'no_readable_text'
    # المقتطف = نص الصفحة نفسه بس. العنوان مش جزء من الاقتباس: البلوك على
    # صفحة السجل بيعرض المقتطف بين علامتي اقتباس، فلازم يكون كلام الصفحة
    # زي ما هو من غير أي تجميع من عندنا.
    return final, cand[:240], None


def main(argv):
    root = '.'
    limit = 200
    refresh = '--refresh' in argv
    dry = '--dry-run' in argv
    report = '--report' in argv
    for i, a in enumerate(argv):
        if a == '--limit' and i + 1 < len(argv):
            limit = int(argv[i + 1])
    canon_path = os.path.join(root, 'data/canonical.json')
    canon = json.load(open(canon_path, encoding='utf-8'))
    entries = canon.get('entries', [])
    recs = []
    for e in entries:
        rec = (e.get('views') or {}).get('catalog')
        if not rec:
            continue
        recs.append(rec)
    have = sum(1 for r in recs if (r.get('evidence_excerpt') or '').strip())
    todo = [r for r in recs if (r.get('url') or '').startswith('http')
            and not (r.get('evidence_excerpt') or '').strip()]
    if refresh:
        # إعادة سحب كل مقتطف موجود (مش fetch-script بس) عشان تاريخ السحب
        # يبقى حقيقي لكل بلوك، مش تاريخ فحص قديم.
        todo = [r for r in recs if (r.get('url') or '').startswith('http')
                and (r.get('evidence_excerpt') or '').strip()]
        if '--missing-date' in argv:
            todo = [r for r in todo if not (r.get('evidence_excerpt_date') or '').strip()]
    print('تغطية: %d من %d · طابور: %d' % (have, len(recs), len(todo)))
    if report:
        return 0
    batch = todo[:limit]

    def work(rec):
        final, ex, reason = fetch(rec['url'])
        return rec, final, ex, reason

    got = 0
    with ThreadPoolExecutor(max_workers=24) as pool:
        for rec, final, ex, reason in pool.map(work, batch):
            rec['evidence_checked'] = today()
            if not ex:
                # (٢ يناير ٢٠٢٧) اللي المصدر مش متاح ليه: يفضل «قيد التأكد»
                # بسببه — مفيش مقتطف مخترع ولا بلوك فاضي على الصفحة.
                rec['evidence_state'] = 'unreachable'
                rec['evidence_reason'] = reason or 'no_readable_text'
                continue
            rec['evidence_excerpt'] = ex
            # (٢ يناير ٢٠٢٧) تاريخ سحب الاقتباس غير تاريخ فحص الرابط:
            # البلوك على الصفحة لازم يقول اليوم اللي الاقتباس اتسحب فيه فعلًا.
            rec['evidence_excerpt_date'] = today()
            rec['evidence_url'] = final or rec['url']
            rec['evidence_by'] = 'fetch-script'
            rec.pop('evidence_state', None)
            rec.pop('evidence_reason', None)
            got += 1
            if dry:
                print(rec['id'], '|', ex[:100])
    print('مقتطفات جديدة: %d من %d محاولة' % (got, len(batch)))
    if not dry and got:
        json.dump(canon, open(canon_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('اتكتب في data/canonical.json')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
