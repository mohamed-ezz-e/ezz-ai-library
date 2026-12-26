#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build /downloads/ — the page that hands out the library's own files.

Every card carries the file's name, size and a download button, plus the block
that keeps the library's name with the file: name, address and a QR code.
The block exists because a file someone saves or forwards travels without the
page it came from; the page is what carries the name, never the files hosted on
other sites.

    python3 tools/gen_downloads.py            # write downloads/index.html
    python3 tools/gen_downloads.py --check    # fail if the page is out of date

Sizes and page counts come from the files themselves, not from the manifest.
"""
import io
import json
import os
import sys

OUT = 'downloads/index.html'
SITE = 'https://ezz-library.pages.dev'


def human(n):
    return '%.0f كيلوبايت' % (n / 1024.0) if n < 1024 * 1024 else '%.1f ميجابايت' % (n / 1048576.0)


def page_count(path):
    if not path.lower().endswith('.pdf'):
        return None
    try:
        from pypdf import PdfReader
        return len(PdfReader(path).pages)
    except Exception:
        return None


def card(item):
    path = os.path.join('downloads', item['file'])
    size = os.path.getsize(path) if os.path.exists(path) else 0
    pages = page_count(path)
    meta = [item.get('kind', 'ملف')]
    if pages:
        meta.append('%d صفحة' % pages)
    if size:
        meta.append(human(size))
    meta.append('أُضيف %s' % item.get('added', ''))
    return '''
    <article class="dl-card">
      <div class="dl-row">
        <div class="dl-ic">{kind}</div>
        <div class="dl-t"><h2>{name}</h2><div class="dl-meta">{meta}</div></div>
        <a class="dl-btn" href="{file}" download>حمّل الملف</a>
      </div>
      <p class="dl-desc">{desc}</p>
      <div class="dl-stamp">
        <img src="/qr-library.png" alt="QR لرابط المكتبة" width="96" height="96">
        <div><b>مكتبة عز للذكاء الاصطناعي</b><span>ezz-library.pages.dev</span>
        <div class="dl-note">امسح الكود تفتح المكتبة على موبايلك · الملف من إنتاج المكتبة ومختوم باسمها في تذييل كل صفحة</div></div>
      </div>
    </article>'''.format(kind=item.get('kind', 'ملف'), name=item['name'], meta=' · '.join(meta),
                         file=item['file'], desc=item['desc'])


def build():
    data = json.load(io.open('data/downloads.json', encoding='utf-8'))
    cards = ''.join(card(i) for i in data['files'])
    return '''<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; font-src 'self' data:; img-src 'self' data:; connect-src 'self'; frame-ancestors 'self'; base-uri 'self'; form-action 'self'; object-src 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>التحميلات — مكتبة عز للذكاء الاصطناعي</title>
<meta name="description" content="ملفات جاهزة من إنتاج مكتبة عز للذكاء الاصطناعي: قوالب ونماذج تقدر تحمّلها وتستخدمها فورًا، وكل ملف مختوم باسم المكتبة ورابطها.">
<meta name="theme-color" content="#0A1A33">
<link rel="canonical" href="https://ezz-library.pages.dev/downloads/">
<link rel="icon" href="/logo.svg" type="image/svg+xml">
<link rel="stylesheet" href="/fonts.css">
<link rel="stylesheet" href="/style.css">
<style>
.dl-wrap{max-width:900px;margin:0 auto;padding:28px 16px 60px}
.dl-wrap h1{font-size:26px;margin:0 0 8px;color:#0A1A33}
.dl-intro{color:#5A6B85;line-height:1.9;margin:0 0 22px}
.dl-card{background:var(--bg-surface);border:1px solid #E3E8EF;border-radius:18px;padding:20px;margin-bottom:18px;box-shadow:0 8px 26px rgba(10,26,51,.06)}
.dl-row{display:flex;gap:16px;align-items:center;flex-wrap:wrap}
.dl-ic{width:52px;height:52px;border-radius:12px;background:#0A1A33;color:#C8A45C;display:grid;place-items:center;font-weight:700;font-size:13px}
.dl-t{flex:1 1 200px}.dl-t h2{margin:0;font-size:19px;color:#0A1A33}
.dl-meta{color:#5A6B85;font-size:13.5px;margin-top:4px}
.dl-btn{margin-inline-start:auto;background:#0A1A33;color:#fff;border-radius:11px;padding:11px 18px;font-weight:700;font-size:15px;text-decoration:none}
.dl-desc{color:#3A4A66;line-height:1.9;margin:14px 0 0;font-size:14.5px}
.dl-stamp{margin-top:16px;padding-top:14px;border-top:1px dashed #E3E8EF;display:flex;gap:14px;align-items:center}
.dl-stamp img{border:1px solid #E3E8EF;border-radius:10px;padding:5px;background:var(--bg-surface)}
.dl-stamp b{display:block;font-size:16px;color:#0A1A33}
.dl-stamp span{color:#5A6B85;font-size:14px}
.dl-note{color:#8A6A20;font-size:13px;margin-top:5px}
</style>
</head>
<body data-page="downloads">
<a class="skip" href="#main">تخطي إلى المحتوى</a>
<header class="hdr"><div class="wrap hdr-in"><a class="brand" href="/index.html" aria-label="مكتبة عز"><img src="/logo.svg" alt="" width="40" height="40"><span class="brand-t"><strong>مكتبة عز <span>الشاملة</span></strong><small>التحميلات</small></span></a></div></header>
<main class="dl-wrap" id="main">
  <h1>التحميلات</h1>
  <p class="dl-intro">ملفات جاهزة من إنتاج المكتبة — قوالب ونماذج تقدر تحمّلها وتستخدمها على طول. كل ملف مختوم باسم المكتبة ورابطها في تذييل كل صفحة، والاسم والرابط مسجّلين في وصف الملف نفسه كمان.</p>
''' + cards + '''
  <p class="dl-intro" style="margin-top:26px;font-size:13.5px">الملفات المستضافة على مواقع تانية (زي كتب الوزارة والمصادر الخارجية) مش بتتعدل — الاسم بيتحط على صفحتنا اللي بتوصفها، مش على الملف نفسه.</p>
</main>
<script src="/count.js"></script>
<script src="/a11y.js" defer></script>
</body>
</html>
'''


def main(argv):
    check = '--check' in argv
    new = build()
    old = io.open(OUT, encoding='utf-8').read() if os.path.exists(OUT) else ''
    if check:
        # بنقارن الكروت نفسها، مش الصفحة كلها: خطوات تانية في الـchain بتضيف
        # بلوك «تابعنا» ووسوم PWA والعدّاد بعد المولّد، فالمقارنة الكاملة
        # كانت هتفشل دايمًا حتى لو الكروت صح.
        missing = []
        data = json.load(io.open('data/downloads.json', encoding='utf-8'))
        for item in data['files']:
            path = os.path.join('downloads', item['file'])
            size = human(os.path.getsize(path)) if os.path.exists(path) else ''
            for needle in (item['name'], item['file'], size):
                if needle and needle not in old:
                    missing.append('%s: %s' % (item['file'], needle))
        if 'qr-library.png' not in old:
            missing.append('QR block')
        if missing:
            print('FAIL downloads page is out of date: %s' % '; '.join(missing[:5]))
            return 1
        print('PASS downloads page carries every file in data/downloads.json')
        return 0
    io.open(OUT, 'w', encoding='utf-8').write(new)
    print('wrote %s' % OUT)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
