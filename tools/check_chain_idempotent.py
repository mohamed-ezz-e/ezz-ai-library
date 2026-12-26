#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة: تشغيل chain.py مرتين لازم يطلع نفس الشجر.

المشكلة اللي البوابة دي بتمنعها: مولّد أو مُدخِل بلوك كان بيضيف بدل ما
يستبدل، فكل تشغيل كان بيزوّد سطور في ٤١٨ صفحة (١٧١٤ سطر في التشغيل الأول،
٢١٠٥ في التاني). النتيجة إن أي بوابة بتقارن قبل/بعد كانت بتفشل دايمًا،
وملفات كانت بتتغيّر من غير ما حد يلمسها.

  python3 tools/check_chain_idempotent.py          # يفشل لو الشجرتين مختلفين
  python3 tools/check_chain_idempotent.py --fix    # (اختياري) يطبع الفروق بس

الحقول المتغيّرة بطبيعتها (زي lastBuildDate في feed.xml) مستثناة صراحة.
"""
import hashlib
import os
import re
import subprocess
import sys

SKIP_DIRS = {'.git', 'node_modules', 'pagefind'}
VOLATILE = {
    # (المسار, النمط اللي بيتشال قبل المقارنة)
    'feed.xml': re.compile(rb'<lastBuildDate>[^<]*</lastBuildDate>'),
}


def snapshot(root='.'):
    out = {}
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            p = os.path.join(base, f)
            rel = os.path.relpath(p, root).replace(os.sep, '/')
            try:
                data = open(p, 'rb').read()
            except OSError:
                continue
            if rel in VOLATILE:
                data = VOLATILE[rel].sub(b'', data)
            out[rel] = hashlib.sha256(data).hexdigest()
    return out


def run_chain():
    r = subprocess.run([sys.executable, 'tools/chain.py'], capture_output=True, text=True)
    if r.returncode != 0:
        print('FAIL: chain.py نفسه فشل')
        print((r.stdout or '')[-1500:])
        print((r.stderr or '')[-1500:])
        sys.exit(1)


def main():
    run_chain()
    a = snapshot('.')
    run_chain()
    b = snapshot('.')
    diffs = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
    if diffs:
        print('FAIL: chain.py مش idempotent — %d ملف بيتغيّر بين تشغيلين:' % len(diffs))
        for k in diffs[:25]:
            print('  ' + k)
        if len(diffs) > 25:
            print('  … و%d ملف كمان' % (len(diffs) - 25))
        print('السبب المعتاد: مولّد أو مُدخِل بلوك بيضيف بدل ما يستبدل.')
        return 1
    print('PASS: chain.py idempotent — تشغيلين ورا بعض = نفس الشجر (%d ملف)' % len(a))
    return 0


if __name__ == '__main__':
    sys.exit(main())
