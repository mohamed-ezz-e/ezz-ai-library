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

echo "== بوابة ما قبل النشر =="
if ! bash tools/prepare_publish.sh; then
  echo
  echo "✗ البوابة حمرا — مفيش نشر. (الملفات اتولّدت في الشجرة، بس مفيش رفع.)"
  exit 1
fi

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
export CLOUDFLARE_ACCOUNT_ID="${CLOUDFLARE_ACCOUNT_ID:-69ae85861091a430075bed630a3a551b}"

echo "== نشر على ezz-library (branch main) =="
npx --yes wrangler@3 pages deploy . --project-name ezz-library --branch main --commit-dirty=true
