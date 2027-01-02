#!/usr/bin/env bash
# النشر من نقطة واحدة: البوابة الأول، والنشر بس لو عدّت.
#
# السبب (٢٩ ديسمبر ٢٠٢٦): النشر كان بيتعمل بـwrangler على طول، والبوابة كانت
# خطوة منفصلة في إيدي. أي حد (أو أي وكيل) يقدر ينشر وهو مشغّلش البوابة، أو
# شغّلها وفشلت ونشر برضه. الخطوة دي بتقفل الباب ده: البوابة جزء من النشر.
#
#   bash tools/publish.sh            # بوابة + نشر على الإنتاج
#   bash tools/publish.sh --check    # بوابة بس، من غير نشر
#
# بترجع 1 لو البوابة حمرا، ومستحيل تنشر في الحالة دي.
set -euo pipefail
cd "$(dirname "$0")/.."

# قفل: نشرين متزامنين بيكوّنوا نشرات «وهمية» — wrangler بيطبع complete والـID
# مابيظهرش في المشروع، والإنتاج بيفضل على نسخة قديمة (حصل مرتين ٢٩ ديسمبر:
# 79f09571 وdf982cca). القفل يمنع التزامن، والتحقق تحت يمنع النجاح الكداب.
# لو السكربت اتقفل قبل خطوة التحقق (سقف مدة الأداة مثلًا)، لازم يقولها بوضوح —
# «Deployment complete» من غير تحقق مش نجاح.
VERIFIED=0
trap 'if [ "${VERIFIED:-0}" != "1" ]; then echo "⚠️ النشر خلص من غير تحقق كامل (الـID أو البصمة ما اتأكدوش) — متعتبرهوش نجاح."; fi' EXIT

LOCK=/tmp/ezz-publish.lock
exec 9>"$LOCK"
if ! flock -n 9; then
  echo "✗ فيه نشر تاني شغال دلوقتي (قفل $LOCK) — استنى يخلص."
  exit 1
fi

# (٣٠ ديسمبر ٢٠٢٦) النشر كان بيتم من شجرة مش متكومتة: wrangler بـ
# --commit-dirty=false بيرفع المجلد زي ما هو، واللايف نزل ١٣٤٧ وسجلين متشالين
# ومفيش كوميت محتواهم — يعني اللي الزائر بيشوفه مش مثبت في أي حتة، وأي استنساخ
# نضيف بيرجّع القديم. القاعدة الجديدة: الشجرة نضيفة قبل البوابة وبعدها.
# الملفات اللي بتتغيّر بطبيعتها في كل تشغيل (بصمة البيلد وتواريخ الفيد) مستثناة.
VOLATILE_TREE='build-id.txt|feed\.xml|facebook-feed\.xml|data/post_log\.jsonl'
check_tree() {
  local phase="$1" dirty
  dirty=$(git status --porcelain | sed -E 's/^.{3}//' | grep -vxE "$VOLATILE_TREE" || true)
  if [ -n "$dirty" ]; then
    echo "✗ الشجرة مش نضيفة $phase — النشر مرفوض. اللي اتغيّر:"
    printf '%s\n' "$dirty" | head -15 | sed 's/^/    /'
    echo "  كومّت التوليد الأول (git add -A && git commit)، وبعدها انشر."
    exit 1
  fi
}
check_tree "قبل البوابة"

echo "== بوابة ما قبل النشر =="
if ! bash tools/prepare_publish.sh; then
  echo
  echo "✗ البوابة حمرا — مفيش نشر. (الملفات اتولّدت في الشجرة، بس مفيش رفع.)"
  exit 1
fi

check_tree "بعد البوابة (التوليد اللي طلع مش متكومت)"

if [ "${1:-}" = "--check" ]; then
  echo "✓ البوابة عدّت (وضع الفحص: مفيش نشر)"
  exit 0
fi

if [ -z "${CLOUDFLARE_API_TOKEN:-}" ]; then
  VAULT=/home/sandbox/.vault/cloudflare-api-token-ezz-library-pages-122c8a/password
  if [ -r "$VAULT" ]; then
    CLOUDFLARE_API_TOKEN=$(cat "$VAULT")
    export CLOUDFLARE_API_TOKEN
  else
    echo "✗ مفيش CLOUDFLARE_API_TOKEN ولا توكن في الـvault — مش هنشر أعمى."
    exit 1
  fi
fi
# (٣٠ ديسمبر ٢٠٢٦) التوكن الموجود مش معناه توكن شغّال: ملف الـvault ضاع مع إعادة
# تشغيل الصندوق، وتوكن منتهي أو بلا صلاحية Pages بيرجع 401/403 بعد ما البوابة تاخد
# ٥ دقايق. بنتحقق منه الأول — نداء واحد، ومفيش أي سر بيطلع في المخرجات.
TOKEN_CODE=$(curl -s -o /tmp/cf-verify.json -w '%{http_code}' \
  -H "Authorization: Bearer ${CLOUDFLARE_API_TOKEN}" \
  "https://api.cloudflare.com/client/v4/user/tokens/verify" || echo 000)
if [ "$TOKEN_CODE" != "200" ]; then
  echo "✗ توكن كلاودفلير مش صالح (HTTP $TOKEN_CODE) — مش هنشر."
  head -c 300 /tmp/cf-verify.json 2>/dev/null || true
  echo
  exit 1
fi
echo "✓ توكن كلاودفلير صالح"

export CLOUDFLARE_ACCOUNT_ID="${CLOUDFLARE_ACCOUNT_ID:-69ae85861091a430075bed630a3a551b}"

