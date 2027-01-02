#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""حزمة CSS واحدة للصفحة الرئيسية — أقل عدد رحلات قبل أول رسم.

(٢ يناير ٢٠٢٧، main) lighthouse واقف على LCP: عشرة ملفات CSS حاجبة في الهيد،
كل واحد رحلة شبكة على 4G بطيء. الحزمة بتجمعهم بترتيبهم نفسه (نفس الـcascade)
في ملف واحد في الجذر — فأي `url(img/...)` جوّه ملف أصلي يفضل شغال لأن الجذر
هو نفس الجذر.

  python3 tools/bundle_css.py            # يبني
  python3 tools/bundle_css.py --check    # يفشل لو الحزمة مش مطابقة للمصادر
"""
import hashlib
import io
import os
import re
import sys

PAGE = 'index.html'
# ترتيب الروابط في الهيد بالحرف — الـcascade بيعتمد عليه.
SOURCES = ['fonts.css', 'style.css', 'soc.css', 'hdr3.css', 'brand3.css',
           'ezzbot.css', 'home-hero-v2.css', 'hero-mobile-scrim.css',
           'hero-band-noimg.css', 'readmode.css']
OUT = 'home-bundle.css'
LINK = re.compile(r'<link rel="stylesheet" href="([^"]+)"\s*/?>')
BUNDLED = re.compile(r'<link rel="stylesheet" href="home-bundle\.css\?v=[0-9a-f]+"\s*/?>')
IMPORT = re.compile(r'@import\s+url\(["\']?([^"\')]+)["\']?\)\s*;?')


def local_path(href):
    p = href.split('?')[0]
    if p.startswith('/'):
        p = p[1:]
    return p


def expand(path, seen=None):
    seen = seen or set()
    if path in seen or not os.path.exists(path):
        return ''
    seen.add(path)
    txt = io.open(path, encoding='utf-8', errors='replace').read()
    txt = re.sub(r'@charset[^;]+;', '', txt)

    def repl(m):
        target = local_path(m.group(1))
        if os.path.exists(target):
            return expand(target, seen)
        return m.group(0)
    return IMPORT.sub(repl, txt)


def build():
    parts, used = [], []
    for p in SOURCES:
        if not os.path.exists(p):
            continue
        used.append(p)
        parts.append('/* ==== %s ==== */\n%s' % (p, expand(p)))
    body = '\n'.join(parts)
    digest = hashlib.md5(body.encode('utf-8')).hexdigest()[:8]
    head = ('/* حزمة مولّدة بـtools/bundle_css.py — متتعدّلش بالإيد.\n'
            '   المصادر: %s */\n' % ', '.join(used))
    return head + body, digest, used


def main():
    check = '--check' in sys.argv
    body, digest, used = build()
    cur = io.open(OUT, encoding='utf-8').read() if os.path.exists(OUT) else ''
    if check:
        ok = cur == body
        print('OK: حزمة CSS مطابقة للمصادر (%d ملف)' % len(used) if ok
              else 'FAIL: home-bundle.css مش مطابقة — شغّل tools/bundle_css.py')
        return 0 if ok else 1
    if cur != body:
        io.open(OUT, 'w', encoding='utf-8').write(body)
    html = io.open(PAGE, encoding='utf-8').read()
    if BUNDLED.search(html):
        new = BUNDLED.sub('<link rel="stylesheet" href="home-bundle.css?v=%s">' % digest, html, count=1)
        # أي رابط CSS محلي تاني في الصفحة لازم يتشال — الحزمة فيها محتواه.
        # (لازم نعيد البحث كل مرة: الإزاحة بتتغيّر بعد كل حذف، والحذف بإزاحة
        # قديمة بيقطع سطور تانية — ده اللي شال canonical من الرئيسية.)
        while True:
            hit = None
            for m in LINK.finditer(new):
                q = local_path(m.group(1))
                # (٢ يناير ٢٠٢٧) الحزمة نفسها ملف .css موجود — من غير السطر ده
                # الحلقة بتشيل الرابط اللي لسه كتبته، فالصفحة تطلع بلا أي CSS.
                if q == OUT:
                    continue
                if q.endswith('.css') and os.path.exists(q):
                    hit = m
                    break
            if not hit:
                break
            new = new[:hit.start()] + new[hit.end():]
        new = re.sub(r'\n{2,}', '\n', new)
    else:
        first = LINK.search(html)
        if not first:
            print('مفيش روابط CSS في %s' % PAGE)
            return 1
        links = list(LINK.finditer(html))
        # استبدل كل روابط CSS المحلية بسطر واحد مكان أول واحد
        new = html
        for m in reversed(links):
            p = local_path(m.group(1))
            if p.endswith('.css') and os.path.exists(p):
                new = new[:m.start()] + ('' if m is not links[0] else '<link rel="stylesheet" href="home-bundle.css?v=%s">' % digest) + new[m.end():]
        new = re.sub(r'\n{2,}(<link rel="stylesheet")', r'\n\1', new)
    if new != html:
        io.open(PAGE, 'w', encoding='utf-8').write(new)
    print('bundle: %s (%d بايت · %d ملف · v=%s)' % (OUT, len(body), len(used), digest))
    return 0


if __name__ == '__main__':
    sys.exit(main())
