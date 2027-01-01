#!/usr/bin/env python3
"""Generate both view files from the canonical database.

  resources.json              <- data/canonical.json  (read by app.js)
  catalog/data/catalog.json   <- data/canonical.json  (read by catalog/assets/catalog.js)

Counts inside each view's meta are recomputed here so they can never drift from
the records they describe. Everything else is copied verbatim.

Usage (repo root):
  python3 tools/gen_views.py            # write the files
  python3 tools/gen_views.py --check    # compare only, exit 1 on any difference
"""
import collections
import evidence_class
import datetime
import json
import os
import re
import sys

CANON = 'data/canonical.json'


def library_records(canon):
    """The library view of every entry, in order, carrying the verified terms
    line and its sources from the catalog view so the card can show them."""
    entries = {e['eid']: e for e in canon['entries']}
    out = []
    for eid in canon['views']['library']['order']:
        rec = dict(entries[eid]['views']['library'])
        cat = entries[eid]['views'].get('catalog') or {}
        for k in ('terms', 'notes'):
            if cat.get(k) and not rec.get(k):
                rec[k] = cat[k]
        # (٣١ ديسمبر ٢٠٢٦) المصدر وتاريخ آخر فحص للرابط على كل بطاقة: صفحة السجل
        # والكتالوج كانوا بيعرضوهم، وبطاقات المكتبة (app.js) لأ — فالبطاقة كانت
        # بتقول «متحقق» من غير تاريخ ولا مصدر. الحقلين بيتنقلوا من عرض الكتالوج.
        if cat.get('checked'):
            rec['chk'] = cat['checked']
        # (٣١ ديسمبر ٢٠٢٦) شارة «بدون تسجيل» كانت بتتحسب من الحقل القديم r،
        # و٤٤٤ من ٤٦١ سجل قيمتهم مش معروفة (و١٥ سجل بيتناقضوا مع البيانات).
        # signup_required بينزل للبطاقة، والشارة تتحسب منه هو بس.
        if cat.get('signup_required') is not None:
            rec['su'] = bool(cat['signup_required'])
        # (٣١ ديسمبر) مستوى المراجعة بينزل لبطاقة المكتبة كمان — «رابط متحقق» ·
        # «مصدر مفتوح» · «مراجعة بشرية» بدل وسم «متحقق» المبهم.
        if cat.get('review_level'):
            rec['rl'] = cat['review_level']
        rev = cat.get('human_reviewed_at') or cat.get('reviewed_at')
        if rev and re.match(r'^\d{4}-\d{2}-\d{2}', str(rev)):
            rec['rev'] = rev
        # الترخيص بينزل البطاقة بس لما يكون SPDX متحقق من مصدره — مش أي رمز حالة
        if cat.get('license') and cat.get('license_url'):
            rec['lic'] = cat['license']
            rec['licu'] = cat['license_url']
        out.append(rec)
    return out


