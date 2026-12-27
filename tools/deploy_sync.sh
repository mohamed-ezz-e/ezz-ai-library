#!/usr/bin/env bash
# مزامنة النشر بقائمة مسموح (allowlist) مش بقائمة استثناءات.
# كل حاجة في مجلد النشر لازم تكون محتوى موقع؛ المراجع الداخلية بتتشال.
#
# الأداء (٢٨ ديسمبر ٢٠٢٦): الشجرة ~٢٢٠٠ ملف / ١٢٨ ميجا والقرص بطيء.
#  · شيلنا -c (بصمة كل ملف) — كان بيقرا كل ملف ويحسب checksum.
#  · شيلنا مقارنة وقت التعديل — بعد git reset كل الملفات بتاخد mtime جديد،
#    فكانت بتعيد نسخ الشجرة كلها. المقارنة بالحجم.
#  · القياس: ١١–٣٥ ثانية على شجرة موجودة (حسب الكاش)، ٧٦ ثانية من الصفر.
#  · الوجهة وترتيب الخطوات زي ما هما.
set -euo pipefail
SRC="${1:-.}"
DST="${2:-/workspace/deploy}"
rsync -a --size-only --delete --exclude='.git' "$SRC"/ "$DST"/
# ١) مجلدات مش محتوى
for d in tools opps/tools .github docs tests firebase; do rm -rf "$DST/$d"; done
# ٢) ملفات مرجعية في الجذر
find "$DST" -maxdepth 1 -type f \( -name '*.md' -o -name '*.yml' -o -name '*.yaml' -o -name '*.py' \
     -o -name 'firebase.json' -o -name '*.rules' -o -name '.firebaserc' \) -delete
# ٣) بيانات: امسح كل data/*.json و*.csv اللي مش في القائمة
python3 - "$DST" "$SRC/tools/deploy_allow.txt" <<'PYDATA'
import os, sys, fnmatch
dst, allow_file = sys.argv[1], sys.argv[2]
allow = [l.strip() for l in open(allow_file, encoding='utf-8') if l.strip() and not l.startswith('#')]
kept, removed = [], []
for base, dirs, files in os.walk(os.path.join(dst, 'data')):
    dirs[:] = [d for d in dirs if d != 'downloads']
    for f in files:
        if not (f.endswith('.json') or f.endswith('.csv')):
            continue
        rel = os.path.relpath(os.path.join(base, f), dst).replace(os.sep, '/')
        if any(fnmatch.fnmatch(rel, a) for a in allow):
            kept.append(rel)
        else:
            os.remove(os.path.join(base, f))
            removed.append(rel)
print('data kept: %d · removed: %d' % (len(kept), len(removed)))
PYDATA
echo "deploy tree ready: $DST"
