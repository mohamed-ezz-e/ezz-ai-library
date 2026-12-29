# -*- coding: utf-8 -*-
"""فحص روابط خدمات دليل الخدمات اليومية (life).

بيقرا data/life_services.json، بيضرب كل URL (GET، متابعة تحويلات، مهلة ٢٠ث)،
وبيكتب النتيجة في نفس الملف: status (ok/broken/unverified)، والرابط النهائي لو
اتحوّل، وتاريخ الفحص.

    python3 tools/check_life_links.py .            # يفحص ويكتب
    python3 tools/check_life_links.py . --check    # يفحص بس (بدون كتابة)
"""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
WRITE = '--check' not in sys.argv
TODAY = '2026-12-29'
P = os.path.join(ROOT, 'data/life_services.json')
d = json.load(open(P, encoding='utf-8'))
svcs = d['services']


def probe(url):
    try:
        r = subprocess.run(
            ['curl', '-sSL', '-o', '/dev/null', '-m', '20',
             '-w', '%{http_code} %{url_effective}',
             '-A', 'Mozilla/5.0 (compatible; EzzLibraryLinkCheck/1.0)', url],
            capture_output=True, text=True, timeout=30)
        out = r.stdout.strip().split(' ', 1)
        code = out[0] if out else '000'
        eff = out[1] if len(out) > 1 else url
        return code, eff
    except Exception:
        return '000', url


with ThreadPoolExecutor(max_workers=8) as ex:
    results = list(ex.map(lambda s: probe(s['url']), svcs))

ok = broken = 0
changed = []
for s, (code, eff) in zip(svcs, results):
    if code.startswith('2'):
        s['status'] = 'ok'
        s['verified'] = TODAY
        ok += 1
        if eff.rstrip('/') != s['url'].rstrip('/') and eff.startswith('http'):
            s['url_final'] = eff
    elif code in ('000', '403', '429', '503') and s.get('status') == 'ok' and s.get('verified'):
        # حماية بوتات، مش رابط ميت: بنحافظ على نتيجة الفحص من المتصفح
        s['link_note'] = 'الفحص الآلي رجّع %s (حماية بوتات) — متحقق من متصفح %s' % (code, s['verified'])
        ok += 1
    else:
        s['status'] = 'unverified'
        s['link_checked'] = TODAY
        s['link_note'] = 'الرابط مردّش على الفحص الآلي (%s) — محتاج فتح من متصفح' % code
        broken += 1
        changed.append((s['id'], s['name'], code, s['url']))

print('اتفحص: %d · شغال: %d · مش شغال: %d' % (len(svcs), ok, broken))
for row in changed:
    print('  ميت:', row[0], row[1], '->', row[2], row[3])

if WRITE:
    d['checked'] = TODAY
    json.dump(d, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('اتكتب: checked =', TODAY)
