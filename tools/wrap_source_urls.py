#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يلفّ أي رابط ظاهر في نصوص المكتبة في <a class="src-url"> بنص مقروء.

المشكلة: صفحات المكتبة فيها روابط ظاهرة كنص — إما رابط كامل، أو مسار مشفّر زي
ar.wikisource.org/wiki/%D9%83... — والطويل منها بيخرج بره الكارت أو بيلتف ست سبع
سطور مش مقروءة.

الحل: كل رابط في نص ظاهر (مش جوّه <a> أصلاً، ومش جوّه script/style) يتحوّل لعنصر
<a class="src-url">: الـhref فيه الرابط الكامل، والـtitle فيه الرابط الكامل، والنص
الظاهر اسم مقروء — أقرب <h3> في نفس المقال، وإلا اسم الجهة من الخريطة، وإلا الدومين.
وكمان أي <a> نصّه مسار مشفّر بيتصلّح بنفس المنطق.

    python3 tools/wrap_source_urls.py .            # يصلّح ويكتب
    python3 tools/wrap_source_urls.py . --check    # يفحص بس ويفشل لو فيه %D8/%D9 ظاهر
"""
import glob
import io
import os
import re
import sys

LABELS = {
    'digital.gov.eg': 'بوابة مصر الرقمية',
    'moe.gov.eg': 'وزارة التربية والتعليم',
    'moj.gov.eg': 'وزارة العدل',
    'mfa.gov.eg': 'وزارة الخارجية',
    'moi.gov.eg': 'وزارة الداخلية',
    'labour.gov.eg': 'وزارة العمل',
    'egywork.labour.gov.eg': 'وزارة العمل',
    'media.mof.gov.eg': 'وزارة المالية',
    'maharatech.gov.eg': 'منصة مهارات مصر',
    'investinegypt.gov.eg': 'الهيئة العامة للاستثمار والمناطق الحرة',
    'gafi.gov.eg': 'الهيئة العامة للاستثمار والمناطق الحرة',
    'ncpd.gov.eg': 'المجلس القومي للسكان',
    'sis.gov.eg': 'بوابة هيئة الاستعلامات',
    'moss.gov.eg': 'موقع وزارة التضامن الاجتماعي',
    'digital.gov.eg': 'بوابة مصر الرقمية',
    'dspace.id.com.eg': 'مستودع الأبحاث',
    'archive.org': 'أرشيف الإنترنت',
    'ar.wikisource.org': 'ويكي مصدر',
    'www.safahat.org': 'صفحات',
    'www.gutenberg.org': 'مشروع جوتنبرج',
    'standardebooks.org': 'Standard Ebooks',
    'www.noor-book.com': 'مكتبة نور',
    'gamma.app': 'gamma.app',
    'sdgacademy.org': 'SDG Academy',
    'www.projectmanager.com': 'ProjectManager',
    'www.microsoft.com': 'مايكروسوفت',
    'www.netacad.com': 'Cisco NetAcad',
    'www.khanacademy.org': 'Khan Academy',
    'github.com': 'GitHub',
    'almanarah.org': 'المنارة',
}

URL = re.compile(r'''(?:https?://|www\.)[^\s<>"'\u060c]+|(?:[a-z0-9-]+\.)+[a-z]{2,}/[^\s<>"'\u060c]*''')
PCT = re.compile(r'%[Dd][89]')
TRAIL = ').,;\u060c:]'
SKIP = re.compile(r'(?is)<(script|style|pre|code)\b.*?</\1>')
H3 = re.compile(r'(?is)<h3\b[^>]*>(.*?)</h3>')
ANCHOR = re.compile(r'(?is)(<a\b[^>]*>)(.*?)(</a>)')


def domain_of(url):
    m = re.match(r'(?:https?://)?([^/\s]+)', url or '')
    host = m.group(1).lower() if m else ''
    return host[4:] if host.startswith('www.') else host


def label_for(url):
    d = domain_of(url)
    if d in LABELS:
        return LABELS[d]
    if d.endswith('.gov.eg'):
        return 'موقع حكومي مصري'
    return d


def label_near(html, pos, href):
    # اسم المصدر من الدومين — عشان مايتكررش عنوان البطاقة كأنه مصدر
    return label_for(href)


def fix_anchor_labels(html):
    n = 0

    def repl(m):
        nonlocal n
        open_tag, inner, close_tag = m.group(1), m.group(2), m.group(3)
        text = re.sub(r'<[^>]+>', '', inner).strip()
        if not text:
            return m.group(0)
        hm0 = re.search(r'href="([^"]+)"', open_tag)
        host0 = re.sub(r'^https?://', '', hm0.group(1)).split('/')[0].replace('www.', '') if hm0 else ''
        # نص الـ<a> اللي هو الدومين نفسه (مش رابط كامل) بيتعامل كرابط عاري كمان
        domain_text = bool(host0) and text.strip().rstrip('/').replace('www.', '').split('/')[0] == host0
        if not (PCT.search(text) or re.match(r'^(https?://|www\.)', text) or domain_text):
            return m.group(0)
        hm = re.search(r'href="([^"]+)"', open_tag)
        href = hm.group(1) if hm else ''
        label = label_near(html, m.start(), href) if href else ''
        if not label:
            return m.group(0)
        if 'title=' not in open_tag and href:
            open_tag = open_tag[:-1] + ' title="%s">' % href
        n += 1
        return open_tag + label + close_tag

    return ANCHOR.sub(repl, html), n


def wrap_bare(html):
    pieces = []
    last = 0
    for m in SKIP.finditer(html):
        pieces.append((html[last:m.start()], False))
        pieces.append((m.group(0), True))
        last = m.end()
    pieces.append((html[last:], False))

    out = []
    n = 0
    offset = 0
    for chunk, skip in pieces:
        if skip:
            out.append(chunk)
            offset += len(chunk)
            continue
        depth = 0
        for part in re.split(r'(<[^>]+>)', chunk):
            if part.startswith('<'):
                if re.match(r'(?i)<a\b', part):
                    depth += 1
                elif re.match(r'(?i)</a>', part):
                    depth = max(0, depth - 1)
                out.append(part)
                offset += len(part)
                continue
            if depth or not part.strip():
                out.append(part)
                offset += len(part)
                continue

            def repl(m, base=offset):
                nonlocal n
                url = m.group(0)
                tail = ''
                while url and url[-1] in TRAIL:
                    tail = url[-1] + tail
                    url = url[:-1]
                if '%' not in url and '/' not in url:
                    return m.group(0)
                href = url if url.startswith('http') else 'https://' + url
                n += 1
                return ('<a class="src-url" href="%s" title="%s" target="_blank" rel="noopener">%s</a>%s'
                        % (href, href, label_near(html, base + m.start(), href), tail))

            new = URL.sub(repl, part)
            out.append(new)
            offset += len(part)
    return ''.join(out), n


def visible_pct(html):
    stripped = SKIP.sub('', html)
    c = 0
    for part in re.split(r'(<[^>]+>)', stripped):
        if not part.startswith('<') and PCT.search(part):
            c += 1
    return c


def files():
    found = []
    for pat in ('laws/index.html', 'laws/*/index.html', 'r/*.html', 'catalog/s/*.html',
                'law/*.html', 'islamic/*.html', 'lit/*.html', 'life/*.html', 'edu/*.html'):
        found.extend(glob.glob(pat))
    return sorted(set(found))


def main(argv):
    root = '.'
    for a in argv[1:]:
        if not a.startswith('--'):
            root = a
    check = '--check' in argv
    os.chdir(root)
    total = touched = bad = 0
    for path in files():
        try:
            html = io.open(path, encoding='utf-8').read()
        except Exception:
            continue
        if check:
            # في وضع الفحص بنقيس الملف زي ما هو — مش النسخة المُصلَّحة.
            # (كان بيقيس النسخة المُصلَّحة فالفحص مايفشلش أبدًا: بوابة بتطمّن غلط.)
            left = visible_pct(html)
            if left:
                bad += left
                print('  %s — %d نص مشفّر ظاهر' % (path, left))
            continue
        new, n = wrap_bare(html)
        new, n2 = fix_anchor_labels(new)
        n += n2
        left = visible_pct(new)
        if n:
            total += n
            touched += 1
            io.open(path, 'w', encoding='utf-8').write(new)
        bad += left
    if check:
        if bad:
            print('FAIL: %d نص مشفّر ظاهر' % bad)
            return 1
        print('wrap source urls: مفيش نص مشفّر ظاهر')
        return 0
    print('wrap source urls: %d رابط في %d ملف — باقي %d نص مشفّر' % (total, touched, bad))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
