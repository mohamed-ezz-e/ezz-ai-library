#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يحوّل روابط CSS الكتيرة في كل صفحة لملف واحد (طلب واحد بدل ٨).

السبب (١ يناير ٢٠٢٧): الرئيسية كانت بتحمّل ٨ ملفات CSS مانعة للرسم = ~٣٫٦ ثانية
محاكاة على الموبايل، وLighthouse أعطاها ٧٠. الملفات نفسها ١٢٨KB بس، فالمشكلة
مش الحجم — المشكلة عدد الطلبات المتسلسلة.

الطريقة: لكل صفحة، نقرا روابط `<link rel="stylesheet">` بالترتيب، نجمّع محتوى
الملفات في `assets/css-<hash>.css` (الاسم من محتوى الملف: تغيير أي CSS = اسم جديد
= كسر كاش تلقائي)، ونستبدل الوسوم بوسم واحد. ترتيب الملفات بيتحفظ، و@import
بيتصعّد لأول الملف لأن CSS بيلزمها تكون قبل أي قاعدة.

Idempotent: أي صفحة بتشاور على assets/css-*.css بتتخطى.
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

SKIP_DIRS = {'.git', 'tmp', 'node_modules', 'assets'}


def pages():
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith('.')]
        for f in files:
            if f.endswith('.html'):
                yield os.path.join(base, f)


def css_refs(html, page='.'):
    """(start, end, resolved_path) لكل وسم stylesheet محلي بالترتيب."""
    out = []
    for m in LINK.finditer(html):
        tag = m.group(0)
        a = dict(ATTR.findall(tag))
        if a.get('rel', '').lower() != 'stylesheet':
            continue
        if a.get('media', 'all').lower() not in ('all', 'screen', ''):
            continue
        href = a.get('href', '')
        if not href or href.startswith(('http:', 'https:', '//', 'data:')):
            continue
        if 'assets/css-' in href:
            return []  # متجمّعة خلاص
        clean = href.split('?')[0].split('#')[0]
        # المسار النسبي بيتحسب من مجلد الصفحة مش من الجذر: صفحات السجلات بتقول
        # `../brand3.css` — والنسخة الأولى كانت بتدوره في الجذر فتفقده.
        if clean.startswith('/'):
            rel = clean.lstrip('/')
        else:
            rel = os.path.normpath(os.path.join(os.path.dirname(page), clean))
        out.append((m.start(), m.end(), rel, href))
    return out


URL = re.compile(r"""url\(\s*(['"]?)([^)'"]+)\1\s*\)""", re.I)
IMP = re.compile(r"""@import\s+(['"])([^'"]+)\1\s*;""", re.I)


def _root(p):
    p = p.strip()
    if p.startswith(('./', '../')):
        p = p.lstrip('.')
    return p if p.startswith('/') else '/' + p


def rebase(txt):
    """يخلي كل مسار نسبي في CSS من جذر الموقع (الـbundle ساكن في /assets/)."""
    def u(m):
        q, path = m.group(1), m.group(2)
        if path.startswith(('http:', 'https:', 'data:', '//', '#')):
            return m.group(0)
        if path.startswith('/'):
            return m.group(0)
        return 'url(%s%s%s)' % (q, _root(path), q)

    def i(m):
        q, path = m.group(1), m.group(2)
        if path.startswith(('http:', 'https:', '//')):
            return m.group(0)
        return '@import %s%s%s;' % (q, _root(path), q)

    return IMP.sub(i, URL.sub(u, txt))


def build_bundle(paths):
    """concat + @import للأول. يرجّع (اسم الملف, المحتوى)."""
    imports, body = [], []
    for p in paths:
        if not os.path.exists(p):
            continue
        txt = io.open(p, encoding='utf-8', errors='replace').read()
        # الملفات كلها في جذر الريبو، والـbundle في /assets/ — أي url() أو @import
        # نسبي لازم يتحوّل لمسار من الجذر، وإلا الصورة/الخط يتكسر بعد التجميع.
        txt = rebase(txt)
        for im in IMPORT.findall(txt):
            if im not in imports:
                imports.append(im)
        body.append('/* ==== %s ==== */\n%s' % (os.path.basename(p), txt))
    content = '\n'.join(imports) + '\n' + '\n'.join(body)
    h = hashlib.sha1(content.encode('utf-8')).hexdigest()[:10]
    return 'css-%s.css' % h, content


def main():
    os.makedirs(os.path.join(ROOT, 'assets'), exist_ok=True)
    bundles = {}   # name -> content
    changed = 0
    for page in pages():
        html = io.open(page, encoding='utf-8', errors='replace').read()
        refs = css_refs(html, page)
        if len(refs) < 2:
            continue
        page_dir = os.path.dirname(page)
        abs_paths = [os.path.join(ROOT, r[2]) for r in refs]
        name, content = build_bundle(abs_paths)
        bundles[name] = content
        rel = os.path.relpath(os.path.join(ROOT, 'assets', name), page_dir).replace(os.sep, '/')
        if not rel.startswith('.'):
            rel = './' + rel if not rel.startswith('/') else rel
        # المسافة البادئة من أول وسم، عشان السطر يفضل مرتب
        line_start = html.rfind('\n', 0, refs[0][0]) + 1
        indent = html[line_start:refs[0][0]]
        new_tag = '%s<link rel="stylesheet" href="%s">' % (indent, rel)
        out = html
        for (s, e, _r, _h) in reversed(refs):
            out = out[:s] + out[e:]
        out = out[:refs[0][0]] + new_tag + out[refs[0][0]:]
        out = re.sub(r'\n[ \t]*\n(?=[ \t]*<link rel="stylesheet")', '\n', out)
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
