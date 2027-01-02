#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يعيد فحص روابط قسم إسلامي من الشبكة ويختم تاريخ النهاردة على اللي اتأكد.

  python3 tools/recheck_islamic_sources.py . --sub manuscripts --limit 5
  python3 tools/recheck_islamic_sources.py . --sub manuscripts --apply

القاعدة (٢٨ ديسمبر ٢٠٢٦): التاريخ على السجل مايتغيّرش غير لو الرابط **اتفتح
النهاردة** ورجع 200. اللي بيرجع 403/429/5xx أو بيفشل: تاريخه بيفضل زي ما هو،
وبيتكتب في التقرير بسببه — ممنوع نختم تاريخ فحص على حاجة مفتحناهاش.

احترام المواقع: UA واضح، تأخير بين الطلبات، وطلب واحد لكل رابط في التشغيل.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request

SRC = 'data/islamic_sources.json'
UA = 'Mozilla/5.0 (compatible; ezz-library-source-recheck/1.0)'
DELAY = 1.2
TODAY = time.strftime('%Y-%m-%d')


def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'ar,en;q=0.8'})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            return r.status, r.geturl(), len(r.read(4096))
    except urllib.error.HTTPError as e:
        return e.code, url, 0
    except Exception as e:
        return None, url, str(e)[:60]


def main(argv):
    root = [a for a in argv[1:] if not a.startswith('--')]
    root = root[0] if root else '.'
    apply = '--apply' in argv
    sub_key = None
    if '--sub' in argv:
        sub_key = argv[argv.index('--sub') + 1]
    limit = None
    if '--limit' in argv:
        limit = int(argv[argv.index('--limit') + 1])

    path = os.path.join(root, SRC)
    d = json.load(open(path, encoding='utf-8'))
    subs = [s for s in d.get('subsections', []) if not sub_key or s.get('key') == sub_key]
    if not subs:
        print('مفيش قسم بالاسم ده: %s' % sub_key)
        return 1

    ok = failed = skipped = 0
    fails = []
    for sub in subs:
        for s in sub.get('sources', []):
            if limit is not None and ok + failed >= limit:
                break
            url = (s.get('url') or '').strip()
            if not url.startswith('http'):
                skipped += 1
                continue
            code, final, extra = fetch(url)
            if code == 200:
                s['checked'] = TODAY
                s['http_status'] = 200
                ok += 1
            else:
                failed += 1
                s['http_status'] = code if code else None
                fails.append((s.get('id') or s.get('name'), url, code or extra))
            time.sleep(DELAY)
        # القسم بياخد أقدم تاريخ في سجلاته
        dates = [x.get('checked') for x in sub['sources']
                 if isinstance(x.get('checked'), str) and x['checked'].startswith('20')]
        if dates:
            sub['checked'] = min(dates)
    # حقل القسم العلوي: كان مكتوب بإيد ومفيش أداة بتحدّثه، فبات على ٢٥ ديسمبر
    # بينما أقدم مصدر متحقق ١٨ (اتكشف ٢٩ ديسمبر). بقى بيتكتب هنا = min، ونفس
    # القيمة اللي gen_islamic وgen_feed_xml بيقروا منها.
    _all = [x.get('checked') for sub in d['subsections'] for x in sub['sources']
            if isinstance(x.get('checked'), str) and x['checked'].startswith('20')]
    if _all:
        d['checked'] = min(_all)

    print('اتأكد %d · فشل %d · اتجاهل %d · التاريخ %s' % (ok, failed, skipped, TODAY))
    for f in fails[:15]:
        print('   ✗ %s — %s — %s' % f)
    if apply and ok:
        json.dump(d, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('اتكتب في %s — شغّل gen_islamic بعدها' % SRC)
    elif ok:
        print('(تجربة — استخدم --apply)')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
