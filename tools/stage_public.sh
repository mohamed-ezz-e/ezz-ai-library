#!/usr/bin/env bash
# تجهيز مجلد النشر: الموقع بس — مش سكربتات البناء ولا ملفات data/ الداخلية.
#
# ليه (١ يناير ٢٠٢٧): نشرة خدمت /tools/chain.py و/data/candidates.json بـ٢٠٠
# لكل حد. الـmiddleware بيحجبها وقت الطلب، بس لو الـFunctions ما اتنشرتش
# (حصل فعلًا) الملفات بتفضل مكشوفة. الحجب بالملف نفسه أضمن من الحجب بالطلب.
#
# المسموح من data/ = نفس قايمة DATA_ALLOWED في functions/_middleware.js.
set -euo pipefail

# (١ يناير ٢٠٢٧) قاعدة بناء مش خطوة نشر: مفيش workflow ينشر جذر الريبو.
# السبب إن مسار نشر تاني (post-queue) كان بينشر '.' فرجّع tools/ وdata/ مكشوفين
# بعد ما المسار الأول بقى ينشر مجلد مجهّز. القاعدة هنا بتقفل الباب على أي مسار
# جديد يتضاف بعد كده، ومش بتعتمد على إن حد يفتكر يعدّل الاتنين.
python3 tools/check_deploy_paths.py

cd "$(dirname "$0")/.."
OUT="_public"
rm -rf "$OUT"
mkdir -p "$OUT"

# (١ يناير ٢٠٢٧) الأنماط دي متثبتة على الجذر بـ«/» في الأول. قبل كده
# `--exclude 'data/'` كان بيمسك أي مجلد اسمه data في أي عمق — يعني
# `catalog/data/` كمان — فـcatalog.json عمره ما اتنشر، والكاش فضل يخدم
# نسخة قديمة (٢٧ قسم/١٤٣٠ سجل بدل ٣٤/١٥١٨) والبحث كان ناقص ٨٨ سجل.
rsync -a \
  --exclude '/.git/' --exclude '/.github/' --exclude '/node_modules/' \
  --exclude '/tools/' --exclude '/tests/' --exclude '/docs/' --exclude '/workers/' \
  --exclude '/data/' --exclude '/_public/' --exclude '/.wrangler/' \
  ./ "$OUT"/

# data/ المسموح فقط — من الميدلوير نفسه، مش قايمة مكتوبة بالإيد هنا.
mkdir -p "$OUT/data"
python3 - "$OUT" <<'PY'
import re, shutil, sys, os
out = sys.argv[1]
src = open('functions/_middleware.js', encoding='utf-8').read()
m = re.search(r'const\s+DATA_ALLOWED\s*=\s*new\s+Set\(\[(.*?)\]\)\s*;', src, re.S)
paths = re.findall(r"['\"](/data/[^'\"]+)['\"]", re.sub(r'//[^\n]*', '', m.group(1)))
n = 0
for p in paths:
    rel = p.lstrip('/')
    if os.path.isfile(rel):
        os.makedirs(os.path.dirname(os.path.join(out, rel)), exist_ok=True)
        shutil.copy2(rel, os.path.join(out, rel))
        n += 1
print('data/ staged: %d/%d' % (n, len(paths)))
PY

# (١ يناير ٢٠٢٧) ملف بيانات لازم يكون في النشرة نفسها: البحث في الموقع
# بيقرا catalog/data/catalog.json، ولو مش منشور الكاش بيخدم نسخة قديمة.
if [ ! -f "$OUT/catalog/data/catalog.json" ]; then
  echo "::error::catalog/data/catalog.json مش في _public — البحث هيقرا نسخة قديمة"
  exit 1
fi
python3 tools/check_staged_catalog.py "$OUT"

# بوابات ما قبل النشر: الميدلوير موجود، والمجلد ما فيهوش أدوات ولا data/ داخلي.
python3 tools/check_middleware.py
if [ -e "$OUT/tools" ]; then echo "::error::tools/ اتنسخ للنشر"; exit 1; fi
python3 - "$OUT" <<'PY'
import os, sys, re
out = sys.argv[1]
src = open('functions/_middleware.js', encoding='utf-8').read()
m = re.search(r'const\s+DATA_ALLOWED\s*=\s*new\s+Set\(\[(.*?)\]\)\s*;', src, re.S)
allowed = {p.lstrip('/') for p in re.findall(r"['\"](/data/[^'\"]+)['\"]", re.sub(r'//[^\n]*', '', m.group(1)))}
bad = []
for base, _d, files in os.walk(os.path.join(out, 'data')):
    for f in files:
        rel = os.path.relpath(os.path.join(base, f), out)
        if rel not in allowed:
            bad.append(rel)
if bad:
    print('FAIL: ملفات data/ مش في القايمة اتنسخت: %s' % bad[:5]); sys.exit(1)
print('OK: مفيش ملف data/ خارج القايمة في مجلد النشر')
PY

# (١ يناير ٢٠٢٧) مفيش wrangler.toml هنا. السبب مقاس: wrangler بيبني الـFunctions
# من `join(cwd, "functions")` — يعني لازم النشر يتنفّذ من **جذر الريبو** وهو
# بيدّي `_public` كمجرد أصول. لما كنا بننشر من جوه _public مع wrangler.toml،
# النشرة طلعت بأصول بس: GET /api/ask = ٤٠٤ وPOST = ٤٠٥، يعني الـFunctions
# ماتبنيتش. فالمجلد هنا أصول خالص، والنشر من الجذر.
# (١ يناير ٢٠٢٧) _routes.json: wrangler بيقول «Uploading Functions bundle» و«Compiled
# Worker successfully» وبيرفع، لكن /api/ask بيرد صفحة 404 ستاتيك — يعني الـworker
# مابيتنفّذش. الملف ده بيقول لـPages أي مسارات تعدي على الـFunctions. مكتوب هنا
# (مولَّد) مش في الريبو، عشان يفضل مربوط بمجلد النشر.
cat > "$OUT/_routes.json" <<'ROUTES'
{"version": 1, "include": ["/api/*", "/tools/*", "/data/*", "/.github/*", "/.git/*", "/tests/*", "/opps/tools/*", "/node_modules/*", "/.wrangler/*"], "exclude": []}
ROUTES
echo "_routes.json مكتوب: /api/* بس تعدي على الـFunctions"

# (٢ يناير ٢٠٢٧، main) حماية مؤقتة مش محتاجة Functions: الميدلوير واقع،
# و`/data/canonical.json` (٦٫٧ ميجا) و`AGENTS.md` كانوا مكشوفين للعامة.
# `_redirects` بيتنفّذ قبل الأصول الثابتة، فبنوجّه الملفين دول لـ404 — من غير
# ما نكسر باقي `/data/` اللي الصفحات بتناده (stats · sa-index · life_services).
{
  echo ""
  echo "# (٢ يناير ٢٠٢٧، main) حجب مؤقت لحين رجوع الـFunctions — مش بديل عن الميدلوير."
  echo "/data/canonical.json  /404.html  302"
  echo "/data/library-export.json  /404.html  302"
  echo "/data/library-export.csv  /404.html  302"
  echo "/AGENTS.md  /404.html  302"
} >> "$OUT/_redirects"
echo "حجب مؤقت في _redirects: canonical · library-export · AGENTS.md (dublin-core وopen-data فاضلين مفتوحين — الموقع بيوعد بيهم)"
echo "staged: $(find "$OUT" -type f | wc -l) ملف · $(du -sh "$OUT" | cut -f1)"
