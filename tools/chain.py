#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The one regeneration order. Run this before every publish.

Order matters: the feed is rebuilt after the posters and the queue captions (the
feed carries their byte sizes and numbers), and the JSON-LD is written after the
cards are prerendered (it counts them).

    python3 tools/chain.py
"""
import subprocess
import sys

STEPS = [
    # محلي وحتمي وبلا شبكة: يضمن إن كل سجل عنده card_required/tier_kind/recheck_by
    # قبل أي توليد. الأرشيف واستخراج الرخصة **مش** هنا — دول بيكلموا خدمات خارجية
    # ومكانهم .github/workflows/evidence-refresh.yml عشان 429 مايوقفش النشر.
    # (٢ يناير ٢٠٢٧، main — مراجعة المحتوى) «مجاني» لازم معاها حدّها. الحقل
    # المخزّن بيتزامن مع اللابل اللي بيتعرض، وبعدها البوابة بتقيس — عشان
    # البوابة تقيس حقيقة واحدة مش نسختين.
    ['python3', 'tools/set_cost_cap.py', '.', '--sync-label', '--apply'],
    ['python3', 'tools/check_free_claims.py', '.'],
    ['python3', 'tools/free_terms.py', '.', '--backfill-unknown'],
    ['python3', 'tools/gen_free_alt.py'],
    # جسر دليل الأرشيف → زر «نسخة مؤرشفة» (قبل gen_views عشان البطاقة تطلع بيه)
    ['python3', 'tools/link_archive_evidence.py', '.'],
    ['python3', 'tools/link_archive_evidence.py', '.', '--check'],
    # (٣١ ديسمبر) التقييم بيتحسب من canonical قبل gen_views عشان الـviews تشيله
    ['python3', 'tools/score_items.py', '.'],
    ['python3', 'tools/gen_views.py', '.'],
    # (٣٠ ديسمبر ٢٠٢٦) سطر «آخر فحص للروابط» كان مكتوب بالإيد في library_shell.json
    # وبيقادم بصمت (/life كانت بتطبع ٢٥ ديسمبر والداتا ٢٩). بيتحسب من الداتا قبل
    # build_stats (اللي بيقراه) وقبل unify_library_shell (اللي بيكتبه في الهيرو).
    ['python3', 'tools/sync_library_check_dates.py'],
    ['python3', 'tools/build_stats.py', '.'],
    # (٢ يناير ٢٠٢٧، main — نتايج مجلس الذكاء الاصطناعي) خطة تغطية الحقول بتتولّد من
    # الداتا مش بتتكتب بالإيد: أي رقم في docs/DATA-COVERAGE.md بيتحسب هنا، والبوابة
    # بتمنع الملف يقدم عن الداتا.
    ['python3', 'tools/gen_coverage.py', '.'],
    ['python3', 'tools/gen_coverage.py', '.', '--check'],
    ['python3', 'tools/apply_stats.py', '.'],
    ['python3', 'tools/sync_numbers.py', '.'],
    # (١ يناير ٢٠٢٧، main) /status كانت بتشيل أرقام إمبارح: stats.json بيتولّد في
    # التشغيل ده، لكن الصفحة نفسها ماب تتولّدش، فبتفضل على أرقام النشرة اللي قبلها.
    ['python3', 'tools/gen_status.py', '.'],
    # صفحات /r/ كانت بتتولد بالإيد، فكل مورد جديد بيكسر النشر لحد ما حد
    # يفتحها. هنا بقى جزء من السلسلة: تتولد من البيانات الحالية قبل أي
    # زخرفة (CSP/og/PWA/preload) اللي بتتضاف بعد كده على كل الصفحات.
    # قائمة الأولويات مشتقة — تتولّد من canonical + صفحات r/ قبل المولّد،
    # عشان أي سجل جديد في المكتبة ياخد صفحته من غير تدخل يدوي.
    ['python3', 'tools/sync_record_pages_priority.py'],
    ['python3', 'tools/record_page_generator.py', '--canon', 'data/canonical.json',
     '--pri', 'data/record_pages_priority.json', '--out', 'r', '--limit', '0'],
    # ١:١ بين الفهرس وصفحات السجل: سجل بلا صفحة = ٤٠٤ للزائر (تكررت ٣ مرات)
    ['python3', 'tools/check_record_pages.py', '.'],
    ['python3', 'tools/sync_notes.py'],
    ['python3', 'tools/add_batch.py', '--sync-expect'],
    ['python3', 'tools/gen_islamic.py'],  # before gen_og: نفس السبب — gen_og بيرجّع وسوم og
    ['python3', 'tools/gen_life.py'],  # before gen_og: gen_og adds the og:* tags back
    ['python3', 'tools/check_life.py', '.'],  # كل صفحة في الدليل لازم تعرض تاريخ تحققها
    ['python3', 'tools/gen_og.py'],
    ['python3', 'tools/gen_posters.py'],
    # (٢ يناير ٢٠٢٧، main) كروت الأقسام مابقتش متكومّتة: رقم متجمّد في صورة
    # ممنوع يخرج للناس. بتتولّد هنا وقت النشر من canonical، وبعدها بوابة
    # الأرقام/الشرائح بتمنع أي كارت قديم.
    ['python3', 'tools/gen_section_cards_all.py'],
    ['python3', 'tools/check_section_cards.py'],
    # (٢ يناير ٢٠٢٧، main — قرار «أ») الـguid معرّف ثابت مش وقت. تنبيه بس،
    # مش فشل: الوقت المعتمد الوحيد هو `slot`، والتحذير بيمنع قراءة الاسم كموعد.
    ['python3', 'tools/check_guid_slot.py', '.'],
    ['python3', 'tools/sync_queue_numbers.py'],
    ['python3', 'tools/gen_feed_xml.py'],
    ['python3', 'tools/gen_feed.py'],
    ['python3', 'tools/gen_changelog.py'],
    ['python3', 'tools/gen_library_export.py', '.'],  # بطاقة المورد لكل سجل (JSON/CSV)
    # صفحة الكتب المجانية: بتتولّد من data/free_books.json — المكتبة بتدل على
    # المصادر ومش بتنشر محتواها (قرار main ٢٨ ديسمبر).
    ['python3', 'tools/gen_free_books.py', '.'],
    # صفحات المراجع (/refs/): بتتولّد من data/refs.json، ومفيش صف مكتوب بالإيد
    ['python3', 'tools/gen_refs.py', '.'],
    # (٢ يناير ٢٠٢٧، main — أمر محمد) كل برومبتات المكتبة في ملف واحد للنقل لكلود.
    # بيتولّد من نفس البيانات، فالبرومبت الجديد بيدخل الملف لوحده.
    ['python3', 'tools/gen_prompts_library.py', '.'],
    ['python3', 'tools/gen_prompts_library.py', '.', '--check'],
    ['python3', 'tools/prerender_lists.py'],
    # /new كان بيتولّد بالإيد برّه السلسلة، ففضل متجمّد على ٢٠ ديسمبر ٨ أيام
    # بينما الفهرس بيعدّ إضافات ٢٢–٢٨. نفس نمط /r/ و sa-index.
    # first_seen: تاريخ إضافة حقيقي، بيتكتب مرة واحدة ومايتغيّرش. لازم قبل gen_new.
    ['python3', 'tools/stamp_first_seen.py', '.'],
    ['python3', 'tools/gen_new.py', '.'],
    ['python3', 'tools/gen_new.py', '.', '--check'],
    ['python3', 'tools/gen_jsonld.py'],
    ['python3', 'tools/gen_about_state.py'],
    ['python3', 'tools/gen_sec_stats.py'],
    ['python3', 'tools/team_status.py', '.'],  # الحالة من الأدلة، قبل الصفحة اللي بتعرضها
    ['python3', 'tools/gen_team_page.py', '.'],
    ['python3', 'tools/gen_laws_index.py'],
    # صفحات القوانين بتيجي من مولّد خارج الريبو: نطبّعها (skip + main#main + علامات
    # laws-stat) قبل أي فحص، وإلا audit_a11y وlaws_stat بيوقفوا الـchain.
    ['python3', 'tools/laws_normalize.py', '.'],
    ['python3', 'tools/laws_stat.py', '.'],
    ['python3', 'tools/gen_tasks.py'],
    ['python3', 'tools/gen_lit.py'],
    # المساعدين: كانوا برّه السلسلة، والفهرس المدمج كان ١٠٩ مصدر بدل ٢١٠
    ['python3', 'tools/gen_assistants.py', '.'],
    # «تابعنا» لازم بعد كل مولّد صفحات: gen_islamic/gen_tasks بيعيدوا بناء الصفحة
    # من غير البلوك، فمن غيره أي run للchain بيمسحه من ٤٨٠ صفحة.
    ['python3', 'tools/add_footer_link.py'],  # لينك «كيف يعمل الفريق» في فوتر كل صفحة
    # «مكتبة الأدب» في الشريط: مولّدات الهيدر (gen_life وغيرها) مش عارفة navLit،
    # فأي run للchain كان بيمسح اللينك من ١٦ صفحة في life/ (اتكشف ٢٩ ديسمبر).
    # الخطوة دي بتضيفه بعد المولّدات، والفحص بيفشل لو رجع ناقص في أي صفحة.
    ['python3', 'tools/add_lit_nav.py'],
    ['python3', 'tools/add_lit_nav.py', '--check'],
    # تصدير Dublin Core (JSON + CSV) من canonical — لازم قبل gen_downloads
    # لأن صفحة التحميلات بتقيس حجم الملفين وتعدد سجلاتهم من الملف نفسه.
    ['python3', 'tools/gen_dublin_core.py', '.'],
    ['python3', 'tools/gen_dublin_core.py', '.', '--check'],
    ['python3', 'tools/gen_downloads.py'],  # صفحة التحميلات من data/downloads.json
    # صور الهيرو بعد كل المولّدات: gen_islamic/gen_lit/gen_life بيعيدوا بناء
    # صفحاتهم من غير رابط hero-images.css ولا كلاس lib-<slug>، فمن غير الخطوة
    # دي أي تشغيل للـchain بيكسر بوابة صور الهيرو (حصل ٢٨ ديسمبر).
    # توحيد هوية المكتبات لازم بعد كل مولّد (gen_life/gen_islamic بيعيدوا بناء
    # صفحاتهم من قوالب قديمة: هيرو مختلف، شريط ١١ عنصر بدل ١٤، ومفيش سطر تاريخ).
    ['python3', 'tools/unify_library_shell.py'],
    # تطبيق تاني قبل الفحص: المولّدات اللي بعد السطر ٢٧ (زي gen_life) بتعيد
    # بناء الصفحات، فالتاريخ المحسوب لازم يتحدّث بعدهم مش قبلهم.
    ['python3', 'tools/sync_library_check_dates.py'],
    ['python3', 'tools/sync_library_check_dates.py', '--check'],
    ['python3', 'tools/apply_hero_images.py', '.'],
    # طبقة الهوية ٣.٠: نفس سبب hero-images — المولّدات بتعيد بناء الصفحات من
    # غير الرابط، فمن غير الخطوة دي أي run للـchain بيرجّع الهوية القديمة.
    ['python3', 'tools/apply_brand3.py', '.'],
    ['python3', 'tools/apply_brand3.py', '.', '--check'],
    # أرقام الصفحات تاني بعد المولّدات: gen_islamic/gen_life بيرجّعوا الصفحات من
    # غير stats.js، وsync_numbers اللي فوق بيشتغل قبلهم — فالنتيجة drift عند البوابة.
    ['python3', 'tools/sync_numbers.py', '.'],
    ['python3', 'tools/check_page_shell.py', '.'],  # الهيرو جوه <html> مش فوقه
    ['python3', 'tools/apply_i18n.py', '.'],
    ['python3', 'tools/apply_i18n.py', '.', '--check'],
    ['python3', 'tools/apply_ezzbot.py', '.'],
    ['python3', 'tools/apply_ezzbot.py', '.', '--check'],
    ['python3', 'tools/add_follow_block.py'],
    # (٢ يناير ٢٠٢٧، main) بلوك المجموعات لازم يبقى آخر حاجة قبل الفوتر، وده
    # بيتم بعد add_follow_block (اللي بيحط قسم community في الآخر) وإلا البلوك
    # بيقع فوقه. الأداة idempotent و--check بيحمي الترتيب.
    ['python3', 'tools/kgrid_last.py'],
    ['python3', 'tools/kgrid_last.py', '--check'],
    ['python3', 'tools/add_pwa.py'],  # manifest + apple-touch + /pwa.js على كل صفحة (بعد المولّدات)
    ['python3', 'tools/check_endpoints.py', '.'],  # المساعد لازم يمر على /api/ask — يفشل بدل ما يرجع للرابط القديم
    ['python3', 'tools/preload_fonts.py', '.'],
    ['python3', 'tools/add_csp.py', '.'],  # CSP لأي صفحة ناقصاها (opps/، team-work، صفحات المصادر)
    ['python3', 'tools/inject_counter.py', '.'],  # العدّاد على كل صفحة منشورة
    ['python3', 'tools/check_fonts.py', '.'],  # وسم preload واحد وصح في كل صفحة
    ['python3', 'tools/check_counter.py', '.'],
    ['python3', 'tools/check_numbers.py', '.'],
    ['python3', 'tools/check_css_hex.py'],  # أي زيادة هيكس خام في CSS = ملف رجع لنسخة قديمة  # أي رقم معلن لازم يطابق data/stats.json
    ['python3', 'tools/check_css_decls.py'],  # كل تصريح CSS لازم يكون فيه اسم خاصية
    ['python3', 'tools/check_edu_subjects.py', '.'],  # صفحات التعليم مش مولّدة — الفحص ده هو خطوة الـchain بتاعتها  # آخر خطوة: أي صفحة اتولدت فوق تاخد preload الخط
    # آخر خطوتين: بعد كل مولّد/مُدخِل بيلمس صفحة، عشان تاريخ الصفحة والـsitemap
    # ما يتغيّروش بين تشغيلين (كان ده سبب فشل بوابة idempotency في CI).
    # تاريخ ظاهر باللاتيني في صفحة مولّدة = فشل بوابة الصيغة. الترجمة هنا قبل
    # page_dates/gen_sitemap عشان بصمة الصفحة تتحسب بعد آخر تعديل عليها، والبوابة
    # في الآخر تفشل بدل ما المخرج يبوظ بصمت (٢٨ ديسمبر: ٤٠ صفحة رجعت لاتيني).
    # noindex للصفحات الوظيفية (بحث · مفضلة · أخطاء · تفويض · مسودة محلية)
    # قبل gen_sitemap عشان تخرج منه أوتوماتيك.
    ['python3', 'tools/gen_noindex.py', '.'],
    # بيانات منظمة (JSON-LD) لكل صفحة محتوى من خريطة المسار — بعد مولّدات
    # الصفحات وقبل تواريخ الصفحات.
    ['python3', 'tools/gen_schema.py', '.'],
    ['python3', 'tools/localize_dates.py', '.'],
    # بريد التواصل في الفوتر — آخر خطوة، بعد كل المولّدات اللي بتعيد كتابة الصفحات
    ['python3', 'tools/brand_meta.py'],
    # (١ يناير ٢٠٢٧) عناوين الميتا بأرقام منسّقة من stats.json — السكربت ده
    # كان موجود ومش موصول بالـchain، فـcatalog فضل 1105 بدون فاصلة.
    # (٢ يناير ٢٠٢٧، main) سطر «حسب تصنيف الجهة» كان بره الـchain، فقعد
    # بأرقام قديمة على الرئيسية وهو بيدّعي إنها من الداتا.
    ['python3', 'tools/sync_free_basis.py'],
    # (٢ يناير ٢٠٢٧، main) بوابة جمع التفاصيل — بعد توليد السطر وقبل أي نشر.
    ['python3', 'tools/check_breakdown_sums.py'],
    ['python3', 'tools/sync_page_meta.py'],
    ['python3', 'tools/dc_meta.py'],
    ['python3', 'tools/add_contact.py', '.'],
    # مولّد الروابط — مرتين متتاليتين (٢٧ ديسمبر): المرة الأولى بتلفّ الروابط الخام في الصفحات
    # اللي موجودة، والتانية بتلمّ اللي ظهر بعد المولّدات اللي بتعيد كتابة الصفحات في نفس الدورة.
    # قبل كده كان بيتشغّل برّه الـchain، و٢٦ نص مشفّر فضلوا ظاهرين لحد ما اتشغّل بإيد تاني مرة.
    ['python3', 'tools/wrap_source_urls.py'],
    ['python3', 'tools/wrap_source_urls.py'],
    # بوابة: أي رابط مصدر خام (percent-encoded طويل) في صفحة = فشل، بدل ما الزائر يشوف %D8%A7
    ['python3', 'tools/wrap_source_urls.py', '--check'],
    # «عدد الموارد» الثابت في صفحات المكتبات يتولد من الكروت نفسها (مش مكتوب بإيد)
    ['python3', 'tools/sync_count_lines.py'],
    ['python3', 'tools/sync_count_lines.py', '--check'],
    # فهرس بحث بوابة الفرص: ملف واحد صغير بدل ١٤ طلب على نت ضعيف
    ['python3', 'tools/gen_opps_index.py'],
    ['python3', 'tools/gen_opps_index.py', '--check'],
    # صفحة الأرقام الشفافة: كل رقم من data/stats.json ومعه ملفه
    # التقييم الآلي بوزنات البرومبت (قرار main ٣١ ديسمبر) — قبل gen_numbers
    # لأن صفحة الأرقام بتعرض منهجيته وتوزيعه من data/scores.json.
    ['python3', 'tools/score_records.py', '.', '--all'],
    ['python3', 'tools/score_records.py', '.', '--check'],
    ['python3', 'tools/gen_numbers.py'],
    ['python3', 'tools/gen_numbers.py', '--check'],
    # صفحة ملاحظات الفريق (noindex): الملاحظات التحريرية مكانها هنا مش في وصف
    # الزائر (٢٩ ديسمبر — DEV-0048 وAI-0014 وBOOK-0011).
    ['python3', 'tools/gen_notes_admin.py'],
    # بوابة الأرقام الظاهرة: هندية-عربية في /numbers و/opps (قرار main ٢٩ ديسمبر).
    # أي رقم لاتيني بيرجع في نص ظاهر = فشل، بدل ما الصفحة تفقد لغتها البصرية.
    # الإصلاح قبل الفحص: apply_stats وgen_numbers بيكتبوا أرقام لاتينية في
    # الصفحات الوصفية، فالتحويل لازم يكون خطوة مش فحص بس (٢٩ ديسمبر).
    ['python3', 'tools/ar_digits.py'],
    ['python3', 'tools/ar_digits.py', '--check'],
    # حقل checked العلوي في islamic_sources: كان مكتوب بإيد ومش بيتحدّث،
    # فبات قديم بينما المصادر اتفحصت بعده (٢٩ ديسمبر). الفحص بيمنع رجوعه.
    ['python3', 'tools/check_islamic_checked.py'],
    # بوابة النص الظاهر (مصفوفة مسؤول الجودة ٢٩ ديسمبر): ISO ظاهر (لاتيني أو
    # هندي) · «الفهرس الموحد» · رقم لاتيني في الصفحات العربي-هندية. الاختبار
    # الذاتي بيسبق الفحص، عشان بوابة مكسورة ما تعدّيش وهي ساكتة.
    ['python3', 'tools/check_visible_text.py', '--selftest'],
    ['python3', 'tools/check_visible_text.py', '.'],
    # بوابة الوصف المنشور: أي meta description / og:description مقطوع في نص
    # كلمة = فشل (٢٩ ديسمبر: /r/DEV-0048 خلص بـ«مج»).
    ['python3', 'tools/check_meta_desc.py'],
    # بوابة عناوين المشاركة (٣١ ديسمبر ٢٠٢٦): og:title/og:description/twitter:*
    # لازم تخص الصفحة نفسها. /paths و/numbers و/adawat و/search-all و/books و/new
    # ورّثوا عنوان «عن المكتبة» أو «بوابة الفرص» من القوالب، فكان اللينك بيتشارك
    # بعنوان صفحة تانية. الفحص بيمسك النسخ من قالب ومن غير ما يلمس العناوين
    # القصيرة المقصودة (صفحات السجلات).
    ['python3', 'tools/check_og_titles.py', '.'],
    # (٢ يناير ٢٠٢٧) ممنوع أي رابط قديم للمكتبة في أي صفحة
    ['python3', 'tools/check_social_links.py'],
    # بوابة مقاييس صفحة السجل (١ يناير ٢٠٢٧) — درس ٢٩ ديسمبر: brand3.css كبّر
    # صف السجل ٢٨→٣٠px، والـ١٧px الزيادة دفعوا صف «الرابط الرسمي» تحت شريط
    # «أدوات العرض» في أول شاشة على ٣٩٠px. البوابة بتقيس ارتفاع الصف وتقاطع نص
    # الرابط مع الشريط على ٣ صفحات /r/ حقيقية. محتاجة كروم + node.
    # مشغّلة الآن على السقف ٣١px (الوضع الحالي ٣٠٫٤ — الهدف ٢٨).
    # مقفولة لحد ما /r/AI-0001 يتصلح: نص «الرابط الرسمي» لسه مغطي ٢٠٫٩px.
    # (٢ يناير ٢٠٢٧) الفاحص ده بيقيس **اللايف** مش الشجرة، فجوه السلسلة بيدّي
    # إنذار مش فشل: الفشل هنا بيمنع نشر الإصلاح اللي هو نفسه اللي بيصلحه.
    # الفحص الحاجز بقى بعد النشر في deploy.yml (على النسخة اللي اتpublished).
    ['node', 'tools/check_record_row.js', '--allow-unmeasured', '--warn-only'],
    # حارس الصفات: أي صفة بتقول حاجة (مش unknown) بلا source+evidence+checked = فشل.
    # اتختبر على التلات حالات: سليم 0 · فاسد 1 · مش قادر يقيس 3.
    ['python3', 'tools/check_attrs.py'],
    # نسخ الأصول في الآخر خالص: أي مولّد بعدها بيمسح ?v= من الصفحات
    # (٣١ ديسمبر ٢٠٢٦) /paths بقى بيتولد من data/learning_paths.json + موارد
    # المكتبة الحقيقية: ١٧ مسار، كل خطوة سجل موجود. قبل version_assets عشان
    # هاش الأصول يتكتب على الصفحة النهائية.
    ['python3', 'tools/gen_paths_page.py', '.'],
    ['python3', 'tools/gen_paths_page.py', '.', '--check'],
    # فهرس الأقسام: صفحة واحدة بتنادي صفحات `catalog/s/*.html` الـ٢٦ (قرار main
    # ٣١ ديسمبر). قبل version_assets عشان البصمة تتكتب على النسخة النهائية.
    ['python3', 'tools/gen_sections_index.py', '.'],
    ['python3', 'tools/gen_sections_index.py', '.', '--check'],
    ['python3', 'tools/version_assets.py', '.'],
    ['python3', 'tools/version_assets.py', '.', '--check'],
    ['python3', 'tools/check_date_formats.py', '.'],  # بوابة: أي تاريخ لاتيني ظاهر = فشل
    # فهرس البحث (data/sa-index.json) بقى جزء من السلسلة: كان بيتشغّل بالإيد،
    # ففضل ٧٨١/٦٠ والصفحة بتعلن أرقام قديمة (اتكشف ٢٨ ديسمبر مع الهوية ٣.٠).
    ['python3', 'tools/gen_sa_index.py'],
    ['python3', 'tools/check_sa_index.py', '.'],
    # (٣١ ديسمبر ٢٠٢٦) بصمة الصفحة وتاريخها لازم تتحسب **بعد** آخر مولّد.
    # كانت قبل gen_notes_admin/gen_sa_index فبتسجل بصمة قديمة لصفحتين،
    # والبوابة كانت بتفشل كل مرة لأن أول تشغيل بيختلف عن التاني.
    # (١ يناير ٢٠٢٧) وصف مشترك بين صفحتين = جوجل بيختار وصفه هو بدل وصفنا.
    # الأداة بتقدّم الوصف بعنوان الصفحة، idempotent، ولازم تشتغل بعد آخر مولّد
    # وقبل page_dates عشان البصمة تتحسب على النص النهائي.
    ['python3', 'tools/dedupe_descriptions.py', '.'],
    ['python3', 'tools/dedupe_descriptions.py', '.', '--check'],
    # dedupe بيغيّر الوصف، والـJSON-LD بيقرا الوصف — فgen_schema لازم يلحق تاني
    # وإلا البوابة تقول ١٠ صفحات «محتاج توليد» (اتقاست ١ يناير ٢٠٢٧).
    # (١ يناير ٢٠٢٧) gen_schema بعد مولّد الروابط: البلوك اللي بيضيفه المولّد
    # لـlaws/index.html كان بيتمسح بعد ما الـschema يتولد قبله، فالبوابة كانت
    # تلاقي الصفحة «محتاجة توليد» وتوقف النشر كله.
    ['python3', 'tools/gen_static_index_links.py'],
    ['python3', 'tools/gen_static_index_links.py', '--check'],
    ['python3', 'tools/gen_schema.py', '.'],
    # (١ يناير ٢٠٢٧) روابط ثابتة للزاحف: ٣٤ قسم على الرئيسية + كل صفحة قانون
    # وتعليم من صفحة أبوها. لازم بعد gen_laws_index/gen_assistants (بيعيدوا
    # بناء الصفحات) وقبل page_dates/gen_sitemap عشان البصمة والخريطة تلحق.
    # (٢ يناير ٢٠٢٧، main) اسم المكتبة الكامل في عنوان كل صفحة وog:site_name —
    # «ezz-library» بتتلخبط في البحث. قبل page_dates عشان البصمة تلحق.
    # (٢ يناير ٢٠٢٧) sameAs في Organization من السجل — بعد أي مولّد بيكتب head
    # (٢ يناير ٢٠٢٧) بصمة ?v= لكل CSS/JS — من غيرها تعديل CSS مايوصلش للزائر
    ['python3', 'tools/fingerprint_assets.py'],
    ['python3', 'tools/gen_sameas.py'],
    ['python3', 'tools/brand_titles.py'],
    ['python3', 'tools/brand_titles.py', '--check'],
    # (٢ يناير ٢٠٢٧) page_dates بعد كل خطوة بتعيد كتابة الصفحات: كان بياخد
    # البصمة قبل bundle/dc_meta/analytics، فالتشغيل التاني يشوف الصفحات
    # اتغيّرت ويحدّث data/page_dates.json — وده اللي كان بيخلي بوابة
    # الـidempotency حمرا على كل نشرة. دلوقتي البصمة على النص النهائي.
    ['python3', 'tools/page_dates.py'],
    ['python3', 'tools/gen_sitemap.py'],
    # آخر خطوة: البيكون لازم يتحط بعد كل المولّدات اللي بتعيد كتابة الصفحات
    ['python3', 'tools/bundle_css.py'],         # حزمة CSS واحدة للرئيسية (LCP)
    ['python3', 'tools/dc_meta.py', '.'],       # Dublin Core على كل الصفحات مش السجلات بس (٢ يناير ٢٠٢٧)
    ['python3', 'tools/analytics.py', '.'],     # البيكون — آخر مولّد بيلمس الصفحات
    ['python3', 'tools/page_dates.py'],         # بصمة الصفحات بعد آخر تعديل
    ['python3', 'tools/gen_sitemap.py'],        # الخريطة من البصمة النهائية

]


def main():
    bad = 0
    for cmd in STEPS:
        r = subprocess.run(cmd, capture_output=True, text=True)
        tail = (r.stdout.strip().splitlines() or [''])[-1][:120]
        print('%-34s rc=%d %s' % (' '.join(cmd[1:2]), r.returncode, tail))
        if r.returncode:
            bad += 1
            print((r.stderr or r.stdout)[-400:    # (٢ يناير ٢٠٢٧، main) **آخر خطوة**: أي مولّد بعد version_assets كان
    # بيرجّع الصفحة من قالبه من غير `?v=`، ف١٩٩٨ صفحة كانت بتخدم CSS قديم
    # من الكاش. البصمة بتتثبت في الآخر، والفحص بعدها بوابة.
    ['python3', 'tools/version_assets.py', '.'],
    ['python3', 'tools/version_assets.py', '.', '--check'],
])
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
