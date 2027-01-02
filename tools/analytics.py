#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Cloudflare Web Analytics: البيكون في كل صفحة + CSP بيسمح له.

قرار محمد (٢ يناير ٢٠٢٧): «مصدر أرقام حقيقي لزيارات الموقع». الحل: Cloudflare
Web Analytics (مجاني، من غير كوكيز، على نفس حساب Cloudflare بتاع المشروع).

الأداة دي بتضمن حاجتين في كل صفحة HTML، وبتبقى آمنة لو اتشغلت ألف مرة:

  ١) سكربت البيكون قبل </body> بالتوكن بتاع الموقع.
  ٢) إن الـCSP بتاع الصفحة يسمح للسكربت (script-src) وللإرسال (connect-src).

  python3 tools/analytics.py [root]            # يكتب
  python3 tools/analytics.py [root] --check    # يفشل لو صفحة ناقصة
"""
import os
import re
import sys

TOKEN = 'eea54bc7ff9f423ca4a18cb7e73c066a'
SNIPPET = ("<!-- Cloudflare Web Analytics --><script type='module' "
           "src='https://static.cloudflareinsights.com/beacon.min.js' "
           "data-cf-beacon='{\"token\": \"%s\"}'></script>"
           "<!-- End Cloudflare Web Analytics -->" % TOKEN)
BEACON_HOST = 'https://static.cloudflareinsights.com'
RUM_HOST = 'https://cloudflareinsights.com'
SKIP_DIRS = {'.git', '.github', 'node_modules', 'tools', '_public', '.wrangler',
             'data', 'functions', 'tests', 'docs'}
CSP = re.compile(r'(<meta http-equiv="Content-Security-Policy" content=")([^"]*)(")', re.I)


def fix_csp(html):
    def repl(m):
        policy = m.group(2)
        changed = False
        if BEACON_HOST not in policy:
            policy = re.sub(r"script-src([^;]*)", lambda s: 'script-src' + s.group(1) + ' ' + BEACON_HOST, policy, count=1)
            changed = True
        if RUM_HOST not in policy:
            policy = re.sub(r"connect-src([^;]*)", lambda s: 'connect-src' + s.group(1) + ' ' + RUM_HOST, policy, count=1)
            changed = True
        return m.group(1) + policy + m.group(3) if changed else m.group(0)
    return CSP.sub(repl, html, count=1)


def process(html):
    out = fix_csp(html)
    if 'data-cf-beacon' in out:
        return out
    if '</body>' in out:
        return out.replace('</body>', SNIPPET + '</body>', 1)
    return out


def main(root='.'):
    check = '--check' in sys.argv
    bad, total = [], 0
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            if not f.endswith('.html'):
                continue
            p = os.path.join(base, f)
            s = open(p, encoding='utf-8', errors='replace').read()
            if 'http-equiv="refresh"' in s or '</body>' not in s:
                continue
            total += 1
            new = process(s)
            if new != s:
                rel = os.path.relpath(p, root).replace(os.sep, '/')
                bad.append(rel)
                if not check:
                    open(p, 'w', encoding='utf-8').write(new)
    if check:
        print('OK: كل الصفحات فيها بيكون التحليلات وCSP بيسمح له (%d صفحة)' % total
              if not bad else 'FAIL: %d صفحة ناقصة (أول ٥: %s)' % (len(bad), ', '.join(bad[:5])))
        return 1 if bad else 0
    print('analytics: %d صفحة اتظبطت من %d' % (len(bad), total))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else '.'))
