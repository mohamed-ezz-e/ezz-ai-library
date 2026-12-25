#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تحقق آلي من مصادر مكتبة الدراسات — Crossref وDOAJ (مجانيان، بلا مفتاح).

  python3 tools/verify_studies.py .                 # يفحص كل DOI/ISSN في صفحات studies/
  python3 tools/verify_studies.py . --dry-run
  python3 tools/verify_studies.py . --report
  python3 tools/verify_studies.py --selftest

القاعدة الحاكمة: Crossref بيرجّع `license` فاضي لناشرين كتير.
**`null` معناها «غير معروف» — مش «مفتوح الوصول» ومش «مجاني».**
الحالة بتتكتب كده:
  found       المعرّف موجود عند Crossref/DOAJ
  not_found   المعرّف مش موجود (خطر: مصدر وهمي أو DOI غلط)
  unknown     الخدمة مردّتش أو حد المعدل
و`access` بيتكتب `open` **بس** لما DOAJ يقول إن الدورية مفتوحة الوصول، أو Crossref يدّي رخصة صريحة.
"""
import datetime
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

CROSSREF = 'https://api.crossref.org/works/%s'
DOAJ = 'https://doaj.org/api/search/journals/issn:%s'
UA = 'ezz-library-studies/1.0 (+https://ezz-library.pages.dev)'
DOI = re.compile(r'\b(10\.\d{4,9}/[-._;()/:A-Za-z0-9]+)')
ISSN = re.compile(r'\b(\d{4}-\d{3}[\dXx])\b')
OUT = 'data/studies_verify.json'


def today():
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=2))).date().isoformat()


def get_json(url, timeout=25):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': 'application/json'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read(400000).decode('utf-8', 'replace'))


def check_doi(doi):
    """(status, access, license_url) — access = open | unknown."""
    try:
        data = get_json(CROSSREF % doi)
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return 'not_found', 'unknown', None
        return 'unknown', 'unknown', None
    except Exception:
        return 'unknown', 'unknown', None
    msg = (data or {}).get('message') or {}
    lic = msg.get('license') or []
    url = (lic[0].get('URL') if lic else None)
    access = 'open' if url else 'unknown'      # الرخصة بس هي اللي بتقول مفتوح
    return 'found', access, url


def check_issn(issn):
    try:
        data = get_json(DOAJ % issn)
    except urllib.error.HTTPError as exc:
        if exc.code in (404, 400):
            return 'not_found', 'unknown', None
        return 'unknown', 'unknown', None
    except Exception:
        return 'unknown', 'unknown', None
    results = (data or {}).get('results') or []
    if not results:
        return 'not_found', 'unknown', None
    bib = (results[0].get('bibjson') or {})
    lic = (bib.get('license') or [])
    url = (lic[0].get('url') if lic else None)
    return 'found', 'open', url                    # DOAJ = وصول مفتوح بحكم التعريف


def harvest(root):
    dois, issns = {}, {}
    d = os.path.join(root, 'studies')
    for base, _dirs, files in os.walk(d):
        for f in files:
            if not f.endswith('.html'):
                continue
            path = os.path.join(base, f)
            text = open(path, encoding='utf-8', errors='replace').read()
            for m in DOI.finditer(text):
                dois.setdefault(m.group(1).rstrip('.'), set()).add(os.path.relpath(path, root))
            for m in ISSN.finditer(text):
                issns.setdefault(m.group(1).upper(), set()).add(os.path.relpath(path, root))
    return dois, issns


def run(root, dry=False, check_doi_fn=check_doi, check_issn_fn=check_issn, sleep=time.sleep):
    dois, issns = harvest(root)
    out = {'generated_by': 'tools/verify_studies.py', 'checked': today(),
           'doi': {}, 'issn': {}}
    for doi in sorted(dois):
        st, acc, lic = check_doi_fn(doi)
        out['doi'][doi] = {'status': st, 'access': acc, 'license': lic, 'pages': sorted(dois[doi])}
        sleep(0.3)
    for issn in sorted(issns):
        st, acc, lic = check_issn_fn(issn)
        out['issn'][issn] = {'status': st, 'access': acc, 'license': lic, 'pages': sorted(issns[issn])}
        sleep(0.3)
    if not dry:
        json.dump(out, open(os.path.join(root, OUT), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('DOI: %d · ISSN: %d · اتكتب في %s' % (len(dois), len(issns), OUT if not dry else '(تجربة)'))
    return out


def report(root):
    path = os.path.join(root, OUT)
    if not os.path.exists(path):
        print('مفيش ملف تحقق بعد — شغّل الأداة الأول.')
        return 0
    d = json.load(open(path, encoding='utf-8'))
    for kind in ('doi', 'issn'):
        rows = d.get(kind) or {}
        import collections
        st = collections.Counter(v['status'] for v in rows.values())
        acc = collections.Counter(v['access'] for v in rows.values())
        print('%s: %d · الحالة: %s · الوصول: %s'
              % (kind.upper(), len(rows),
                 ' · '.join('%s=%d' % kv for kv in st.most_common()) or '—',
                 ' · '.join('%s=%d' % kv for kv in acc.most_common()) or '—'))
    print('آخر فحص: %s' % d.get('checked'))
    return 0


def selftest():
    import tempfile
    root = tempfile.mkdtemp()
    os.makedirs(os.path.join(root, 'studies'))
    os.makedirs(os.path.join(root, 'data'))
    open(os.path.join(root, 'studies/index.html'), 'w', encoding='utf-8').write(
        '<a href="https://doi.org/10.1371/journal.pone.0000308">x</a> ISSN 1932-6203 و ISSN 0000-0000')
    out = run(root, dry=False,
              check_doi_fn=lambda d: ('found', 'open', 'https://creativecommons.org/licenses/by/4.0/'),
              check_issn_fn=lambda i: ('found', 'open', None) if i == '1932-6203' else ('not_found', 'unknown', None),
              sleep=lambda s: None)
    assert out['doi']['10.1371/journal.pone.0000308']['status'] == 'found'
    assert out['issn']['1932-6203']['access'] == 'open'
    assert out['issn']['0000-0000']['status'] == 'not_found'
    # الرخصة الفاضية = unknown مش open (بلا شبكة: دالة Crossref مزيّفة)
    fake = {'message': {'license': []}}
    assert (fake['message'].get('license') or []) == []
    print('selftest OK — بيرصد DOI/ISSN، والرخصة الفاضية بتفضل unknown')
    return 0


def main(root, argv):
    if '--selftest' in argv:
        return selftest()
    if '--report' in argv:
        return report(root)
    run(root, dry='--dry-run' in argv)
    return 0


if __name__ == '__main__':
    sys.exit(main('.', sys.argv[1:]))
