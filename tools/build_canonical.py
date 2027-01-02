#!/usr/bin/env python3
"""Build the canonical database (data/canonical.json) from the current view files.

The canonical file is the single source of truth. Both view files
(resources.json and catalog/data/catalog.json) and data/stats.json are generated
from it.

(١ يناير ٢٠٢٧، main) الباب بقى **مقفول**: الملفات المولَّدة مش مصدر حقيقة تاني.
أي تعديل مباشر في `resources.json` أو `catalog/data/catalog.json` بيوقف الأداة
برسالة «عدّلت في ملف مولَّد — عدّل في data/canonical.json». الاستيراد الصامت كان
بيحوّل الغلط لحقيقة.

للاسترجاع أو الترحيل فقط (وبإيدك): `--force-import` بيرجّع الاستيراد القديم.

Run from the repo root: python3 tools/build_canonical.py
"""
import collections
import json
import os
import re
import sys

CANON = 'data/canonical.json'


def norm(u):
    """Normalised link used only for grouping - never for deleting anything."""
    u = (u or '').strip().lower()
    u = re.sub(r'^https?://', '', u)
    u = re.sub(r'^www\.', '', u)
    u = u.split('#')[0]
    u = re.sub(r'/+$', '', u)
    u = re.sub(r'^([^/?]+)\?.*$', r'\1', u)
    return u


def build(lib, cat):
    entries = {}
    cat_order = []
    by_norm = collections.defaultdict(list)
    by_name = collections.defaultdict(list)
    for i, rec in enumerate(cat['records']):
        eid = rec['id']
        entries[eid] = {"eid": eid, "origin": "catalog", "match": None,
                        "views": {"catalog": rec}, "links": [], "order": {"catalog": i}}
        cat_order.append(eid)
        if rec.get('url'):
            by_norm[norm(rec['url'])].append(eid)
        nm = (rec.get('name') or '').strip()
        if nm:
            by_name[nm].append(eid)

    lib_order = []
    for i, lr in enumerate(lib['resources']):
        n = norm(lr.get('u'))
        target, match = None, None
        cands = by_norm.get(n, [])
        if cands:
            free = [c for c in cands if not entries[c]['views'].get('library')]
            target, match = (free[0] if free else cands[0]), 'exact'
        else:
            free = [c for c in by_name.get((lr.get('n') or '').strip(), [])
                    if not entries[c]['views'].get('library')]
            if free:
                target, match = free[0], 'name'
        if target is None:
            eid = 'LIB:' + lr['id']
            entries[eid] = {"eid": eid, "origin": "library", "match": "none",
                            "views": {"library": lr}, "links": [], "order": {}}
            target = eid
        e = entries[target]
        e['views']['library'] = lr
        e['match'] = match
        e['order']['library'] = i
        lib_order.append(target)

    groups = collections.defaultdict(list)
    for e in entries.values():
        urls = set()
        for view, rec in e['views'].items():
            u = rec.get('url') if view == 'catalog' else rec.get('u')
            if u:
                urls.add(norm(u))
        e['links'] = sorted(urls)
        for u in e['links']:
            groups[u].append(e['eid'])
    for u, eids in groups.items():
        if len(eids) > 1:
            for eid in eids:
                entries[eid]['group'] = u

    ordered = [entries[e] for e in cat_order]
    ordered += [entries[e] for e in lib_order if entries[e]['origin'] == 'library']
    matches = collections.Counter(e['match'] for e in entries.values())
    return {
        "kind": "ezz-library-canonical",
        "version": 1,
        "note": ("المصدر الوحيد للبيانات. resources.json وcatalog/data/catalog.json "
                 "وdata/stats.json كلهم بيتولّدوا من الملف ده. عدّل هنا وبعدها شغّل "
                 "tools/gen_views.py ثم tools/build_stats.py. التعديل المباشر في أي ملف من "
                 "الاتنين بيتلم تلقائيًا لو شغّلت tools/build_canonical.py تاني."),
        "views": {
            "library": {"file": "resources.json", "meta": lib['meta'],
                        "sections": lib['sections'], "order": lib_order},
            "catalog": {"file": "catalog/data/catalog.json", "meta": cat['meta'],
                        "sections": cat['sections'], "order": cat_order},
        },
        "entries": ordered,
        "counts": {
            "entries": len(entries),
            "library_records": len(lib_order),
            "catalog_records": len(cat_order),
            "matched_exact": matches.get('exact', 0),
            "matched_by_name": matches.get('name', 0),
            "library_only": matches.get('none', 0),
            "shared_link_groups": sum(1 for v in groups.values() if len(v) > 1),
        },
    }


def main(root):
    os.chdir(root)
    if '--force-import' not in sys.argv:
        # الباب المقفول: المولَّد لازم يطابق الكانونيكال. لو حد عدّل في ملف مولَّد
        # بإيده، بنوقف هنا برسالة تقول له يعدّل فين — بدل ما نستورد تعديله بصمت.
        import subprocess
        r = subprocess.run([sys.executable, 'tools/gen_views.py', '.', '--check'],
                           capture_output=True, text=True)
        if r.returncode != 0:
            print('FAIL: عدّلت في ملف مولَّد — عدّل في data/canonical.json '
                  'وبعدها شغّل tools/gen_views.py')
            print((r.stdout or '')[-800:])
            print((r.stderr or '')[-400:])
            print('(للاسترجاع أو الترحيل بس: python3 tools/build_canonical.py . --force-import)')
            return 1
    lib = json.load(open('resources.json', encoding='utf-8'))
    cat = json.load(open('catalog/data/catalog.json', encoding='utf-8'))
    canon = build(lib, cat)
    os.makedirs('data', exist_ok=True)
    with open(CANON, 'w', encoding='utf-8') as f:
        json.dump(canon, f, ensure_ascii=False, indent=1)
    print(json.dumps(canon['counts'], ensure_ascii=False))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