def build_outputs(canon):
    lib_v = canon['views']['library']
    cat_v = canon['views']['catalog']
    entries = {e['eid']: e for e in canon['entries']}

    lib_meta = dict(lib_v['meta'])
    lib_meta['count'] = len(lib_v['order'])
    lib_recs = library_records(canon)
    # section counts are counted from the records, never carried from a stored total
    lib_sections = []
    for s in lib_v['sections']:
        s2 = dict(s)
        s2['count'] = sum(1 for r in lib_recs if r.get('s') == s.get('id'))
        lib_sections.append(s2)
    library = {
        "meta": lib_meta,
        "sections": lib_sections,
        "resources": lib_recs,
    }

    cat_meta = dict(cat_v['meta'])
    cat_meta['total'] = len(cat_v['order'])
    tiers = collections.Counter(r.get('tier') for r in
                                (entries[e]['views']['catalog'] for e in cat_v['order']))
    # (٣١ ديسمبر، main) عدّاد «متحقق» بيعدّ `real` بس — تصنيف الدليل مش التير.
    # التير `verified` كان بيعدّ ١٢٧١ سجل، و١٢٠١ منهم بلا مقتطف دليل خالص.
    # التلاتة بيتطبعوا مفصولين: real / shallow / no-evidence.
    _ev = evidence_class.counts(entries[e]['views']['catalog'] for e in cat_v['order'])
    cat_meta['verified'] = _ev['real']
    cat_meta['shallow'] = _ev['shallow']
    cat_meta['no_evidence'] = _ev['no-evidence']
    cat_meta['checked'] = tiers.get('checked', 0)
    statuses = collections.Counter(s.get('status') for s in cat_v['sections'])
    cat_meta['sections_live'] = statuses.get('live', 0)
    cat_meta['sections_partial'] = statuses.get('partial', 0)
    cat_meta['sections_empty'] = statuses.get('empty', 0)
    # built moves when a record is added, never when one is re-checked: gen_sitemap.py
    # takes lastmod from this date, and a site-wide bump on every re-check is noise.
    added = [r.get('added') for r in (entries[e]['views']['catalog'] for e in cat_v['order'])
             if r.get('added')]
    if added:
        cat_meta['built'] = max(added)
    cat_recs = [entries[e]['views']['catalog'] for e in cat_v['order']]
    # (١ يناير ٢٠٢٧، main) البادج على البطاقة لازم يقول الحقيقة: السجل اللي
    # محدش فتحله مصدر مالوش دليل. التصنيف بيتحسب هنا مرة واحدة من نفس
    # evidence_class اللي بيطبع الأرقام، فالبادج والعدّاد مايختلفوش أبدًا.
    for _r in cat_recs:
        _cls, _why = evidence_class.classify(_r)
        _r['ev_class'] = _cls
        _r['ev_reason'] = _why
        # (١ يناير ٢٠٢٧، main) الاسم المحفوظ في البيانات لسجلات التير `verified`
        # كان «متحقق في المكتبة» — وده بيوعد بأكتر من اللي اتقاس (الرابط بيفتح).
        # الاسم بيتحسب هنا من التير، فمفيش سجل بيفضل بالاسم القديم ولو البيانات
        # القديمة لسه فيه.
        if _r.get('tier') == 'verified':
            _r['tier_ar'] = 'رابط شغال'
        elif 'متحقق' in (_r.get('tier_ar') or ''):
            _r['tier_ar'] = {'checked': 'رابط مفحوص',
                             'legal-library': 'نص كامل'}.get(_r.get('tier'), 'رابط شغال')
    sections = []
    for s in cat_v['sections']:
        rs = [r for r in cat_recs if r.get('sec') == s.get('key')]
        s2 = dict(s)
        s2['count'] = len(rs)
        _ev = evidence_class.counts(rs)
        s2['verified'] = _ev['real']
        s2['shallow'] = _ev['shallow']
        s2['no_evidence'] = _ev['no-evidence']
        s2['checked'] = sum(1 for r in rs if r.get('tier') == 'checked')
        s2['cert_warn'] = sum(1 for r in rs if r.get('link') == 'cert')
        sections.append(s2)
    # the file's own label must equal what the sections hold, not a stored total
    cat_meta['pending_links'] = sum(s.get('pending') or 0 for s in sections)
    for r in cat_recs:
        rb = _recheck_by(r.get('checked'))
        if rb:
            r['recheck_by'] = rb
        else:
            r.pop('recheck_by', None)
    catalog = {
        "meta": cat_meta,
        "sections": sections,
        "records": cat_recs,
    }
    return library, catalog


def dumps_library(obj):
    return json.dumps(obj, ensure_ascii=False, indent=1)


def dumps_catalog(obj):
    # pretty-printed on purpose: one field per line keeps a daily diff to the
    # fields that actually changed instead of rewriting the whole single line
    return json.dumps(obj, ensure_ascii=False, indent=1)


def _recheck_by(checked):
    """recheck_by is derived from checked (+90 days); it is never stored."""
    try:
        d = datetime.date.fromisoformat((checked or '')[:10])
    except ValueError:
        return None
    return (d + datetime.timedelta(days=90)).isoformat()


def main(root, check=False):
    os.chdir(root)
    canon = json.load(open(CANON, encoding='utf-8'))
    library, catalog = build_outputs(canon)
    targets = [(canon['views']['library']['file'], dumps_library(library)),
               (canon['views']['catalog']['file'], dumps_catalog(catalog))]
    bad = []
    for path, text in targets:
        cur = open(path, encoding='utf-8').read() if os.path.exists(path) else None
        if cur == text:
            print('identical  %s' % path)
            continue
        bad.append(path)
        if check:
            print('DIFFERS    %s' % path)
        else:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(text)
            print('regenerated %s' % path)
    if check and bad:
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else '.',
                  check='--check' in sys.argv))
