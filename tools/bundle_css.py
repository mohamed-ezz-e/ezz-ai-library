#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يحوّل روابط CSS الكتيرة في كل صفحة لملف واحد (طلب واحد بدل ٨).

السبب (١ يناير ٢٠٢٧): الرئيسية كانت بتحمّل ٨ ملفات CSS مانعة للرسم = ~٣٫٦ ثانية
محاكاة على الموبايل، وLighthouse أعطاها ٧٠. الملفات نفسها ١٢٨KB، فالمشكلة عدد
الطلبات المتسلسلة مش الحجم.

الطريقة: لكل صفحة، نقرا روابط `<link rel="stylesheet">` بالترتيب، نجمّع محتوى
الملفات في `assets/css-<hash>.css` (الاسم من المحتوى = كسر كاش تلقائي)، ونستبدل
الوسوم بوسم واحد. الترتيب محفوظ، و@import بيتصعّد لأول الملف، وurl() النسبية
بتتحوّل لمسار من الجذر (الـbundle ساكن في /assets/).

**مهم للـidempotency:** مولّدات السلسلة بتحقن روابط فردية في كل تشغيل. فلو
الصفحة عندها bundle، بنشيل أي لينك فردي لملف موجود جواه. ولو ظهر ملف جديد مش
جواه، بنعيد بناء الـbundle = المحتوى القديم + الملف الجديد (مش بنتجاهله)، عشان
تشغيل تاني يطلّع نفس الشجرة بالظبط.
"""
import hashlib
import io
import os
import re
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
CHECK = '--check' in sys.argv

LINK = re.compile(r'<link\b[^>]*>', re.I)
ATTR = re.compile(r'(\w[\w-]*)\s*=\s*"([^"]*)"')
IMPORT = re.compile(r'@import\s+[^;]+;', re.I)
URL = re.compile(r"""url\(\s*(['"]?)([^)'"]+)\1\s*\)""", re.I)
IMP = re.compile(r"""@import\s+(['"])([^'"]+)\1\s*;""", re.I)
MARK = re.compile(r'==== ([^\s=]+\.css) ====')

SKIP_DIRS = {'.git', 'tmp', 'node_modules', 'assets'}


def pages():
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith('.')]
        for f in sorted(files):
            if f.endswith('.html'):
                yield os.path.join(base, f)


def _root(p):
    p = p.strip()
    if p.startswith(('./', '../')):
        p = p.lstrip('.')
    return p if p.startswith('/') else '/' + p


def rebase(txt):
    def u(m):
        q, path = m.group(1), m.group(2)
        if path.startswith(('http:', 'https:', 'data:', '//', '#', '/')):
            return m.group(0)
        return 'url(%s%s%s)' % (q, _root(path), q)

    def i(m):
        q, path = m.group(1), m.group(2)
        if path.startswith(('http:', 'https:', '//', '/')):
            return m.group(0)
        return '@import %s%s%s;' % (q, _root(path), q)

    return IMP.sub(i, URL.sub(u, txt))


def css_refs(html, page):
    """(روابط فردية, href الـbundle أو None)."""
    out, bundle_href = [], None
    for m in LINK.finditer(html):
        a = dict(ATTR.findall(m.group(0)))
        if a.get('rel', '').lower() != 'stylesheet':
            continue
        if a.get('media', 'all').lower() not in ('all', 'screen', ''):
            continue
        href = a.get('href', '')
        if not href or href.startswith(('http:', 'https:', '//', 'data:')):
            continue
        if 'assets/css-' in href:
            bundle_href = href
            continue
        clean = href.split('?')[0].split('#')[0]
        rel = clean.lstrip('/') if clean.startswith('/') else os.path.normpath(os.path.join(os.path.dirname(page), clean))
        out.append((m.start(), m.end(), rel, href))
    return out, bundle_href


def _chunks(paths):
    imports, body = [], []
    for p in paths:
        if not os.path.exists(p):
            continue
        txt = rebase(io.open(p, encoding='utf-8', errors='replace').read())
        for im in IMPORT.findall(txt):
            if im not in imports:
                imports.append(im)
        body.append('/* ==== %s ==== */\n%s' % (os.path.basename(p), txt))
    return imports, body


def build(paths, prefix_content=None):
    imports, body = _chunks(paths)
    parts = [prefix_content] if prefix_content else []
    content = '\n'.join(imports) + '\n' + '\n'.join(body + parts)
    h = hashlib.sha1(content.encode('utf-8')).hexdigest()[:10]
    return 'css-%s.css' % h, content


def strip(html, refs):
    out = html
    for (a, b, _r, _h) in reversed(refs):
        out = out[:a] + out[b:]
    return re.sub(r'\n[ \t]*\n(?=[ \t]*<link rel="stylesheet")', '\n', out)


def main():
    os.makedirs(os.path.join(ROOT, 'assets'), exist_ok=True)
    bundles, changed = {}, 0
    for page in pages():
        html = io.open(page, encoding='utf-8', errors='replace').read()
        page_dir = os.path.dirname(page)
        refs, bundle_href = css_refs(html, page)
        if not refs:
            continue
        old_content, inside, btag = None, set(), None
        if bundle_href:
            bpath = os.path.normpath(os.path.join(page_dir, bundle_href.split('?')[0]))
            if os.path.exists(bpath):
                old_content = io.open(bpath, encoding='utf-8', errors='replace').read()
                inside = set(MARK.findall(old_content))
            else:
                bundle_href = None
        if bundle_href and inside:
            keep = [r for r in refs if os.path.basename(r[2]) not in inside]
            if not keep:
                out = strip(html, refs)
                if out != html:
                    if not CHECK:
                        io.open(page, 'w', encoding='utf-8').write(out)
                    changed += 1
                continue
            name, content = build([os.path.join(ROOT, r[2]) for r in keep], prefix_content=old_content)
        else:
            if len(refs) < 2:
                continue
            name, content = build([os.path.join(ROOT, r[2]) for r in refs])
        bundles[name] = content
        rel = os.path.relpath(os.path.join(ROOT, 'assets', name), page_dir).replace(os.sep, '/')
        if not rel.startswith(('.', '/')):
            rel = './' + rel
        out = strip(html, refs)
        if bundle_href:
            out = re.sub(r'(<link[^>]*rel="stylesheet"[^>]*href=")[^"]*(")',
                         lambda m: m.group(1) + rel + m.group(2), out, count=1)
        else:
            line_start = html.rfind('\n', 0, refs[0][0]) + 1
            indent = html[line_start:refs[0][0]]
            out = out[:refs[0][0]] + '%s<link rel="stylesheet" href="%s">' % (indent, rel) + out[refs[0][0]:]
        if out != html:
            if not CHECK:
                io.open(page, 'w', encoding='utf-8').write(out)
            changed += 1
    for name, content in bundles.items():
        fp = os.path.join(ROOT, 'assets', name)
        if CHECK:
            if not os.path.exists(fp):
                print('MISSING bundle %s' % name)
                return 1
        else:
            io.open(fp, 'w', encoding='utf-8').write(content)
    print('bundle_css: %d صفحة اتجمّعت · %d ملف bundle' % (changed, len(bundles)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
