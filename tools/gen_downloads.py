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




def open_data():
    """البيانات المفتوحة: ملفات JSON/CSV بتتولّد من الفهرس، مش مكتوبة بالإيد.

    الحجم والعدد بيتقاسوا من الملف نفسه — لو الملف اتولّد في نفس الـchain قبل
    الخطوة دي، الأرقام هنا هي أرقامه الحقيقية.
    """
    path = os.path.join('data', 'open-data.json')
    if not os.path.exists(path):
        return ''
    data = json.load(io.open(path, encoding='utf-8'))
    cards = []
    for f in data.get('files') or []:
        p = f['path']
        size = human(os.path.getsize(p)) if os.path.exists(p) else ''
        count = None
        if p.endswith('.json'):
            try:
                count = json.load(io.open(p, encoding='utf-8')).get('count')
            except (OSError, ValueError):
                count = None
        meta = [f.get('kind', 'ملف')]
        if count:
            meta.append('%d سجل' % count)
        if size:
            meta.append(size)
        cards.append("""
    <article class="dl-file">
      <div class="dl-ic">{kind}</div>
      <div class="dl-t"><h3>{name}</h3><div class="dl-meta">{meta}</div>
      <p class="dl-desc">{desc}</p></div>
      <a class="dl-btn" href="/{path}" download>نزّل الملف</a>
    </article>""".format(kind=f.get('kind', 'ملف'), name=f['name'], meta=' · '.join(meta),
                         desc=f['desc'], path=p))
    return """
  <section class="dl-open">
    <h2>البيانات المفتوحة</h2>
    <p class="dl-intro">فهرس المكتبة كله متاح للباحثين والمطورين كملفات JSON وCSV، بمعيار Dublin Core للفهرسة. الملفات بتتولّد آليًا من نفس بيانات الموقع، فالأرقام فيها هي أرقام المكتبة النهاردة.</p>
    %s
    <div class="dl-elems">
      <b>الـ١٥ عنصر بتوع Dublin Core، كلهم موجودين في كل سجل:</b>
      <ul class="dl-dc-list">
        <li><code>title</code><span>اسم المورد</span></li>
        <li><code>creator</code><span>المنشئ الأصلي</span></li>
        <li><code>subject</code><span>القسم والتصنيف والوسوم</span></li>
        <li><code>description</code><span>الوصف</span></li>
        <li><code>publisher</code><span>ناشر السجل</span></li>
        <li><code>contributor</code><span>مين راجعه</span></li>
        <li><code>date</code><span>تاريخ الإضافة</span></li>
        <li><code>type</code><span>نوع المورد</span></li>
        <li><code>format</code><span>صيغة الملف</span></li>
        <li><code>identifier</code><span>الرابط الرسمي</span></li>
        <li><code>source</code><span>صفحة الدليل</span></li>
        <li><code>language</code><span>اللغة</span></li>
        <li><code>relation</code><span>علاقة بمورد تاني</span></li>
        <li><code>coverage</code><span>النطاق الجغرافي</span></li>
        <li><code>rights</code><span>حدود الاستخدام</span></li>
      </ul>
      <p style="margin:.7rem 0 0">العنصر اللي قيمته <code>null</code> معناها إن الحقل ده مش مسجّل عندنا
      (زي <code>creator</code> و<code>format</code>) — مش صفر ومش قيمة مخترعة. مفتاح
      <code>elements</code> جوه ملف JSON بيقول كل عنصر جاله من فين، وحقول حالة الرابط وتصنيف
      المجانية مسبوقة بـ<code>ezz:</code> لأنها امتداد محلي مش عنصر قياسي.</p>
    </div>
  </section>
""" % ''.join(cards)


