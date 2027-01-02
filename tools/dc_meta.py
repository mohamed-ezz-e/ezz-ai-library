#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dublin Core meta tags على كل صفحة، مش على صفحات السجلات بس.

(٢ يناير ٢٠٢٧) المراجع لاحظ إن الـDC موجود على نوع صفحة واحد من ٤. الأداة دي
بتضيف الـ١٥ عنصر (اللي عندنا منها) لكل صفحة HTML ناقصاها، والقيم كلها من
الصفحة نفسها: العنوان، الوصف، الـcanonical، اللغة، الناشر. مفيش قيمة مخترعة.

  python3 tools/dc_meta.py [root]            # يكتب
  python3 tools/dc_meta.py [root] --check    # يفشل لو صفحة ناقصة
"""
import html
import os
import re
import sys

PUBLISHER = 'مكتبة عز للذكاء الاصطناعي'
SKIP_DIRS = {'.git', '.github', 'node_modules', 'tools', '_public', '.wrangler',
             'data', 'functions', 'tests', 'docs'}
TITLE = re.compile(r'<title>(.*?)</title>', re.S | re.I)
DESC = re.compile(r'<meta\s+name="description"\s+content="([^"]*)"', re.I)
CANON = re.compile(r'<link\s+rel="canonical"\s+href="([^"]*)"', re.I)
HTML_ATTR = re.compile(r'<html[^>]*\blang="([^"]*)"', re.I)


def block(html_text, path):
    t = TITLE.search(html_text)
    title = html.unescape(t.group(1).strip()) if t else ''
    d = DESC.search(html_text)
    desc = html.unescape(d.group(1).strip()) if d else ''
    c = CANON.search(html_text)
    canon = c.group(1).strip() if c else ''
    lang = (HTML_ATTR.search(html_text).group(1) if HTML_ATTR.search(html_text) else 'ar')
    if not title:
        return None
    e = lambda s: html.escape(s, quote=True)
    lines = [
        '<meta name="DC.title" content="%s">' % e(title),
        '<meta name="DC.description" content="%s">' % e(desc or title),
        '<meta name="DC.publisher" content="%s">' % e(PUBLISHER),
        '<meta name="DC.type" content="text">',
        '<meta name="DC.format" content="text/html">',
        '<meta name="DC.language" content="%s">' % e(lang or 'ar'),
    ]
    if canon:
        lines.append('<meta name="DC.identifier" content="%s">' % e(canon))
    return '\n'.join(lines)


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
            if '</head>' not in s or 'http-equiv="refresh"' in s:
                continue
            # (٢ يناير ٢٠٢٧، main) كان بيتخطى أي صفحة فيها DC.title، فالوسوم
            # القديمة قعدت سنين: «1,503 سجلًا مجانيًا في 34 قسمًا» على الرئيسية.
            # بقى يحدّثها من العنوان والوصف الحاليين بدل ما يتخطاها.
            if 'DC.title' in s:
                _b = block(s, p)
                if _b:
                    _s2 = re.sub(r'<meta name="DC\.[a-z]+" content="[^"]*">\s*', '', s)
                    if _b not in _s2:
                        if not check:
                            _s2 = _s2.replace('</head>', _b + '\n</head>', 1)
                            open(p, 'w', encoding='utf-8').write(_s2)
                        bad.append(os.path.relpath(p, root).replace(os.sep, '/'))
                        total += 1
                continue
            total += 1
            b = block(s, p)
            if not b:
                continue
            rel = os.path.relpath(p, root).replace(os.sep, '/')
            bad.append(rel)
            if not check:
                s2 = s.replace('</head>', b + '\n</head>', 1)
                open(p, 'w', encoding='utf-8').write(s2)
    if check:
        print('OK: كل الصفحات فيها Dublin Core (%d صفحة)' % total if not bad
              else 'FAIL: %d صفحة من غير DC (أول ٥: %s)' % (len(bad), ', '.join(bad[:5])))
        return 1 if bad else 0
    print('dc: %d صفحة اتضاف لها Dublin Core (من %d ناقصة)' % (len(bad), total))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else '.'))
