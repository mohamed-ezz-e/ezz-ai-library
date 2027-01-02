#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""استخراج الترخيص من المصدر نفسه — GitHub API، بلا مفتاح، للمستودعات بس.

  python3 tools/license_probe.py . --limit 40     # دفعة
  python3 tools/license_probe.py . --dry-run      # يعرض بلا كتابة
  python3 tools/license_probe.py . --report       # تغطية الترخيص
  python3 tools/license_probe.py --selftest

القاعدة: مفيش تخمين. الترخيص بيتكتب **بس** لما المستودع نفسه يعلن ملف رخصة معرّف بـSPDX
والقيمة موجودة في data/licenses.json. أي حاجة تانية السجل بيفضل `legacy`
(«غير مسجل») وبنسجّل المحاولة في `license_checked` عشان مايتحسبش إنه اتفحص وطلع مجهول.
الـAPI المجهول حده 60 طلب/ساعة — السكربت بيوقف عند 403/429 ويكمّل في دفعة تانية.
"""
import datetime
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

API = 'https://api.github.com/repos/%s/%s/license'
UA = 'ezz-library-license/1.0 (+https://ezz-library.pages.dev)'
GH = re.compile(r'https?://(?:www\.)?github\.com/([^/]+)/([^/?#]+)', re.I)
# معرّفات SPDX اللي بنقبلها زي ما هي في قائمتنا
SPDX_OK = {
    'MIT': 'MIT', 'Apache-2.0': 'Apache-2.0', 'GPL-2.0': 'GPL', 'GPL-3.0': 'GPL',
    'LGPL-2.1': 'LGPL', 'LGPL-3.0': 'LGPL', 'CC0-1.0': 'CC0',
    'CC-BY-4.0': 'CC-BY', 'CC-BY-SA-4.0': 'CC-BY-SA', 'CC-BY-NC-4.0': 'CC-BY-NC',
    'BSD-2-Clause': 'BSD-2-Clause', 'BSD-3-Clause': 'BSD-3-Clause',
    'MPL-2.0': 'MPL-2.0', 'ISC': 'ISC', 'Unlicense': 'Unlicense',
}


def today():
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=2))).date().isoformat()


def fetch_license(owner, repo, timeout=20):
    """(spdx, source_url) أو (None, None) لو مفيش ملف رخصة. بيرمي عند 403/429."""
    req = urllib.request.Request(API % (owner, repo), headers={'User-Agent': UA,
                                                               'Accept': 'application/vnd.github+json'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = json.loads(r.read(300000).decode('utf-8', 'replace'))
    lic = (data or {}).get('license') or {}
    spdx = (lic.get('spdx_id') or '').strip()
    src = (data or {}).get('html_url') or ''
    if not spdx or spdx.upper() == 'NOASSERTION':
        return None, None
    return spdx, src


def candidates(canon):
    out = []
    for e in canon.get('entries', []):
        rec = (e.get('views') or {}).get('catalog')
        if not rec:
            continue
        if (rec.get('license') or '') not in ('legacy', 'unrecorded', ''):
            continue
        m = GH.match((rec.get('url') or '').strip())
        if not m:
            continue
        out.append((e.get('eid'), rec, m.group(1), m.group(2)))
    return out


def run(root, limit, delay, dry, fetch=fetch_license, sleep=time.sleep):
    path = os.path.join(root, 'data/canonical.json')
    canon = json.load(open(path, encoding='utf-8'))
    known = set(json.load(open(os.path.join(root, 'data/licenses.json'), encoding='utf-8'))['values'])
    todo = candidates(canon)[:limit]
    set_ok = unmapped = none = failed = 0
    for eid, rec, owner, repo in todo:
        try:
            spdx, src = fetch(owner, repo)
        except urllib.error.HTTPError as exc:
            rec['license_checked'] = today()
            if exc.code in (403, 429):     # حد المعدل — وقفة، والدفعة الجاية تكمل
                print('توقف عند %s: %s' % (eid, str(exc)[:90]))
                failed += 1
                break
            none += 1                      # 404: المستودع أو ملف الرخصة مش موجود
            sleep(delay)
            continue
        except Exception as exc:
            print('توقف عند %s: %s' % (eid, str(exc)[:90]))
            failed += 1
            break
        rec['license_checked'] = today()
        mapped = SPDX_OK.get(spdx or '')
        if mapped and mapped in known:
            rec['license'] = mapped
            rec['license_source'] = src
            rec['license_spdx'] = spdx
            set_ok += 1
        elif spdx:
            rec['license_spdx'] = spdx          # بنسجّل الحقيقة، بس الحالة تفضل legacy
            rec['license_source'] = src
            unmapped += 1
        else:
            none += 1
        sleep(delay)
    if not dry:
        json.dump(canon, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('اتفحص %d · ترخيص اتحدد %d · SPDX خارج قائمتنا %d · مفيش ملف رخصة %d · أخطاء %d%s'
          % (len(todo) - failed, set_ok, unmapped, none, failed, ' (تجربة)' if dry else ''))
    return set_ok, unmapped, none, failed


def report(root):
    canon = json.load(open(os.path.join(root, 'data/canonical.json'), encoding='utf-8'))
    import collections
    c = collections.Counter()
    for e in canon.get('entries', []):
        rec = (e.get('views') or {}).get('catalog') or {}
        if rec:
            c[rec.get('license') or '—'] += 1
    print('الفهرس: ' + ' · '.join('%s=%d' % kv for kv in c.most_common()))
    print('سجلات اتفحصت من المصدر: %d' % sum(1 for e in canon['entries']
          if ((e.get('views') or {}).get('catalog') or {}).get('license_source')))
    return 0


def selftest():
    import tempfile
    canon = {'entries': [
        {'eid': 'G-1', 'views': {'catalog': {'url': 'https://github.com/a/one', 'license': 'legacy'}}},
        {'eid': 'G-2', 'views': {'catalog': {'url': 'https://github.com/b/two', 'license': 'legacy'}}},
        {'eid': 'G-3', 'views': {'catalog': {'url': 'https://github.com/c/three', 'license': 'legacy'}}},
        {'eid': 'N-1', 'views': {'catalog': {'url': 'https://example.test/x', 'license': 'legacy'}}},
    ]}

    def fake(owner, repo):
        if repo == 'one':
            return 'MIT', 'https://github.com/a/one/blob/main/LICENSE'
        if repo == 'two':
            return None, None
        return 'WTFPL', 'https://github.com/c/three/blob/main/LICENSE'

    root = tempfile.mkdtemp()
    os.makedirs(os.path.join(root, 'data'))
    json.dump(canon, open(os.path.join(root, 'data/canonical.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump(json.load(open('data/licenses.json', encoding='utf-8')),
              open(os.path.join(root, 'data/licenses.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    ok, unmapped, none, failed = run(root, 10, 0, False, fetch=fake, sleep=lambda s: None)
    assert (ok, unmapped, none) == (1, 1, 1), (ok, unmapped, none)
    by = {e['eid']: e['views']['catalog'] for e in
          json.load(open(os.path.join(root, 'data/canonical.json'), encoding='utf-8'))['entries']}
    assert by['G-1']['license'] == 'MIT' and by['G-1']['license_source']
    assert by['G-2']['license'] == 'legacy' and 'license_spdx' not in by['G-2']
    assert by['G-3']['license'] == 'legacy' and by['G-3']['license_spdx'] == 'WTFPL'
    assert by['N-1']['license'] == 'legacy' and 'license_checked' not in by['N-1']
    print('selftest OK — بيكتب الترخيص بس لما يتحقق، وغير المتطابق يفضل غير مسجل')
    return 0


def main(root, argv):
    if '--selftest' in argv:
        return selftest()
    if '--report' in argv:
        return report(root)
    limit = int(argv[argv.index('--limit') + 1]) if '--limit' in argv else 40
    delay = float(argv[argv.index('--delay') + 1]) if '--delay' in argv else 0.5
    run(root, limit, delay, '--dry-run' in argv)
    return 0


if __name__ == '__main__':
    sys.exit(main('.', sys.argv[1:]))