PREFIX = r'''<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8"><meta name="google" content="notranslate">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; font-src 'self' data:; img-src 'self' data:; connect-src 'self' https://abacus.jasoncameron.dev; frame-ancestors 'self'; base-uri 'self'; form-action 'self'; object-src 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>التحميلات — مكتبة عز للذكاء الاصطناعي</title>
<meta name="description" content="ملفات جاهزة من إنتاج مكتبة عز للذكاء الاصطناعي: قوالب ونماذج تقدر تحمّلها وتستخدمها فورًا، وكل ملف مختوم باسم المكتبة ورابطها.">
<meta name="theme-color" content="#0A1A33">
<link rel="canonical" href="https://ezz-library.pages.dev/downloads/">
<link rel="icon" href="/logo.svg" type="image/svg+xml">
  <link rel="preload" href="/fonts/SLXVc1nY6HkvangtZmpQdkhzfH5lkSscQyyS4J0.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/fonts.css">
<link rel="stylesheet" href="/style.css">
<style>
.dl-wrap{max-width:900px;margin:0 auto;padding:28px 16px 60px}
.dl-wrap h1{font-size:26px;margin:0 0 8px;color:var(--text-strong)}
.dl-intro{color:var(--text-muted);line-height:1.9;margin:0 0 22px}
.dl-card{background:var(--bg-surface);border:1px solid #E3E8EF;border-radius:18px;padding:20px;margin-bottom:18px;box-shadow:0 8px 26px rgba(10,26,51,.06)}
.dl-row{display:flex;gap:16px;align-items:center;flex-wrap:wrap}
.dl-ic{width:52px;height:52px;border-radius:12px;background:#0A1A33;color:#C8A45C;display:grid;place-items:center;font-weight:700;font-size:13px}
.dl-t{flex:1 1 200px}.dl-t h2{margin:0;font-size:19px;color:var(--text-strong)}
.dl-meta{color:var(--text-muted);font-size:13.5px;margin-top:4px}
.dl-btn{margin-inline-start:auto;background:#0A1A33;color:#fff;border-radius:11px;padding:11px 18px;font-weight:700;font-size:15px;text-decoration:none}
.dl-desc{color:#3A4A66;line-height:1.9;margin:14px 0 0;font-size:14.5px}
.dl-stamp{margin-top:16px;padding-top:14px;border-top:1px dashed #E3E8EF;display:flex;gap:14px;align-items:center}
.dl-stamp img{border:1px solid #E3E8EF;border-radius:10px;padding:5px;background:var(--bg-surface)}
.dl-stamp b{display:block;font-size:16px;color:var(--text-strong)}
.dl-stamp span{color:var(--text-muted);font-size:14px}
.dl-note{color:var(--text-gold);font-size:13px;margin-top:5px}
.dl-open{margin-top:34px}
.dl-open h2{font-size:20px;margin:0 0 6px;color:var(--text-strong)}
.dl-open .dl-intro{margin:0 0 16px}
.dl-file{display:flex;gap:14px;align-items:center;flex-wrap:wrap;background:var(--bg-surface);border:1px solid #E3E8EF;border-radius:14px;padding:14px 16px;margin-bottom:12px}
.dl-file .dl-ic{width:46px;height:46px;border-radius:10px;font-size:12px}
.dl-file .dl-t h3{margin:0;font-size:16px;color:var(--text-strong)}
.dl-file .dl-desc{margin:6px 0 0;font-size:13.5px}
.dl-file .dl-btn{margin-inline-start:auto;font-size:14px;padding:9px 15px}
.dl-elems{margin:14px 0 0;padding:14px 16px;border:1px dashed #E3E8EF;border-radius:14px;color:#3A4A66;font-size:13.5px;line-height:1.9}
.dl-dc-list{list-style:none;margin:.6rem 0 0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:.35rem .8rem}
.dl-dc-list li{display:flex;gap:.45rem;align-items:baseline}
.dl-dc-list code{min-width:88px;text-align:left}
.dl-dc-list span{font-size:12.5px;color:#5B6B80}
.dl-elems code{background:#F3F5F9;border-radius:5px;padding:1px 5px;font-size:12.5px;direction:ltr;display:inline-block}

html[data-theme="dark"] .dl-elems{background:#0F1A2C;border-color:rgba(255,255,255,.14);color:#C3CEE0}
html[data-theme="dark"] .dl-elems code{background:#1A2740;color:#E9EEF7}
html[data-theme="dark"] .dl-dc-list code{background:#1A2740;color:#E9EEF7}
html[data-theme="dark"] .dl-dc-list span{color:#A9B6C9}
</style>
<link rel="stylesheet" href="/soc.css"><link rel="manifest" href="/manifest.webmanifest">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
</head>
<body data-page="downloads">
<a class="skip" href="#main">تخطي إلى المحتوى</a>
<header class="hdr"><div class="wrap hdr-in"><a class="brand" href="/index.html"><img src="/logo.svg" alt="" width="40" height="40"><span class="brand-t"><strong>مكتبة عز <span>الشاملة</span></strong><small>التحميلات</small></span></a></div></header><nav class="soc" data-ezz-follow aria-label="تابعنا على قنوات المكتبة">
  <div class="soc-in">
    <span class="soc-ttl">تابعنا</span>
    <a class="soc-b soc-b--tg" href="https://t.me/Ezz_library" target="_blank" rel="noopener noreferrer" aria-label="قناة مكتبة عز على تليجرام"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false"><path fill="currentColor" d="M11.944 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0a12 12 0 0 0-.056 0zm4.962 7.224c.1-.002.321.023.465.14a.506.506 0 0 1 .171.325c.016.093.036.306.02.472-.18 1.898-.962 6.502-1.36 8.627-.168.9-.499 1.201-.82 1.23-.696.065-1.225-.46-1.9-.902-1.056-.693-1.653-1.124-2.678-1.8-1.185-.78-.417-1.21.258-1.91.177-.184 3.247-2.977 3.307-3.23.007-.032.014-.15-.056-.212s-.174-.041-.249-.024c-.106.024-1.793 1.14-5.061 3.345-.48.33-.913.49-1.302.48-.428-.008-1.252-.241-1.865-.44-.752-.245-1.349-.374-1.297-.789.027-.216.325-.437.893-.663 3.498-1.524 5.83-2.529 6.998-3.014 3.332-1.386 4.025-1.627 4.476-1.635z"/></svg><span>تليجرام</span></a>
    <a class="soc-b soc-b--fb" href="https://www.facebook.com/people/%D9%85%D9%83%D8%AA%D8%A8%D8%A9-%D8%B9%D8%B2-%D9%84%D9%84%D8%B0%D9%83%D8%A7%D8%A1-%D8%A7%D9%84%D8%A7%D8%B5%D8%B7%D9%86%D8%A7%D8%B9%D9%89/61597504927658/" target="_blank" rel="noopener noreferrer" aria-label="صفحة مكتبة عز على فيسبوك"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false"><path fill="currentColor" d="M9.101 23.691v-7.98H6.627v-3.667h2.474v-1.58c0-4.085 1.848-5.978 5.858-5.978.401 0 .955.042 1.468.103a8.68 8.68 0 0 1 1.141.195v3.325a8.623 8.623 0 0 0-.653-.036 26.805 26.805 0 0 0-.733-.009c-.707 0-1.259.096-1.675.309a1.686 1.686 0 0 0-.679.622c-.258.42-.374.995-.374 1.752v1.297h3.919l-.386 2.103-.287 1.564h-3.246v8.245C19.396 23.238 24 18.179 24 12.044c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.628 3.874 10.35 9.101 11.647Z"/></svg><span>صفحة فيسبوك</span></a>
    <a class="soc-b soc-b--grp" href="https://www.facebook.com/groups/2669027500204753/" target="_blank" rel="noopener noreferrer" aria-label="مجموعة مكتبة عز على فيسبوك"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false"><path fill="currentColor" d="M9.101 23.691v-7.98H6.627v-3.667h2.474v-1.58c0-4.085 1.848-5.978 5.858-5.978.401 0 .955.042 1.468.103a8.68 8.68 0 0 1 1.141.195v3.325a8.623 8.623 0 0 0-.653-.036 26.805 26.805 0 0 0-.733-.009c-.707 0-1.259.096-1.675.309a1.686 1.686 0 0 0-.679.622c-.258.42-.374.995-.374 1.752v1.297h3.919l-.386 2.103-.287 1.564h-3.246v8.245C19.396 23.238 24 18.179 24 12.044c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.628 3.874 10.35 9.101 11.647Z"/></svg><span>المجموعة</span></a>
    <a class="soc-b soc-b--yt" href="https://www.youtube.com/@ezzlibrary" target="_blank" rel="noopener noreferrer" aria-label="قناة مكتبة عز على يوتيوب"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false"><path fill="currentColor" d="M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z"/></svg><span>يوتيوب</span></a>
    <a class="soc-b soc-b--tt" href="https://www.tiktok.com/@ezzlibrary" target="_blank" rel="noopener noreferrer" aria-label="حساب مكتبة عز على تيك توك"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false"><path fill="currentColor" d="M12.525.02c1.31-.02 2.61-.01 3.91-.02.08 1.53.63 3.09 1.75 4.17 1.12 1.11 2.7 1.62 4.24 1.79v4.03c-1.44-.05-2.89-.35-4.2-.97-.57-.26-1.1-.59-1.62-.93-.01 2.92.01 5.84-.02 8.75-.08 1.4-.54 2.79-1.35 3.94-1.31 1.92-3.58 3.17-5.91 3.21-1.43.08-2.86-.31-4.08-1.03-2.02-1.19-3.44-3.37-3.65-5.71-.02-.5-.03-1-.01-1.49.18-1.9 1.12-3.72 2.58-4.96 1.66-1.44 3.98-2.13 6.15-1.72.02 1.48-.04 2.96-.04 4.44-.99-.32-2.15-.23-3.02.37-.63.41-1.11 1.04-1.36 1.75-.21.51-.15 1.07-.14 1.61.24 1.64 1.82 3.02 3.5 2.87 1.12-.01 2.19-.66 2.77-1.61.19-.33.4-.67.41-1.06.1-1.79.06-3.57.07-5.36.01-4.03-.01-8.05.02-12.07z"/></svg><span>تيك توك</span></a>
    <a class="soc-b soc-b--ig" href="https://www.instagram.com/ezzailibrary" target="_blank" rel="noopener noreferrer" aria-label="حساب مكتبة عز على إنستجرام"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false"><path fill="currentColor" d="M7.0301.084c-1.2768.0602-2.1487.264-2.911.5634-.7888.3075-1.4575.72-2.1228 1.3877-.6652.6677-1.075 1.3368-1.3802 2.127-.2954.7638-.4956 1.6365-.552 2.914-.0564 1.2775-.0689 1.6882-.0626 4.947.0062 3.2586.0206 3.6671.0825 4.9473.061 1.2765.264 2.1482.5635 2.9107.308.7889.72 1.4573 1.388 2.1228.6679.6655 1.3365 1.0743 2.1285 1.38.7632.295 1.6361.4961 2.9134.552 1.2773.056 1.6884.069 4.9462.0627 3.2578-.0062 3.668-.0207 4.9478-.0814 1.28-.0607 2.147-.2652 2.9098-.5633.7889-.3086 1.4578-.72 2.1228-1.3881.665-.6682 1.0745-1.3378 1.3795-2.1284.2957-.7632.4966-1.636.552-2.9124.056-1.2809.0692-1.6898.063-4.948-.0063-3.2583-.021-3.6668-.0817-4.9465-.0607-1.2797-.264-2.1487-.5633-2.9117-.3084-.7889-.72-1.4568-1.3876-2.1228C21.2982 1.33 20.628.9208 19.8378.6165 19.074.321 18.2017.1197 16.9244.0645 15.6471.0093 15.236-.005 11.977.0014 8.718.0076 8.31.0215 7.0301.0839m.1402 21.6932c-1.17-.0509-1.8053-.2453-2.2287-.408-.5606-.216-.96-.4771-1.3819-.895-.422-.4178-.6811-.8186-.9-1.378-.1644-.4234-.3624-1.058-.4171-2.228-.0595-1.2645-.072-1.6442-.079-4.848-.007-3.2037.0053-3.583.0607-4.848.05-1.169.2456-1.805.408-2.2282.216-.5613.4762-.96.895-1.3816.4188-.4217.8184-.6814 1.3783-.9003.423-.1651 1.0575-.3614 2.227-.4171 1.2655-.06 1.6447-.072 4.848-.079 3.2033-.007 3.5835.005 4.8495.0608 1.169.0508 1.8053.2445 2.228.408.5608.216.96.4754 1.3816.895.4217.4194.6816.8176.9005 1.3787.1653.4217.3617 1.056.4169 2.2263.0602 1.2655.0739 1.645.0796 4.848.0058 3.203-.0055 3.5834-.061 4.848-.051 1.17-.245 1.8055-.408 2.2294-.216.5604-.4763.96-.8954 1.3814-.419.4215-.8181.6811-1.3783.9-.4224.1649-1.0577.3617-2.2262.4174-1.2656.0595-1.6448.072-4.8493.079-3.2045.007-3.5825-.006-4.848-.0608M16.953 5.5864A1.44 1.44 0 1 0 18.39 4.144a1.44 1.44 0 0 0-1.437 1.4424M5.8385 12.012c.0067 3.4032 2.7706 6.1557 6.173 6.1493 3.4026-.0065 6.157-2.7701 6.1506-6.1733-.0065-3.4032-2.771-6.1565-6.174-6.1498-3.403.0067-6.156 2.771-6.1496 6.1738M8 12.0077a4 4 0 1 1 4.008 3.9921A3.9996 3.9996 0 0 1 8 12.0077"/></svg><span>إنستجرام</span></a>
  </div>
</nav>

<main class="dl-wrap" id="main">
  <h1>التحميلات</h1>
  <p class="dl-intro">ملفات جاهزة من إنتاج المكتبة — قوالب ونماذج تقدر تحمّلها وتستخدمها على طول. كل ملف مختوم باسم المكتبة ورابطها في تذييل كل صفحة، والاسم والرابط مسجّلين في وصف الملف نفسه كمان.</p>
'''

SUFFIX = r'''
  <p class="dl-intro" style="margin-top:26px;font-size:13.5px">الملفات المستضافة على مواقع تانية (زي كتب الوزارة والمصادر الخارجية) مش بتتعدل — الاسم بيتحط على صفحتنا اللي بتوصفها، مش على الملف نفسه.</p>
</main>
<script src="/count.js"></script>
<script src="/a11y.js" defer></script>
<script src="/pwa.js" defer></script>
</body>
</html>
'''


def build():
    data = json.load(io.open('data/downloads.json', encoding='utf-8'))
    cards = ''.join(card(i) for i in data['files'])
    # القالب مأخوذ حرفيًا من الصفحة المنشورة: أي تغيير في الـhead/الستايل/شريط القنوات
    # أو التوكنز لازم يتعمل هنا كمان، وإلا تشغيل المولّد بيرجّع الصفحة لنسخة قديمة.
    return PREFIX + cards + open_data() + SUFFIX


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
        op = os.path.join('data', 'open-data.json')
        if os.path.exists(op):
            for f in json.load(io.open(op, encoding='utf-8')).get('files') or []:
                if '/' + f['path'] not in old:
                    missing.append('open data: %s' % f['path'])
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
