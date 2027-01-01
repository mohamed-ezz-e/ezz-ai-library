#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة: مفيش صفحة في sitemap.xml يتيمة (مفيش لينك داخلي بيوصلها من /).

القياس زحف حقيقي على الملفات: نبدأ من index.html، نتبع كل href داخلي، ونشوف
مين في الـsitemap اتوصل. الصفحة اللي بترد ٢٠٠ ومحدش بيوصلها مش موجودة للزائر
ولا للفهرس — وده اللي حصل مع ١٧١ صفحة في ٣١ ديسمبر.

    python3 tools/check_orphans.py           # يفشل لو فيه يتيم
    python3 tools/check_orphans.py --list    # يطبع اليتامى كلهم
"""
import io
import os
import re
import sys
from collections import deque
from urllib.parse import urlparse

ROOT = '.'
HREF = re.compile(r'href="([^"#]+)"')
# (١ يناير ٢٠٢٧) الزاحف بيقرا HTML مش جافاسكريبت: أي href جوه <script> أو
# <style> مش لينك للزائر ولا لجوجل. البوابة كانت بتعدّي ٧٢ صفحة يتيمة كده.
NOJS = re.compile(r'<(script|style)\b.*?</\1>', re.I | re.S)
SKIP_PREFIX = ('http://', 'https://', 'mailto:', 'tel:', 'javascript:', 'data:')


def norm(path):
    p = path.split('?')[0].split('#')[0].strip()
    if not p:
        return None
    if p.startswith('/'):
        p = p[1:]
    _dir = p.endswith('/')
    p = os.path.normpath(p).replace('\\', '/')
    if _dir and not p.endswith('.html'):
        p = p + '/index.html'
    if p.startswith('./'):
        p = p[2:]
    if p in ('.', ''):
        p = 'index.html'
    # (٣١ ديسمبر) normpath بيشيل الشرطة الأخيرة، فلازم نتعامل معاها قبله:
    # «life/» كانت بتبقى «life.html» والزاحف يقول صفحة يتيمة وهي متوصلة.
    if p.endswith('/'):
        p = p + 'index.html'
    if not p.endswith('.html') and not os.path.splitext(p)[1]:
        p += '.html'
    return p


def exists(rel):
    return os.path.exists(os.path.join(ROOT, rel))


def resolve(base, link):
    if link.startswith('/'):
        return norm(link)
    d = os.path.dirname(base)
    return norm(os.path.join(d, link))


def main():
    show = '--list' in sys.argv
    sm = io.open('sitemap.xml', encoding='utf-8').read()
    locs = [urlparse(u).path for u in re.findall(r'<loc>([^<]+)</loc>', sm)]
    want = set()
    for p in locs:
        n = norm(p)
        if n and exists(n):
            want.add(n)
    seen = set()
    q = deque(['index.html'])
    seen.add('index.html')
    while q:
        cur = q.popleft()
        try:
            h = io.open(cur, encoding='utf-8', errors='ignore').read()
        except Exception:
            continue
        for link in HREF.findall(NOJS.sub(' ', h)):
            if link.startswith(SKIP_PREFIX):
                continue
            nxt = resolve(cur, link)
            if not nxt or nxt in seen:
                continue
            if exists(nxt):
                seen.add(nxt)
                q.append(nxt)
    orphans = sorted(want - seen)
    if show:
        for o in orphans:
            print('/' + o)
    if orphans:
        print('FAIL: %d صفحة يتيمة من %d (أول ٥: %s)' % (len(orphans), len(want), ', '.join(orphans[:5])))
        return 1
    print('OK: صفر صفحة يتيمة — %d صفحة في الـsitemap كلها متوصلة من /' % len(want))
    return 0


if __name__ == '__main__':
    sys.exit(main())
