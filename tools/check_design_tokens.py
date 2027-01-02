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


def pages(root):
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            if f.endswith('.html') or f.endswith('.css'):
                yield os.path.join(base, f)


def scan(root):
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
            if TOKENS not in s:
                no_tokens.append(rel)
    return hex_offenders, sorted(no_tokens)


def main(argv):
    root = '.'
    strict = '--strict' in argv
    hex_offenders, no_tokens = scan(root)
    total_hex = sum(hex_offenders.values())
    report = {
        'tokens_file': os.path.exists(os.path.join(root, TOKENS)),
        'hex_outside_tokens': total_hex,
        'files_with_hex': len(hex_offenders),
        'pages_without_tokens': len(no_tokens),
        'worst_hex_files': sorted(hex_offenders.items(), key=lambda kv: -kv[1])[:10],
        'sample_pages_without_tokens': no_tokens[:10],
        'strict': strict,
    }
    if '--json' in argv:
        print(json.dumps(report, ensure_ascii=False, indent=1))
    else:
        print('tokens.css موجود: %s' % ('أيوه' if report['tokens_file'] else 'لأ'))
        print('هيكس بره tokens.css: %d في %d ملف' % (total_hex, len(hex_offenders)))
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
