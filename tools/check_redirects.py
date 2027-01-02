#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""فحص خريطة التحويلات على اللايف: كل مسار قديم بيروح لهدفه بـ301، والهدف 200.

    python3 tools/check_redirects.py --sample 15     # عيّنة عشوائية (الافتراضي)
    python3 tools/check_redirects.py --all           # كل القواعد (بطيء)
    python3 tools/check_redirects.py --links         # كل روابط sitemap بترجع 200

كل قراءة بتحمل Cache-Control: no-cache، وإلا الفحص بيقيس كاش مش الموقع.
"""
import random
import re
import sys
import urllib.error
import urllib.request

BASE = 'https://ezz-library.pages.dev'
HDR = {'Cache-Control': 'no-cache', 'User-Agent': 'ezz-redirect-gate/1.0'}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def status(url, follow=False):
    opener = urllib.request.build_opener() if follow else urllib.request.build_opener(NoRedirect)
    try:
        with opener.open(urllib.request.Request(url, headers=HDR), timeout=25) as r:
            return r.status, r.geturl()
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get('Location', '')
    except Exception as e:  # noqa: BLE001
        return 0, str(e)


def rules():
    out = []
    for line in open('_redirects', encoding='utf-8'):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        parts = line.split()
        if len(parts) >= 3:
            out.append((parts[0], parts[1], parts[2]))
    return out


def check_rules(subset):
    bad = []
    for src, dst, code in subset:
        got, loc = status(BASE + src)
        if code == '200':
            ok = got == 200
        else:
            ok = got in (301, 308) and loc.endswith(dst)
        if not ok:
            bad.append('%s -> %s (%s) لكن اللايف رد %s %s' % (src, dst, code, got, loc))
    return bad


def check_links():
    xml = urllib.request.urlopen(urllib.request.Request(BASE + '/sitemap.xml', headers=HDR),
                                 timeout=30).read().decode('utf-8', 'ignore')
    urls = re.findall(r'<loc>(.*?)</loc>', xml)
    bad = []
    for u in urls:
        got, _ = status(u, follow=True)
        if got != 200:
            bad.append('%s -> %s' % (u, got))
    return len(urls), bad


def main(argv):
    rs = rules()
    if '--links' in argv:
        n, bad = check_links()
        print('روابط sitemap: %d · مش 200: %d' % (n, len(bad)))
        for b in bad[:10]:
            print('  ', b)
        return 1 if bad else 0
    if '--all' in argv:
        subset = rs
    else:
        n = 15
        if '--sample' in argv:
            n = int(argv[argv.index('--sample') + 1])
        subset = random.sample(rs, min(n, len(rs)))
    bad = check_rules(subset)
    print('اتفحص %d قاعدة من %d · فشل %d' % (len(subset), len(rs), len(bad)))
    for b in bad[:10]:
        print('  ', b)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
