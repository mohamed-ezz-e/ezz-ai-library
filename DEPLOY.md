# دليل التشغيل والنشر — مكتبة عز

**آخر تحديث: 25 ديسمبر 2026.** لو لقيت تعليمات في أي ملف تاني بتخالف الملف ده، الملف ده هو الصح.

---

## ١) الموقع بيتنشر فين

| المضيف | العنوان | إزاي بيتبني |
|---|---|---|
| **الأساسي** | `https://ezz-library.pages.dev` | Cloudflare Pages من فرع `main` — ترويسات الأمان من `_headers`، والـfunctions من `functions/api` |
| ~~مرآة~~ | ~~GitHub Pages~~ | **اتشالت ٢٥ ديسمبر ٢٠٢٦** (كوميت `cbf30253`): الـworkflow اتحذف والموقع اتشال من الإعدادات. العنوان القديم بيرجّع 404 «Site not found» — وده المقصود. **مفيش مرآة تانية.** |

الاتنين بيخدموا نفس المحتوى، و**الـcanonical في كل صفحة بيشاور على `pages.dev`** — فالتكرار مش مشكلة SEO. أي تعديل بيوصل للمضيفين بعد الدفع على `main`.

**قاعدة:** مفيش دفع مباشر على `main`. التغيير بيمشي: فرع → PR → بوابة الفحص → دمج.

---

## ٢) تشغيل الموقع عندك

```bash
python3 -m http.server 8080     # من جذر المستودع
# افتح http://localhost:8080
```
مهم: متفتحش `index.html` بالدبل كليك — البحث والمفضلة محتاجين سيرفر.

---

## ٣) مصدر البيانات الوحيد

`data/canonical.json` هو قاعدة البيانات الوحيدة. **ممنوع تعديل أي ملف مولّد باليد:**

| الملف | بيتولّد بـ |
|---|---|
| `resources.json` | `tools/gen_views.py` |
| `catalog/data/catalog.json` | `tools/gen_views.py` |
| `data/stats.json` | `tools/build_stats.py` |
| `team.html` | `tools/gen_team_page.py` |
| `data/team_status.json` | `tools/team_status.py` |

كل رقم معروض في أي صفحة بيتقرأ من `stats.json`. مفيش رقم مكتوب بالإيد.

---

## ٤) دورة النشر الكاملة

```bash
# 1) إضافة (لو فيه دفعة جديدة)
python3 tools/add_batch.py data/<batch>.json     # بيرفض أي عنصر بلا source_url أو license
python3 tools/check_provenance.py . --backfill   # مرة واحدة فقط للسجلات القديمة

# 2) السلسلة الرسمية — الترتيب مهم، ممنوع تجميع الخطوات بإيدك
python3 tools/chain.py

# 3) الحالة والفحوص
python3 tools/team_status.py . && python3 tools/gen_team_page.py .
python3 tools/check_publish.py .        # بوابة: sitemap/canonical/بطاقات/أرقام/مصدر وترخيص
python3 tools/daily_cap.py .            # سقف 25 سجلًا/يوم + إثبات مراجعة كامل لكل جديد
python3 -m pytest -q                    # اختبارات الانحدار

# 4) النشر
git push origin <branch>   →   PR   →   دمج على main
```

**الترتيب في `chain.py` مش اختياري:** البوسترات قبل كابشنات الطابور، و`prerender_lists` قبل `gen_jsonld` (الـJSON-LD بيعدّ البطاقات بعد ما تتكتب في HTML). أي خطوة في غير مكانها بتطلّع أرقام قديمة والفحص ممكن يعدّي وهي غلط.

---

## ٤-ب) المراجعة قبل `reviewed_by` — مش توقيع شكلي

كل سجل أُضيف من **2026-12-25** لازم يعدّي مراجعة بشرية حقيقية، وإثباتها أربعة حقول في `views.catalog`:

| الحقل | معناه |
|---|---|
| `reviewed_by` | اسم المراجع. مرفوض: `auto` / `bot` / `system` / `legacy-batch` / فاضي |
| `reviewed_at` | تاريخ المراجعة — ممنوع يكون قبل تاريخ الإضافة |
| `review_checks.source_opened` | `true` لما المراجع يفتح المصدر بنفسه |
| `review_checks.number_matched` | `true` لما يطابق الرقم/الاسم في المكتبة مع اللي في المصدر |

