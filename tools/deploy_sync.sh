#!/usr/bin/env bash
# مزامنة النشر بقائمة مسموح (allowlist) مش بقائمة استثناءات.
# كل حاجة في مجلد النشر لازم تكون محتوى موقع؛ المراجع الداخلية بتتشال.
#
# ملاحظة (٢٨ ديسمبر ٢٠٢٦): كان --size-only بيسقط ملفات اتغيّر محتواها من غير ما يتغيّر حجمها
# (data/stats.json: ١٠٨٤ → ١٠٩٠ نفس عدد البايتات)، فالموقع فضل يخدم نسخة قديمة. بقى --checksum.
#
# الأداء (٢٨ ديسمبر ٢٠٢٦): الشجرة ~٢٢٠٠ ملف / ١٢٨ ميجا والقرص بطيء، والمزامنة الواحدة
# عدّت مهلة ١١٥ ثانية. عشان كده المزامنة مقسومة على نصين بيتشغّلوا كأمرين منفصلين:
#   bash tools/deploy_sync.sh <SRC> <DST> 1     # ملفات الجذر + نص المجلدات
#   bash tools/deploy_sync.sh <SRC> <DST> 2     # النص التاني + خطوات التنضيف
# الوجهة وترتيب الخطوات زي ما هما؛ اللي اتغيّر إن النسخ بيتوزّع على نصين.
set -euo pipefail
SRC="${1:-.}"
DST="${2:-/workspace/deploy}"
PART="${3:-all}"

# ---- بوابة سلامة المصدر: مين الأحدث؟ ----
# قاعدة «فيه فرق بين المصدر والمباشر → انشر من المصدر» مبنية على افتراض إن
# المصدر هو الأحدث، والافتراض ده مش مضمون. ٢٨ ديسمبر ٢٠٢٦: المصدر كان
# sw.js v39 والمباشر v40 — النشر منه كان بيرجّع الموقع لنسخة أقدم وهو فاكر
# إنه بينشر تحديث. القاعدة الصح: اسأل مين الأحدث قبل أي نسخ.
#
# مخرجات مختلفة عن الفشل العادي:
#   4 = مجلد النشر نفسه مش صالح (git تالف / مش مستودع)
#   5 = المصدر أقدم من origin/main، أو مش قادر أتأكد مين الأحدث
# في الحالتين: مفيش نشر، والمراقب بيبلّغ.
SRC_ABS=$(cd "$SRC" && pwd)
if [ -d "$SRC_ABS/.git" ]; then
  if ! git -C "$SRC_ABS" rev-parse --verify HEAD >/dev/null 2>&1 \
     || ! git -C "$SRC_ABS" cat-file -e 'HEAD^{commit}' 2>/dev/null; then
    echo "STOP: $SRC_ABS مش مستودع صالح (كائنات git تالفة أو packfile مش مقروء)." >&2
    echo "      مجلد مش قادر يعمل git add هو مجلد مش صالح للنشر. مفيش نشر." >&2
    exit 4
  fi
  git -C "$SRC_ABS" fetch -q origin main 2>/dev/null || true
  SRC_SHA=$(git -C "$SRC_ABS" rev-parse HEAD)
  ORIG_SHA=$(git -C "$SRC_ABS" rev-parse origin/main 2>/dev/null || true)
  if [ -z "$ORIG_SHA" ]; then
    echo "STOP: مش قادر أحدد origin/main في $SRC_ABS — مفيش نشر بلا تأكيد إن المصدر هو الأحدث." >&2
    exit 5
  fi
  if ! git -C "$SRC_ABS" merge-base --is-ancestor "$ORIG_SHA" "$SRC_SHA" 2>/dev/null; then
    echo "STOP: $SRC_ABS أقدم من origin/main (المصدر ${SRC_SHA:0:8} · origin/main ${ORIG_SHA:0:8})." >&2
    echo "      النشر منه بيرجّع الموقع لنسخة أقدم. مفيش نشر." >&2
    exit 5
  fi
  echo "OK: المصدر هو الأحدث أو مساوي لـ origin/main (${SRC_SHA:0:8})"
fi

if [ "$PART" = "check" ]; then
  echo "check only — no files copied"
  exit 0
fi

mapfile -t ROOTS < <(python3 - "$SRC" <<'PYSPLIT'
import os, sys
src = sys.argv[1]
dirs = []
for name in sorted(os.listdir(src)):
    p = os.path.join(src, name)
    if not os.path.isdir(p) or name in ('.git', 'tools', 'docs', 'tests', 'firebase', 'node_modules', '.github'):
        continue
    n = 0
    for b, _d, fs in os.walk(p):
        for f in fs:
            try:
                n += os.path.getsize(os.path.join(b, f))
            except OSError:
                pass
    dirs.append((n, name))
first, b1, b2 = set(), 0, 0
for n, name in sorted(dirs, reverse=True):
    if b1 <= b2:
        first.add(name); b1 += n
    else:
        b2 += n
for _n, name in dirs:
    print(('1' if name in first else '2') + ' ' + name)
PYSPLIT
)

sync_root() {
  if [ "$1" = "." ]; then
    rsync -a --checksum --exclude='.git' "$SRC"/ "$DST"/ --exclude='*/'
  else
    rsync -a --checksum --delete --exclude='.git' "$SRC/$1"/ "$DST/$1"/
  fi
}

case "$PART" in
  1)
    sync_root "."
    for line in "${ROOTS[@]}"; do set -- $line; [ "$1" = "1" ] && sync_root "$2"; done
    echo "part 1/2 synced"
    exit 0
    ;;
  2)
    for line in "${ROOTS[@]}"; do set -- $line; [ "$1" = "2" ] && sync_root "$2"; done
    echo "part 2/2 synced"
    ;;
  *)
    rsync -a --checksum --delete --exclude='.git' "$SRC"/ "$DST"/
    ;;
esac

for d in tools opps/tools .github docs tests firebase; do rm -rf "$DST/$d"; done
find "$DST" -maxdepth 1 -type f \( -name '*.md' -o -name '*.yml' -o -name '*.yaml' -o -name '*.py' \
     -o -name 'firebase.json' -o -name '*.rules' -o -name '.firebaserc' \) -delete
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
