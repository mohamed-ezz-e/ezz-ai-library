#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة ختم التحميل: أي مسار تحميل جديد من غير ختم = FAIL.

  python3 tools/check_download_stamps.py .          # فحص
  python3 tools/check_download_stamps.py . --report # سرد بلا فشل

القاعدة:
  * كل ملف JS بيعمل تنزيل (createObjectURL أو a.download أو download(...)) لازم
    يكون مسجّل في data/download_paths.json.
  * أي مسار مسجّل stamped=true لازم يكون ملفه فيه STAMP_URL (الاسم والرابط).
  * أي مسار stamped=false لازم يكون له exception مكتوب بالسبب.
  * الاستثناء الوحيد المسموح حاليًا هو الـQR (قرار main ٢٠٢٦-١٢-٢٨).
"""
import json
import os
import re
import sys

REG = 'data/download_paths.json'
DOWNLOAD = re.compile(r'createObjectURL|\.download\s*=|download\s*\(')


def main(root, argv):
    report = '--report' in argv
    reg = json.load(open(os.path.join(root, REG), encoding='utf-8'))
    paths = reg.get('paths') or []
    registered = {p['file'] for p in paths}
    fails = []
    unmeasured = []

    # 1) أي ملف JS بيعمل تنزيل ومش مسجّل
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in ('.git', 'node_modules', 'pagefind', 'tools')]
        for f in files:
            if not f.endswith('.js'):
                continue
            p = os.path.relpath(os.path.join(base, f), root).replace(os.sep, '/')
            txt = open(os.path.join(base, f), encoding='utf-8', errors='ignore').read()
            if DOWNLOAD.search(txt) and p not in registered:
                fails.append('%s بيعمل تنزيل ومش مسجّل في %s' % (p, REG))

    # 2) المسجّل: الختم أو استثناء مكتوب
    for p in paths:
        f = p.get('file')
        full = os.path.join(root, f)
        if not os.path.exists(full):
            fails.append('%s: الملف مش موجود' % f)
            continue
        if full.lower().endswith('.pdf'):
            # pdftotext مش مضمون إنه متاح (runners بتاعت GitHub Actions مافهاش
            # poppler افتراضيًا). قبل كده كان الفشل بيقول «مفيهوش الاسم/الرابط»
            # وإحنا أصلًا مقدرناش نقرا الملف — تشخيص غلط بيوقف النشر كله.
            import subprocess
            txt = ''
            try:
                r = subprocess.run(['pdftotext', full, '-'], capture_output=True, text=True, timeout=20)
                txt = r.stdout or ''
            except FileNotFoundError:
                raw = open(full, 'rb').read()
                if b'ezz-library.pages.dev' in raw:
                    txt = 'ezz-library.pages.dev'
                else:
                    unmeasured.append('%s (محتاج poppler-utils)' % p.get('id'))
                    continue
            except Exception:
                txt = ''
        else:
            txt = open(full, encoding='utf-8', errors='ignore').read()
        if p.get('stamped'):
            if 'STAMP_URL' not in txt and 'ezz-library.pages.dev' not in txt:
                fails.append('%s: مسجّل بختم بس مفيهوش الاسم/الرابط' % p.get('id'))
        else:
            if not (p.get('exception') or '').strip():
                fails.append('%s: مش مختوم ومفيش سبب مكتوب' % p.get('id'))
    if report or fails:
        print('مسارات التحميل: %d مسجّل · %d مختوم · %d استثناء' % (
            len(paths), sum(1 for p in paths if p.get('stamped')), sum(1 for p in paths if not p.get('stamped'))))
    for f in fails:
        print('  ✗ %s' % f)
    if fails:
        print('FAIL: %d مشكلة في ختم التحميل' % len(fails))
        return 1
    if unmeasured:
        print('SKIP: مش قادر أقيس %d مسار — الأداة الناقصة: poppler (pdftotext).'
              % len(unmeasured))
        for u in unmeasured:
            print('  ? %s' % u)
        print('  الحالة التالتة: مفيش عيب متحقق، ومفيش قياس. مش FAIL.')
        return 3
    print('OK: كل مسار تحميل مختوم أو له استثناء مكتوب')
    return 0


if __name__ == '__main__':
    root = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else '.'
    sys.exit(main(root, sys.argv[1:]))