echo "== نشر على ezz-library (branch main) =="
# بصمة بيلد: بتتكتب قبل الرفع وبتتقري من اللايف بعده. رقم الـexit code مش دليل
# إن الحاجة حصلت — الدليل إن اللي على الدومين هو اللي إحنا رفعناه.
BUILD_ID="$(git rev-parse --short HEAD)-$(date +%s)"
printf '%s\n' "$BUILD_ID" > build-id.txt
echo "== بصمة البيلد: $BUILD_ID =="

DEPLOY_LOG=$(mktemp)
set +e
npx --yes wrangler@3 pages deploy . --project-name ezz-library --branch main --commit-dirty=false 2>&1 | tee "$DEPLOY_LOG"
WRANGLER_RC=${PIPESTATUS[0]}
set -e
if [ "$WRANGLER_RC" -ne 0 ]; then
  echo "✗ wrangler رجع $WRANGLER_RC — مفيش نشر."
  exit 1
fi

NEW_ID=$(grep -oE 'https://[0-9a-f]{8}\.ezz-library\.pages\.dev' "$DEPLOY_LOG" | tail -1 | sed -E 's#.*//([0-9a-f]{8})\..*#\1#')
if [ -z "$NEW_ID" ]; then
  echo "✗ مش قادر أقرا deployment ID من مخرجات wrangler — مش هعتبر النشر ناجح."
  exit 1
fi
echo "== اتأكد إن النشرة $NEW_ID ظهرت في المشروع =="

API="https://api.cloudflare.com/client/v4/accounts/${CLOUDFLARE_ACCOUNT_ID}/pages/projects/ezz-library"
FOUND=0
for i in $(seq 1 12); do
  LATEST=$(curl -s -H "Authorization: Bearer ${CLOUDFLARE_API_TOKEN}" "$API/deployments?per_page=5&cb=$(date +%s%N)" \
            | jq -r '.result[]?.short_id' 2>/dev/null | head -5 || true)
  if printf '%s\n' "$LATEST" | grep -qx "$NEW_ID"; then FOUND=1; break; fi
  sleep 5
done
if [ "$FOUND" -ne 1 ]; then
  echo "✗ النشرة $NEW_ID مش موجودة في نشرات المشروع بعد ٦٠ ثانية — النشر فشل فعليًا."
  exit 1
fi
echo "✓ النشرة $NEW_ID مسجّلة في المشروع"

echo "== اتأكد إن الإنتاج بيخدم البيلد $BUILD_ID =="
LIVE_ID=""
for i in $(seq 1 12); do
  LIVE_ID=$(curl -s -H 'Cache-Control: no-cache' "https://ezz-library.pages.dev/build-id.txt?cb=$(date +%s%N)$RANDOM" | tr -d '\r\n' || true)
  if [ "$LIVE_ID" = "$BUILD_ID" ]; then break; fi
  sleep 5
done
if [ "$LIVE_ID" != "$BUILD_ID" ]; then
  echo "✗ اللايف بيرجّع بصمة «$LIVE_ID» والمرفوع «$BUILD_ID» — الإنتاج مش على البيلد الجديد."
  exit 1
fi
# (٣٠ ديسمبر ٢٠٢٦) بصمة البيلد بتثبت إن النشرة اتسجلت، مش إن محتواها وصل: النشر
# رجع success والدومين فضل بيخدم فيد ٢١ عنصر بينما الريبو ٢٢. البوابة دي تقارن
# محتوى الملفات الحتمية على اللايف بالريبو، وتفشل على أي اختلاف.
echo "== بوابة المطابقة: اللايف لازم يطابق الريبو =="
MISMATCH=0
for f in catalog/data/catalog.json data/stats.json data/sa-index.json; do
  want=$(sha256sum "$f" | cut -d' ' -f1)
  got=""
  for i in $(seq 1 6); do
    got=$(curl -s -H 'Cache-Control: no-cache' "https://ezz-library.pages.dev/$f?cb=$(date +%s%N)$RANDOM" | sha256sum | cut -d' ' -f1)
    if [ "$got" = "$want" ]; then break; fi
    sleep 5
  done
  if [ "$got" = "$want" ]; then
    echo "  ✓ $f"
  else
    echo "  ✗ $f — الريبو $want · اللايف $got"
    MISMATCH=1
  fi
done
# الفيد فيه lastBuildDate فمقارنته بالهاش مستحيلة؛ بنقارن عدد العناصر.
LIVE_ITEMS=$(curl -s -H 'Cache-Control: no-cache' "https://ezz-library.pages.dev/facebook-feed.xml?cb=$(date +%s%N)$RANDOM" | grep -c '<item>' || true)
REPO_ITEMS=$(grep -c '<item>' facebook-feed.xml || true)
if [ "$LIVE_ITEMS" != "$REPO_ITEMS" ]; then
  echo "  ✗ facebook-feed.xml — الريبو $REPO_ITEMS عنصر · اللايف $LIVE_ITEMS"
  MISMATCH=1
else
  echo "  ✓ facebook-feed.xml ($REPO_ITEMS عنصر)"
fi
if [ "$MISMATCH" != "0" ]; then
  echo "✗ الإنتاج مش مطابق للريبو — النشر مش ناجح."
  exit 1
fi
echo "✓ اللايف مطابق للريبو"
VERIFIED=1
echo "✓ الإنتاج بيخدم البصمة $BUILD_ID (deployment $NEW_ID)"