الختم مش بيحصل تلقائيًا. الطريقة الوحيدة:

```bash
python3 tools/daily_cap.py . --review <EID> --by "اسم المراجع" --source-opened --number-matched
```

من غير `--source-opened` و`--number-matched` مع بعض، الأمر بيرفض. و`--backfill` بيختم **السجلات القديمة قبل 2026-12-25 فقط** بعلامة `legacy-batch`، وما بيلمسش سجلات النهاردة.

---

## ٥) البوابات اللي بتمنع النشر

| Workflow | بيفحص إيه | بوابة؟ |
|---|---|---|
| `canonical-drift.yml` | انحراف بين `canonical.json` والملفات المولّدة | ✅ يفشل |
| `publish-check.yml` | sitemap/canonical، بطاقات HTML، أرقام الرئيسية، سجلات بلا رابط، **مصدر وترخيص** | ✅ يفشل |
| `publish-check.yml` (وظيفة tests) | `pytest` على ثوابت البيانات | ✅ يفشل |
| `link-check.yml` | الروابط المكسورة (lychee) | بلاغ |
| `site-audit.yml` | CSP وnoopener + إتاحة بنيوية | بلاغ |
| `security.yml` | gitleaks + pip-audit | ✅ يفشل |
| `a11y.yml` | axe-core (WCAG 2 A/AA) | ✅ يفشل |
| `lighthouse.yml` | LCP/CLS/TBT | ✅ يفشل |
| `daily-cap.yml` | السقف اليومي (25) + إثبات المراجعة الرباعي | ✅ يفشل |

---

## ٦) الأسرار والإعدادات

| الاسم | النوع | الاستخدام |
|---|---|---|
| `TELEGRAM_BOT_TOKEN` | Repository secret | نشر قناة تليجرام |
| `TELEGRAM_CHAT_ID` | Repository secret | معرّف القناة (افتراضي `@Ezz_library`) |
| `GITHUB_TOKEN` | تلقائي | النشر والنسخ الاحتياطي والبلاغات |

**ممنوع** كتابة أي مفتاح في ملف متتبَّع. `firebase-config.js` فيه مفتاح ويب — وده **مش سر** (بيظهر لكل زائر)، والحماية في قواعد Firestore. أي بلاغ «تسريب مفتاح Firebase» بيُغلق كبلاغ غير صحيح.

---

## ٧) النسخ الاحتياطي

- يومي 03:15 القاهرة: `data/` كأرشيف على Release (استبقاء 30).
- أسبوعي الأحد: snapshot كامل للمستودع (استبقاء 8).
- تشغيل يدوي: Actions → «نسخ احتياطي» → Run workflow.
- الاستعادة: نزّل الأرشيف من Releases وفك ضغطه فوق `data/`، وبعدها `python3 tools/chain.py`.

---

## ٨) الأخطاء الشائعة اللي حصلت فعلًا

| العَرَض | السبب | الحل |
|---|---|---|
| صفحات الأقسام بترجع 404 | لوب في `_redirects` | اتصلح — متضيفش قاعدة بتحوّل المسار لنفسه |
| الموقع بيعرض نسخة قديمة | service worker بيخدم كاش | زوّد رقم الإصدار أو اعمل hard reload |
| الأرقام في الصفحة مش مطابقة لـ`stats.json` | خطوة من `chain.py` اتخطّت | شغّل `chain.py` كامل ثم `check_publish.py` |
| 112 سجل بلا رابط | دفعة قديمة | `check_publish.py` بيمسكها دلوقتي |
| صفحة القسم بتبان فاضية في الزحف | كانت بتُبنى بـJS بس | اتصلح: `prerender_lists.py` بيكتب البطاقات في HTML |

---

## ٩) قبل أي إصدار كبير

1. `python3 -m pytest -q` — لازم يعدّي.
2. `python3 tools/check_publish.py .` — لازم يعدّي.
3. `python3 tools/daily_cap.py .` — السقف والمراجعة.
4. افتح `/team` وتأكد إن الحالات اتحدثت.
5. بعد الدمج: افتح الصفحة اللايف بـ`?v=...` (كسر كاش) وتأكد من الأرقام.
