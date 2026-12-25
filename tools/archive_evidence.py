#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""دليل تحقق مؤرشف لكل سجل — من Wayback Availability API (مجاني، بلا مفتاح).

  python3 tools/archive_evidence.py . --limit 40          # دفعة ٤٠ سجلًا
  python3 tools/archive_evidence.py . --limit 40 --dry-run # يعرض بلا كتابة
  python3 tools/archive_evidence.py . --report            # حالة التغطية فقط
  python3 tools/archive_evidence.py --selftest

بيكتب حقلين في views.catalog:
  evidence_url    رابط النسخة المؤرشفة الأقرب لصفحة المصدر
  evidence_date   تاريخ النسخة (YYYY-MM-DD) — من طابع الأرشيف نفسه
  evidence_checked تاريخ آخر محاولة (حتى لو مفيش نسخة)

قواعد ثابتة:
  • الدليل **بديلش** عن فحص الرابط الحالي: check_links بيفضل هو اللي بيقول الرابط شغال ولا لأ.
    الأرشيف ممكن يكون نسخة قديمة من صفحة اتغيرت أو ماتت.
  • السجل اللي مالوش نسخة مؤرشفة مايتكتبلهوش evidence_url — بنسجّل المحاولة بس،
    عشان مايبانش إن عنده دليل وهو مش عنده.
  • الـAPI بيرفض الطلبات السريعة (429) — السكربت بيهدي وبيوقف بأدب، والدفعة الجاية بتكمل.
"""
import datetime
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API = 'https://archive.org/wayback/available?url=%s'
UA = 'ezz-library-evidence/1.0 (+https://ezz-library.pages.dev)'
DEFAULT_LIMIT = 40
DEFAULT_DELAY = 1.2


def today():
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=2))).date().isoformat()


def fetch_snapshot(url, timeout=25):
    """يرجّع (evidence_url, date) أو (None, None). بيرمي استثناء لو الشبكة رفضت."""
    q = API % urllib.parse.quote(url, safe='')
    req = urllib.request.Request(q, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = json.loads(r.read(200000).decode('utf-8', 'replace'))
    snap = ((data or {}).get('archived_snapshots') or {}).get('closest') or {}
    if not snap.get('available'):
        return None, None
    ts = str(snap.get('timestamp') or '')
    u = snap.get('url') or ''
    if not u or len(ts) < 8:
        return None, None
    date = '%s-%s-%s' % (ts[0:4], ts[4:6], ts[6:8])
    return u.replace('http://web.archive.org', 'https://web.archive.org'), date


def target(rec):
    return (rec.get('url') or rec.get('source_url') or '').strip()


def candidates(canon, only_missing=True):
    out = []
    for e in canon.get('entries', []):
        rec = (e.get('views') or {}).get('catalog')
        if not rec:
            continue
        u = target(rec)
        if not u.startswith('http'):
            continue
        if only_missing and rec.get('evidence_url'):
            continue
        out.append((e.get('eid'), rec, u))
    return out


def run(root, limit, delay, dry, only_missing=True, fetch=fetch_snapshot, sleep=time.sleep):
    path = os.path.join(root, 'data/canonical.json')
    canon = json.load(open(path, encoding='utf-8'))
    todo = candidates(canon, only_missing)[:limit]
    got = none = failed = 0
    day = today()
    for eid, rec, u in todo:
        try:
            ev, date = fetch(u)
        except Exception as exc:  # شبكة/429 — بنوقف الدفعة بدل ما نلف على الأخطاء
            print('توقف عند %s: %s' % (eid, str(exc)[:100]))
            failed += 1
            break
        if ev:
            rec['evidence_url'] = ev
            rec['evidence_date'] = date
            got += 1
        else:
            rec.pop('evidence_url', None)
            rec.pop('evidence_date', None)
            none += 1
        rec['evidence_checked'] = day
        sleep(delay)
    if not dry:
        json.dump(canon, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('اتفحص %d · دليل مؤرشف %d · بلا نسخة %d · أخطاء %d%s'
          % (len(todo) - failed, got, none, failed, ' (تجربة بلا كتابة)' if dry else ''))
    return got, none, failed


def report(root):
    canon = json.load(open(os.path.join(root, 'data/canonical.json'), encoding='utf-8'))
    total = with_url = with_ev = 0
    for e in canon.get('entries', []):
        rec = (e.get('views') or {}).get('catalog')
        if not rec:
            continue
        total += 1
        if target(rec).startswith('http'):
            with_url += 1
        if rec.get('evidence_url'):
            with_ev += 1
    print('سجلات: %d · ليها رابط: %d · عليها دليل مؤرشف: %d (%.1f%% من اللي ليها رابط)'
          % (total, with_url, with_ev, (100.0 * with_ev / with_url) if with_url else 0))
    return total, with_url, with_ev


def selftest():
    canon = {'entries': [
        {'eid': 'A-1', 'views': {'catalog': {'url': 'https://a.test/x'}}},
        {'eid': 'A-2', 'views': {'catalog': {'url': 'https://b.test/y'}}},
        {'eid': 'A-3', 'views': {'catalog': {}}},
    ]}

    def fake_fetch(u):
        if 'a.test' in u:
            return 'https://web.archive.org/web/20260101000000/https://a.test/x', '2026-01-01'
        return None, None

    import tempfile
    root = tempfile.mkdtemp()
    os.makedirs(os.path.join(root, 'data'))
    json.dump(canon, open(os.path.join(root, 'data/canonical.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    got, none, failed = run(root, 10, 0, False, fetch=fake_fetch, sleep=lambda s: None)
    assert (got, none, failed) == (1, 1, 0), (got, none, failed)
    d = json.load(open(os.path.join(root, 'data/canonical.json'), encoding='utf-8'))
    by = {e['eid']: e['views']['catalog'] for e in d['entries']}
    assert by['A-1']['evidence_url'].endswith('/https://a.test/x')
    assert by['A-1']['evidence_date'] == '2026-01-01'
    assert 'evidence_url' not in by['A-2'], 'سجل بلا نسخة اتكتبله دليل'
    assert by['A-2']['evidence_checked'], 'المحاولة الفاشلة مااتسجلتش'
    assert 'evidence_url' not in by['A-3']
    # سجل عنده دليل بالفعل مايتفحصش تاني
    assert [c[0] for c in candidates(d, True)] == ['A-2'], candidates(d, True)
    # خطأ شبكة بيوقف الدفعة بدل ما يلف
    def boom(u):
        raise urllib.error.HTTPError(u, 429, 'rate', None, None)
    got2, none2, failed2 = run(root, 10, 0, True, fetch=boom, sleep=lambda s: None)
    assert failed2 == 1 and got2 == 0, (got2, none2, failed2)
    print('selftest OK — بيسجّل الدليل والمحاولة، ومايكتبش دليل وهمي، وبيوقف عند 429')
    return 0


def main(root, argv):
    if '--selftest' in argv:
        return selftest()
    if '--report' in argv:
        report(root)
        return 0
    limit = int(argv[argv.index('--limit') + 1]) if '--limit' in argv else DEFAULT_LIMIT
    delay = float(argv[argv.index('--delay') + 1]) if '--delay' in argv else DEFAULT_DELAY
    run(root, limit, delay, '--dry-run' in argv, '--refresh' not in argv)
    return 0


if __name__ == '__main__':
    sys.exit(main('.', sys.argv[1:]))
