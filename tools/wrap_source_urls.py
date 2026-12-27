#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يلفّ الروابط العارية في بلوكات المصدر والأدلة في <a class="src-url"> بنص مقروء.

المشكلة: بلوكات ‎.off‎ و‎.src‎ و‎.note‎ فيها أحيانًا رابط خام كنص، والرابط الطويل
بيلتف ست سبع سطور من ‎%D8%A7‎ ومش مقروء.

الحل: الرابط يتحوّل لعنصر ‎<a>‎ — الـhref فيه الرابط الكامل بالحرف، والـtitle فيه
الرابط الكامل، والنص الظاهر اسم مقروء (اسم الجهة أو الدومين). الرابط يفضل في
HTML عادي فالفهرسة بتشوفه. السكربت idempotent: الرابط اللي جوّه ‎<a>‎ بيتساب.

    python3 tools/wrap_source_urls.py .            # يصلّح ويكتب
    python3 tools/wrap_source_urls.py . --check    # يفحص بس ويفشل لو فيه رابط عاري
"""
import glob
import io
import os
import re
import sys

LABELS = {
    'sis.gov.eg': 'بوابة هيئة الاستعلامات',
    'moss.gov.eg': 'موقع وزارة التضامن الاجتماعي',
    'digital.gov.eg': 'بوابة مصر الرقمية',
    'dspace.id.com.eg': 'مستودع الأبحاث — dspace.id.com.eg',
    'archive.org': 'أرشيف الإنترنت',
    'ar.wikisource.org': 'ويكي مصدر',
    'www.safahat.org': 'صفحات',
    'www.gutenberg.org': 'مشروع جوتنبرج',
    'standardebooks.org': 'Standard Ebooks',
    'gamma.app': 'gamma.app',
    'www.noor-book.com': 'مكتبة نور',
    'promptak.blogspot.com': 'promptak.blogspot.com',
    'sdgacademy.org': 'SDG Academy',
    'www.projectmanager.com': 'ProjectManager',
    'www.microsoft.com': 'مايكروسوفت',
    'www.netacad.com': 'Cisco NetAcad',
    'www.khanacademy.org': 'Khan Academy',
    'github.com': 'GitHub',
}

CLASSES = 'off|src|note|hint|rec-arch|rec-foot|rec-meta|rec-desc|rec-note'
BLOCK = re.compile(
    r'(?is)(<(?:div|p|span|li|td|dd|small)\b[^>]*class="[^"]*\b(?:%s)\b[^"]*"[^>]*>)(.*?)(</(?:div|p|span|li|td|dd|small)>)' % CLASSES)
URL = re.compile(r'https?://[^\s<>"\'\u060c]+')
TRAIL = ').,;\u060c:]'
A_TAG = re.compile(r'(?is)<a\b[^>]*>.*?</a>')


def label_for(url):
    host = re.match(r'https?://([^/]+)', url).group(1).lower()
    return LABELS.get(host, host)


def wrap_inner(inner):
    """يلفّ الروابط العارية في نص بلوك واحد. بيرجّع (نص, عدد)."""
    # ما نلمسش اللي جوّه <a> أصلاً
    pieces = []
    pos = 0
    n = 0
    for m in A_TAG.finditer(inner):
        pieces.append((inner[pos:m.start()], False))
        pieces.append((m.group(0), True))
        pos = m.end()
    pieces.append((inner[pos:], False))

    out = []
    for text, is_anchor in pieces:
        if is_anchor or 'http' not in text:
            out.append(text)
            continue

        def repl(m):
            nonlocal n
            url = m.group(0)
            tail = ''
            while url and url[-1] in TRAIL:
                tail = url[-1] + tail
                url = url[:-1]
            if not re.match(r'https?://[^/]+\.[^/]+', url):
                return m.group(0)
            n += 1
            return ('<a class="src-url" href="%s" title="%s" target="_blank" rel="noopener">%s</a>%s'
                    % (url, url, label_for(url), tail))

        out.append(URL.sub(repl, text))
    return ''.join(out), n


def wrap_html(html):
    total = [0]

    def repl(m):
        new_inner, n = wrap_inner(m.group(2))
        total[0] += n
        return m.group(1) + new_inner + m.group(3)

    return BLOCK.sub(repl, html), total[0]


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
    total = touched = 0
    for path in files():
        try:
            html = io.open(path, encoding='utf-8').read()
        except Exception:
            continue
        new, n = wrap_html(html)
        if n:
            total += n
            touched += 1
            if not check:
                io.open(path, 'w', encoding='utf-8').write(new)
    if check:
        if total:
            print('FAIL: فيه %d رابط عاري في %d ملف — شغّل السكربت بدون --check' % (total, touched))
            return 1
        print('wrap source urls: مفيش روابط عارية')
        return 0
    print('wrap source urls: %d رابط في %d ملف' % (total, touched))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
