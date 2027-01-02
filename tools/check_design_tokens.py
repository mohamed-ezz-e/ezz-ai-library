#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة التصميم الجديدة (المرحلة صفر) — تقرير، مش blocking لسه.

قاعدتين من قرار محمد (٢ يناير ٢٠٢٧):
  ١. ممنوع `#hex` في أي CSS أو HTML بره `tokens.css` — كل لون توكن.
  ٢. كل صفحة HTML منشورة لازم تحمّل `tokens.css`.

الوضع الافتراضي **تقرير**: بيطبع الأرقام ويرجع ٠. البوابة تبقى blocking لما
main يقول، بـ`--strict`.

    python3 tools/check_design_tokens.py            # تقرير
    python3 tools/check_design_tokens.py --strict    # يفشل لو فيه مخالفة
    python3 tools/check_design_tokens.py --json
"""
import json
import os
import re
import sys

SKIP_DIRS = {'.git', '.github', 'node_modules', 'tools', 'tests', 'docs', '_public',
             '.wrangler', 'fonts', 'img', 'og', 'brand', 'media', 'pagefind'}
HEX = re.compile(r'#[0-9a-fA-F]{3,8}\b')
CSS_COMMENT = re.compile(r'/\*.*?\*/', re.S)
HTML_COMMENT = re.compile(r'<!--.*?-->', re.S)
# هيكس جوه data: URI أو SVG مضمّن مش لون تصميم — بنستثنيهم من العدّ
DATA_URI = re.compile(r'data:[^"\')]{0,4000}', re.S)
TOKENS = 'tokens.css'
OWNER = 'tokens.css'
IMPORT = re.compile(r'@import\s+(?:url\()?["\']?([^"\')\s]+)', re.I)
LINK = re.compile(r'<link[^>]+href="([^"]+\.css[^"]*)"', re.I)


def norm_hex(h):
    """#abc → #aabbcc عشان نعدّ الألوان الفريدة مش مرات الظهور."""
    h = h.lower()
    if len(h) == 4:
        return '#' + ''.join(c * 2 for c in h[1:])
    return h


_CSS_INDEX = {}


def css_path(root, name):
    """أول ملف CSS بالاسم ده في الشجرة — الصفحات بتحمّل نفس الملفات بأسماء مختلفة المسار."""
    if not _CSS_INDEX:
        for base, dirs, files in os.walk(root):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            for f in files:
                if f.endswith('.css') and f not in _CSS_INDEX:
                    _CSS_INDEX[f] = os.path.join(base, f)
    return _CSS_INDEX.get(name)


def imports_of(root, css_rel):
    p = css_path(root, css_rel) or os.path.join(root, css_rel)
    if not os.path.exists(p):
        return set()
    try:
        s = open(p, encoding='utf-8', errors='ignore').read()
    except OSError:
        return set()
    out = set()
    for m in IMPORT.finditer(CSS_COMMENT.sub('', s)):
        u = m.group(1).split('?')[0].lstrip('./')
        out.add(os.path.basename(u))
    return out


def reachable(root, entry, depth=3):
    """كل ملفات CSS اللي بتوصل فعليًا من ملف دخول، عبر @import (بعمق محدود)."""
    seen = set()
    frontier = {os.path.basename(entry)}
    for _ in range(depth):
        nxt = set()
        for c in frontier:
            if c in seen:
                continue
            seen.add(c)
            nxt |= imports_of(root, c) - seen
        frontier = nxt
        if not frontier:
            break
    return seen


def pages(root):
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            if f.endswith('.html') or f.endswith('.css'):
                yield os.path.join(base, f)


TOKEN_DEF = re.compile(r'(--[a-z0-9-]+)\s*:', re.I)


def token_names(root):
    """أسماء التوكنز المعرّفة في tokens.css — أساس الحكم على الملفات المدموجة."""
    p = os.path.join(root, TOKENS)
    if not os.path.exists(p):
        return set()
    return set(n.lower() for n in TOKEN_DEF.findall(open(p, encoding='utf-8', errors='ignore').read()))


def defines_tokens(root, css_name, names):
    """ملف CSS بيعرّف التوكنز جوّه؟ (bundle_css بيدمج tokens.css في home-bundle.css)."""
    if not names:
        return False
    p = css_path(root, css_name)
    if not p:
        return False
    try:
        body = open(p, encoding='utf-8', errors='ignore').read()
    except OSError:
        return False
    have = set(n.lower() for n in TOKEN_DEF.findall(body))
    return len(names & have) >= max(1, int(len(names) * 0.8))


def scan(root):
    _NAMES = token_names(root)
    hex_offenders = {}
    no_tokens = []
    for p in pages(root):
        rel = os.path.relpath(p, root).replace(os.sep, '/')
        try:
            s = open(p, encoding='utf-8', errors='ignore').read()
        except OSError:
            continue
        if p.endswith('.css'):
            body = CSS_COMMENT.sub('', s)
        else:
            body = HTML_COMMENT.sub('', s)
        body = DATA_URI.sub('', body)
        if rel != OWNER:
            n = len(HEX.findall(body))
            if n:
                hex_offenders[rel] = n
        if p.endswith('.html') and 'http-equiv="refresh"' not in s:
            # التغطية الفعلية: توكنز بتوصل من link مباشر أو عبر @import من أي CSS
            entries = [os.path.basename(u.split('?')[0]) for u in LINK.findall(s)]
            covered = TOKENS in entries
            if not covered:
                for e in entries:
                    if TOKENS in reachable(root, e) or defines_tokens(root, e, _NAMES):
                        covered = True
                        break
            if not covered:
                no_tokens.append(rel)
    return hex_offenders, sorted(no_tokens)


def main(argv):
    root = '.'
    strict = '--strict' in argv
    hex_offenders, no_tokens = scan(root)
    uniq = set()
    for p in pages(root):
        rel = os.path.relpath(p, root).replace(os.sep, '/')
        if rel == OWNER:
            continue
        try:
            s2 = open(p, encoding='utf-8', errors='ignore').read()
        except OSError:
            continue
        body2 = (CSS_COMMENT.sub('', s2) if p.endswith('.css') else HTML_COMMENT.sub('', s2))
        for h in HEX.findall(DATA_URI.sub('', body2)):
            uniq.add(norm_hex(h))
    total_hex = sum(hex_offenders.values())
    report = {
        'tokens_file': os.path.exists(os.path.join(root, TOKENS)),
        'hex_outside_tokens': total_hex,
        'files_with_hex': len(hex_offenders),
        'unique_hex_colors': len(uniq),
        'pages_without_tokens': len(no_tokens),
        'worst_hex_files': sorted(hex_offenders.items(), key=lambda kv: -kv[1])[:10],
        'sample_pages_without_tokens': no_tokens[:10],
        'strict': strict,
    }
    if '--json' in argv:
        print(json.dumps(report, ensure_ascii=False, indent=1))
    else:
        print('tokens.css موجود: %s' % ('أيوه' if report['tokens_file'] else 'لأ'))
        print('هيكس بره tokens.css: %d ظهور في %d ملف — ألوان فريدة: %d'
              % (total_hex, len(hex_offenders), len(uniq)))
        for f, n in report['worst_hex_files'][:5]:
            print('   %s — %d' % (f, n))
        print('صفحات مش حاملة tokens.css: %d' % len(no_tokens))
        for f in no_tokens[:5]:
            print('   %s' % f)
        print('الوضع: %s' % ('بوابة (strict)' if strict else 'تقرير — مش blocking'))
    if strict and (total_hex or no_tokens or not report['tokens_file']):
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
