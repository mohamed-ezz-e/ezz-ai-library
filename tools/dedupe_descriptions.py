#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يمنع تكرار meta description بين صفحتين.

  python3 tools/dedupe_descriptions.py .          # يصلّح
  python3 tools/dedupe_descriptions.py . --check  # يفحص بس (exit 1 لو فيه تكرار)

السبب (١ يناير ٢٠٢٧): ٢٢ قيمة وصف مشتركة بين ١٤٤ صفحة — أوصاف قوالب مش بتذكر
اسم الصفحة. جوجل بيختار وصفه هو بدل وصفنا، فالظهور بيتشوّه.

القاعدة: أي وصف متكرر يتقدّم بعنوان الصفحة (`<h1>`، وإلا `<title>` من غير
«| مكتبة عز») — بيانات حقيقية من الصفحة نفسها، مفيش صياغة مخترعة. والحد ١٥٥ حرف.
الأداة idempotent: الصفحة اللي وصفتها بقت فريدة ما بتتلمسش.
"""
import glob
import os
import re
import sys

DESC = re.compile(r'(<meta[^>]+name=["\']description["\'][^>]*content=["\'])(.*?)(["\'])', re.S | re.I)
H1 = re.compile(r'<h1[^>]*>(.*?)</h1>', re.S | re.I)
TITLE = re.compile(r'<title[^>]*>(.*?)</title>', re.S | re.I)
LIMIT = 155


def clean(t):
    t = re.sub(r'<[^>]+>', ' ', t or '')
    t = re.sub(r'&[a-z]+;', ' ', t)
    return re.sub(r'\s+', ' ', t).strip()


def cut(t, n=LIMIT):
    if len(t) <= n:
        return t
    out = t[:n].rsplit(' ', 1)[0].rstrip('،.,: ')
    return out


def pages(root):
    out = []
    for f in glob.glob(os.path.join(root, '**', '*.html'), recursive=True):
        rel = os.path.relpath(f, root)
        if rel.startswith(('node_modules', '.git', 'tools/')):
            continue
        out.append((rel, f))
    return out


def main(argv):
    root = [a for a in argv[1:] if not a.startswith('--')]
    root = root[0] if root else '.'
    check = '--check' in argv
    info = []
    for rel, f in pages(root):
        h = open(f, encoding='utf-8', errors='ignore').read()
        m = DESC.search(h)
        if not m:
            continue
        desc = clean(m.group(2))
        h1 = H1.search(h)
        title = TITLE.search(h)
        label = clean(h1.group(1)) if h1 else ''
        if not label and title:
            label = re.sub(r'\s*\|\s*مكتبة عز\s*$', '', clean(title.group(1)))
        info.append([rel, f, h, desc, label])
    from collections import Counter
    counts = Counter(x[3] for x in info if x[3])
    dups = {d for d, n in counts.items() if n > 1}
    if not dups:
        print('OK: مفيش وصف متكرر (%d صفحة)' % len(info))
        return 0
    fixed, still = 0, []
    for rel, f, h, desc, label in info:
        if desc not in dups:
            continue
        if not label or label in desc:
            still.append(rel)
            continue
        new = cut(label + ': ' + desc)
        if new == desc:
            still.append(rel)
            continue
        if not check:
            m = DESC.search(h)
            h2 = h[:m.start(2)] + new + h[m.end(2):]
            open(f, 'w', encoding='utf-8').write(h2)
        fixed += 1
    print('%s: %d وصف متكرر · %d صفحة اتصلحت · %d لسه بلا عنوان يفرّقها'
          % ('فحص' if check else 'إصلاح', len(dups), fixed, len(still)))
    if still:
        print('  لسه:', ', '.join(still[:6]))
    if check:
        return 1 if (fixed or still) else 0
    # تحقق بعد الكتابة
    again = Counter()
    for rel, f in pages(root):
        h = open(f, encoding='utf-8', errors='ignore').read()
        m = DESC.search(h)
        if m:
            again[clean(m.group(2))] += 1
    left = [d for d, n in again.items() if n > 1 and d]
    print('  بعد الإصلاح: %d قيمة متكررة' % len(left))
    return 0 if not left else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
