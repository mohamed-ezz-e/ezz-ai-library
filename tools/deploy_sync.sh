#!/usr/bin/env bash
# مزامنة النشر بقائمة مسموح (allowlist) مش بقائمة استثناءات.
# كل حاجة في مجلد النشر لازم تكون محتوى موقع؛ المراجع الداخلية بتتشال.
#
# الأداء (٢٨ ديسمبر): الشجرة بقت ~٢٢٠٠ ملف / ١٢٨ ميجا والقرص بطيء، فأول مزامنة بعد تغيير
# كانت بتعدّي ١٠٠ ثانية. الحل: لو الشجرة متزامنة قبل كده (فيها .deploy-sha وgit متاح)،
# بننسخ بس اللي اتغيّر من آخر نشرة (git diff --name-status)، وبعدها rsync --size-only
# بيلقط أي فرق تاني. الوجهة وترتيب الخطوات زي ما هما.
set -euo pipefail
SRC="${1:-.}"
DST="${2:-/workspace/deploy}"
SHA_FILE="$DST/.deploy-sha"

FAST=0
if [ -f "$SHA_FILE" ] && command -v git >/dev/null 2>&1 && git -C "$SRC" rev-parse --git-dir >/dev/null 2>&1; then
  OLD="$(cat "$SHA_FILE" 2>/dev/null || true)"
  NEW="$(git -C "$SRC" rev-parse HEAD 2>/dev/null || true)"
  if [ -n "$OLD" ] && [ -n "$NEW" ] && [ "$OLD" != "$NEW" ] \
     && git -C "$SRC" cat-file -e "$OLD^{commit}" 2>/dev/null; then
    git -C "$SRC" diff --name-status "$OLD" "$NEW" | while IFS=$'\t' read -r st f rest; do
      case "$st" in
        D) rm -f "$DST/$f" ;;
        R*|C*)
          [ -n "${rest:-}" ] && rm -f "$DST/$rest"
          [ -f "$SRC/$f" ] && { mkdir -p "$DST/$(dirname "$f")"; cp -p "$SRC/$f" "$DST/$f"; } ;;
        *) [ -f "$SRC/$f" ] && { mkdir -p "$DST/$(dirname "$f")"; cp -p "$SRC/$f" "$DST/$f"; } ;;
      esac
    done
    FAST=1
  fi
fi

# المزامنة الكاملة بتاخد ~100 ثانية على القرص ده حتى لو مفيش تغيير، فبنستخدمها
# بس لما مفيش مسار سريع (أول نشرة أو .deploy-sha مش معروف).
if [ "$FAST" = "1" ]; then
  echo "fast path: نسخت المتغيّر بس من آخر نشرة (من غير مسح كامل)"
else
  rsync -a --size-only --delete --exclude='.git' "$SRC"/ "$DST"/
fi

for d in tools opps/tools .github docs tests firebase; do rm -rf "$DST/$d"; done
find "$DST" -maxdepth 1 -type f \( -name '*.md' -o -name '*.yml' -o -name '*.yaml' -o -name '*.py' \
     -o -name 'firebase.json' -o -name '*.rules' -o -name '.firebaserc' \) -delete
python3 - "$DST" "$SRC/tools/deploy_allow.txt" <<'PY'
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
PY
if command -v git >/dev/null 2>&1 && git -C "$SRC" rev-parse HEAD >/dev/null 2>&1; then
  git -C "$SRC" rev-parse HEAD > "$SHA_FILE"
fi
echo "deploy tree ready: $DST"
