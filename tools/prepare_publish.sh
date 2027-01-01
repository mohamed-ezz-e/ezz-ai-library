#!/usr/bin/env bash
# Every publish starts here.
#
# The posters and the cover are drawn from data/stats.json, so the numbers that
# go out are the numbers the library has at that moment, and the date line under
# them is the day they were drawn. An image whose numbers and date are unchanged
# is not redrawn: the registry in data/post_images.json carries the sha256 of
# what was drawn, and gen_posters.py skips it when that still matches.
#
# The feed is rebuilt afterwards because it carries each image's byte size, and
# the drift check runs last: if any number, view or caption still disagrees with
# the data, the run stops before anything is published.
set -euo pipefail
cd "$(dirname "$0")/.."

# بوابة ليها تلات حالات، مش اتنين:
#   0 = قاست ومفيش عيب  ·  1 = قاست ولقت عيب (النشر بيقف)
#   3 = **مش قادرة تقيس** (أداة ناقصة في البيئة) — بتتسجل وتتحذّر، ومابتوقفش النشر
#       ومابتتحولش لـ«فيه عيب». الدرس (٢٨ ديسمبر ٢٠٢٦): بوابة ختم الـPDF كانت
#       بتقول «الملف مفيهوش الختم» وهو فيه، لمجرد إن poppler مش متاح على الرنر،
#       فوقفت نشر البوستات ساعات بتشخيص كاذب.
UNMEASURED=()
gate() {
  local label="$1"; shift
  local rc=0
  set +e
  "$@"
  rc=$?
  set -e
  if [ "$rc" = "3" ]; then
    UNMEASURED+=("$label")
    return 0
  fi
  return "$rc"
}
python3 tools/gen_posters.py
python3 tools/gen_feed.py
# captions quote the same numbers as the posters, so they are rebuilt from the
# data here too: a caption can never go out with yesterday's totals.
python3 tools/sync_queue_numbers.py
# عناوين الصفحات ووصفها كمان من البيانات: الرقم في العنوان بيتولّد وقت
# البناء، فمستحيل يفضل رقم قديم في <title> بعد ما المكتبة تكبر.
python3 tools/sync_page_meta.py
python3 tools/sync_free_basis.py .
# بوابة صور هيرو المكتبات: مكتبة من غير صورة = FAIL، مش تحذير.
python3 tools/check_hero_images.py .
# تحذير (مش فشل): تاريخ «آخر فحص للروابط» لكل مكتبة لو عدّى 7 أيام.
python3 tools/check_library_check_dates.py .
# رقم المصادر في هيرو كل مكتبة بيتحسب من الكروت نفسها، مش مكتوب بإيد.
python3 tools/sync_lib_stats.py
# صفحات السجلات /r/ بتتولد من data/canonical.json — لو الداتا اتغيّرت ومحدش
# شغّل المولّد، الصفحة تفضل بالنص القديم على اللايف (حصل ٢٩ ديسمبر مع
# AI-0056/AI-0063: الداتا اتحدّثت والصفحة فضلت «مجانًا تمامًا»).
# قائمة صفحات السجلات لازم تتزامن من الفهرس الأول، وإلا المولّد بيمشي على
# قائمة قديمة: ٨ سجلات بيانات مفتوحة (DATA-0011…0018) دخلوا الفهرس وما اتولدش
# لهم صفحة، فالزائر كان بيلاقي ٤٠٤ (٣١ ديسمبر ٢٠٢٦ — تالت مرة).
python3 tools/sync_record_pages_priority.py
python3 tools/record_page_generator.py
# صفحات السجلات /r/ بتتولّد بقالب من غير القشرة (brand3 · i18n · ezzbot · CSP ·
# og:image). الـchain بيلحق يضيفهم بعد المولّد، لكن مسار النشر كان بيشغّل
# المولّد وبس — فالنشر كان بياخد نسخة المولّد ويرمي شغل الطبقات: ١٣٨٨ صفحة
# سجل من غير هوية ولا CSP ولا صورة مشاركة (٣١ ديسمبر ٢٠٢٦).
gate "١:١ الفهرس وصفحات السجل" python3 tools/check_record_pages.py .
python3 tools/apply_brand3.py .
python3 tools/apply_i18n.py .
python3 tools/apply_ezzbot.py .
python3 tools/gen_policies.py .
python3 tools/gen_og.py
python3 tools/brand_meta.py
# بصمة النسخة على كل رابط أصل: من غيرها المتصفح بيفضل على CSS/JS قديم
# بعد أي تعديل، لأن الرابط ما بيتغيرش (main ٣١ ديسمبر). الـhash من محتوى
# الملف (md5)، فمستقر: نفس المحتوى = نفس البصمة، ومفيش تغيير كل تشغيل.
python3 tools/version_assets.py
python3 tools/add_csp.py .
python3 tools/add_readmode.py .
gate "ترخيص البيانات المفتوحة" python3 tools/check_opendata_license.py
gate "قشرة السجلات" python3 tools/check_record_shell.py .
# بوابة هوية المكتبات الـ١٧: شل + هيرو + هيدر + رقمين مطابقين للكروت.
# أول بوابة: أي سكربت بيستخدم اسم مش معرّف هيفشل وقت التشغيل. الدرس (٢٩ ديسمبر):
# _log استخدم ROOT مش معرّف -> NameError بعد إرسال البوست وقبل حفظ الحالة ->
# البوست نزل 8 مرات. الحارس ده بيكشف النمط قبل ما يوصل للworkflow.
gate "فهرس البحث محدّث" python3 tools/check_pagefind_fresh.py .
gate "أسماء معرّفة" python3 tools/check_undefined_names.py
gate "هوية المكتبات" python3 tools/check_library_shell.py
# بوابة ختم التحميل: أي مسار تحميل جديد من غير ختم = FAIL (الـQR استثناء مسجّل).
gate "ختم التحميل" python3 tools/check_download_stamps.py .
# بوابة دليل التكلفة: دليل بلا مصدر = FAIL، ومصدر بلا تاريخ = FAIL.
# عدد الأحكام اللي لسه من غير مصدر بيطلع كتحذير — لازم ينزل مع كل دورة فحص.
gate "دليل التكلفة" python3 tools/check_cost_evidence.py .
# بوابة صيغة التاريخ: أي صفحة **جديدة** بتاريخ خام = FAIL (المعتمد: ٢٨ ديسمبر ٢٠٢٦).
# القائمة المجمّدة فيها ٣٥٩ صفحة قديمة، والرقم لازم ينزل مش يزيد.
# توحيد التواريخ: بيحوّل النص الظاهر بس (مش السكربتات ولا الـattributes).
python3 tools/normalize_dates.py .
gate "صيغة التاريخ" python3 tools/check_date_formats.py .
# بوابة النص الظاهر: ISO ظاهر (لاتيني أو هندي) · «الفهرس الموحد» · رقم لاتيني
# في الصفحات العربي-هندية. نفس بوابة السلسلة، بس على مسار النشر نفسه (٢٩ ديسمبر).
gate "النص الظاهر" python3 tools/check_visible_text.py .
gate "الوصف المنشور" python3 tools/check_meta_desc.py
# بوابة حقول البطاقة: قيمة من غير جملة+لينك+تاريخ = FAIL (القيم القديمة مجمّدة).
gate "دليل الحقول" python3 tools/check_attr_evidence.py .
# بوابة التمرير الأفقي: بتشيل overflow-x:clip مؤقتًا وتقيس الحقيقة على ٣٢٠ و٣٩٠.
# الـclip للزائر، والبوابة تشوف اللي وراه (قرار main ٢٨ ديسمبر).
gate "التمرير الأفقي" python3 tools/check_overflow.py .
# (١ يناير ٢٠٢٧) الأرقام المكتوبة في HTML بتتزامن مع stats.json قبل الفحص،
# مش بعده: الرقم كان بيفضل من النشرة اللي قبلها (٢٧ قسمًا بعد ما بقوا ٣٤).
# (١ يناير ٢٠٢٧) /status بتتولد من stats.json، وكانت لسه بتقول ١٤٣٧ سجل
# والسجل ١٥١٨ — الصفحة اللي بيشوفها جوجل من غير JS كانت غلط. التوليد قبل
# مزامنة الأرقام، فالاتنين بيتحسبوا من نفس الملف في نفس التشغيل.
python3 tools/gen_status.py .
python3 tools/sync_numbers.py .
gate "أرقام الصفحات" python3 tools/check_numbers.py .
gate "جملة الروابط" python3 tools/check_link_sentence.py .
# صفحة الأرقام الشفافة ملف مشتق من data/stats.json — تتولّد قبل الفحص،
# وإلا البوابة بتفشل على نسخة قديمة حتى لو الأرقام نفسها صح.
python3 tools/score_records.py
gate "تقييم السجلات" python3 tools/score_records.py --check
python3 tools/gen_numbers.py .
# بلوك /latest الثابت: بيتولّد من data/latest-48h.json قبل الفحص، زي numbers.html.
python3 tools/gen_latest_static.py
# الـJSON-LD للصفحات اللي كروتها بتتغير (زي /latest) بيتولّد قبل الفحص،
# وإلا الفحص بيقارن البلوك الجديد ببيانات منظمة قديمة ويفشل.
python3 tools/gen_jsonld.py
gate "بلوك /latest" python3 tools/gen_latest_static.py --check
# رابط «مكتبة الأدب» في الشريط: صفحات بتتولّد من جديد بتحتاجه يتضاف تاني.
python3 tools/add_lit_nav.py > /dev/null
# والفحص بعده: الإصلاح الصامت بيخفي إن مولّد لسه مش عارف navLit، فالبوابة
# بتفشل لو أي صفحة فيها شريط ومن غير اللينك (٢٩ ديسمبر).
gate "لينك مكتبة الأدب" python3 tools/add_lit_nav.py --check
python3 tools/gen_redirects.py
gate "خريطة التحويلات" python3 tools/gen_redirects.py --check
gate "أرقام بوابة الفرص" python3 tools/check_opps_tracking.py .
# (٣١ ديسمبر، main) الحارسين دول كانوا في CI بس. البوابة اللي في مكان واحد
# ومش في التاني بتدّي إشارة كدابة: ٣١ ديسمبر باتش lit-countries حط هيكس خام،
# والدفعة عدّت محليًا وفشلت في CI.
gate "هيكس CSS خام" python3 tools/check_css_hex.py .
gate "أسماء غير معرّفة في بايثون" python3 tools/check_undefined_names.py .
# (٣١ ديسمبر، main) ١٧١ صفحة كانت بترد ٢٠٠ ومحدش بيوصلها. اللينكات بتتولّد،
# والبوابة بتزحف من / وتفشل لو أي صفحة في الـsitemap مالهاش لينك.
python3 tools/gen_edu_subjects_links.py > /dev/null
gate "لينكات مواد التعليم" python3 tools/gen_edu_subjects_links.py --check
python3 tools/gen_hub_links.py > /dev/null
gate "لينكات صفحات المحطات" python3 tools/gen_hub_links.py --check
# (١ يناير ٢٠٢٧) روابط ثابتة في HTML: ٣٤ قسم على الرئيسية + كل صفحة قانون
# وتعليم مربوطة من صفحة أبوها — الزاحف بيقرا HTML مش جافاسكريبت.
python3 tools/gen_static_index_links.py > /dev/null
gate "روابط ثابتة للأقسام والقوانين والتعليم" python3 tools/gen_static_index_links.py --check
# (١ يناير ٢٠٢٧) نسخة كاش الـSW من محتوى الموقع، مش رقم ثابت.
python3 tools/version_sw.py .
# تهنئة رأس السنة — بتنتهي لوحدها بتاريخ في الأداة
python3 tools/ny_greeting.py .
# (٢ يناير ٢٠٢٧، main) اسم المكتبة الكامل في كل عنوان — بعد كل المولّدات
# (record_page_generator وgen_og بيعيدوا كتابة العنوان)، وقبل بوابات النهاية.
python3 tools/brand_titles.py > /dev/null
gate "اسم المكتبة الكامل في العناوين" python3 tools/brand_titles.py --check
gate "صفر صفحة يتيمة" python3 tools/check_orphans.py
# (٣١ ديسمبر) قاعدة تباين ليلي اتحذفت من HEAD في كوميت اتبنى على شجرة أقدم،
# واللايف نشر HEAD صح فرجعت صفحات لنص مش مقروء. البوابة بتمنع التكرار.
gate "قواعد التباين الليلي" python3 tools/check_dark_rules.py
bash tools/check_canonical.sh

if [ ${#UNMEASURED[@]} -gt 0 ]; then
  echo
  echo "⚠ غير مقيس — ${#UNMEASURED[@]} بوابة ماقدرتش تقيس في البيئة دي: ${UNMEASURED[*]}"
  echo "  المحتوى اتنشر، بس الحماية دي مش شغالة هنا. ثبّت الأداة الناقصة (poppler / Playwright) عشان تبقى مقيسة."
fi
python3 tools/check_middleware.py
