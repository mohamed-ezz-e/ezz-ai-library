#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بلوك «المجموعات المعرفية» يبقى آخر حاجة في صفحة life قبل الفوتر.

السبب (٢ يناير ٢٠٢٧، main): البلوك كان بيتولّد جوه نص الصفحة، وبعده خطوة
`add_follow_block.py` بتحط قسم «community» في الآخر — فالبلوك كان بيقع فوقه.
main طلب البلوك **بعد آخر كارت في آخر الصفحة**، بمسافة ٤٠px فوقه وخلفية معتمة
وz-index أقل من الهيدر.

الأداة بتشيل البلوك من مكانه وتحطه قبل `</main>` (آخر حاجة قبل الفوتر).
idempotent: تشغيلها مرتين بيطلع نفس الناتج.

    python3 tools/kgrid_last.py            # يكتب
    python3 tools/kgrid_last.py --check    # يفشل لو البلوك مش في الآخر
"""
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STYLE = 'margin-top:40px;background:var(--bg-page);position:relative;z-index:1'
START = re.compile(r'<section[^>]*id="knowledge-groups"[^>]*>', re.I)
OPEN = re.compile(r'<section\b', re.I)
CLOSE = re.compile(r'</section>', re.I)


def find_block(s):
    m = START.search(s)
    if not m:
        return None
    depth = 0
    pos = m.start()
    for tag in re.finditer(r'<section\b[^>]*>|</section>', s[pos:], re.I):
        if tag.group(0).lower().startswith('</'):
            depth -= 1
            if depth == 0:
                return (m.start(), pos + tag.end())
        else:
            depth += 1
    return None


def fix(s):
    rng = find_block(s)
    if not rng:
        return s, False
    a, b = rng
    block = s[a:b]
    # الخلفية والمسافة على نفس الوسم، من غير ما نكرّر الستايل
    if 'style="' in block[:block.find('>') + 1]:
        head_end = block.find('>')
        head = block[:head_end]
        if STYLE not in head:
            head = re.sub(r'style="', 'style="%s;' % STYLE, head, count=1)
        block = head + block[head_end:]
    else:
        block = block.replace('<section', '<section style="%s"' % STYLE, 1)
    rest = s[:a] + s[b:]
    # تطبيع الفراغات قبل الإدخال عشان التشغيل مرتين يطلع نفس الحرف بالحرف
    rest = re.sub(r'[ \t]*\n+[ \t]*\n+[ \t]*\n*', '\n\n', rest)
    rest = re.sub(r'\n+</main>', '\n</main>', rest)
    if '</main>' in rest:
        rest = rest.replace('</main>', block + '\n</main>', 1)
    else:
        rest = rest.replace('<footer', block + '\n<footer', 1)
    return rest, True


def pages():
    out = []
    for base, dirs, files in os.walk(os.path.join(ROOT, 'life')):
        dirs[:] = [d for d in dirs if d not in ('.git', 'node_modules')]
        for f in files:
            if f.endswith('.html'):
                p = os.path.join(base, f)
                s = io.open(p, encoding='utf-8').read()
                if 'id="knowledge-groups"' in s:
                    out.append((p, s))
    return out


def main(argv):
    check = '--check' in argv
    bad = []
    for p, s in pages():
        new, ok = fix(s)
        if not ok:
            continue
        if check:
            if new != s:
                bad.append(os.path.relpath(p, ROOT))
            continue
        if new != s:
            io.open(p, 'w', encoding='utf-8').write(new)
            print('اتصلح:', os.path.relpath(p, ROOT))
    if check:
        if bad:
            print('البلوك مش آخر حاجة قبل الفوتر في: %s' % ', '.join(bad))
            return 1
        print('OK — بلوك المجموعات آخر حاجة في كل صفحات life')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
