# تصدير الفهرس بمعيار Dublin Core

الملفان `data/dublin-core.json` و`data/dublin-core.csv` بيصدّروا كل سجل في
المكتبة بـ**الـ١٥ عنصر بتوع Dublin Core** (DCMI Core Elements)، وبيتولّدوا من
`data/canonical.json` بأمر واحد:

```bash
python3 tools/gen_dublin_core.py .           # يكتب الملفين
python3 tools/gen_dublin_core.py . --check   # يفشل لو الملفات قديمة
```

الاتنين جزء من `tools/chain.py`، فالنشر بيفشل لو الملفات مش مطابقة للبيانات.

## العناصر: كل عنصر جاله من فين

| العنصر | المصدر عندنا | ملاحظة |
| --- | --- | --- |
| `dc:title` | `catalog.name` | الاسم بالعربي |
| `dc:creator` | — | مش مسجّل عندنا، فبيطلع `null` دايمًا |
| `dc:subject` | القسم + التصنيف الفرعي + النوع + الوسوم | مكرّر بيتشال |
| `dc:description` | `catalog.desc` | |
| `dc:publisher` | ثابت: مكتبة عز للذكاء الاصطناعي | ناشر **سجل الميتاداتا**، مش ناشر المورد |
| `dc:contributor` | — | مين راجع السجل مش مسجّل كشخص، فبيطلع `null` |
| `dc:date` | `catalog.added` | تاريخ الإضافة للمكتبة |
| `dc:type` | `catalog.type` | زي: أداة · مرجع · كتاب |
| `dc:format` | — | نوع الملف مش مسجّل، فبيطلع `null` |
| `dc:identifier` | `catalog.url` | الرابط الرسمي |
| `dc:source` | `catalog.source_url` | لازم يبدأ بـ`http`، وإلا `null` |
| `dc:language` | `catalog.lang` | كود اللغة |
| `dc:relation` | — | مش مسجّل، فبيطلع `null` |
| `dc:coverage` | `catalog.country_ar` أو `country` | «غير محدد» بتتحوّل لـ`null` |
| `dc:rights` | `catalog.license_note` | النص المقروء لحدود الاستخدام |

## الامتداد المحلي (`ezz:*`)

حالة الرابط وتصنيف المجانية وتاريخ آخر فحص مش عناصر Dublin Core، فبتطلع
بمقدمة `ezz:` ومكتوب في الملف إنها امتداد محلي:

`ezz:record_id` · `ezz:library` · `ezz:license_code` · `ezz:cost_class` ·
`ezz:cost_ar` · `ezz:link_status` · `ezz:last_checked` · `ezz:evidence_date` ·
`ezz:recheck_by`

## القواعد اللي الملف ماشي عليها

1. **مفيش اختراع قيمة.** العنصر اللي مش عندنا = `null`، مش سلسلة فاضية ومش
   `unknown`. اللي بيقرا الملف يعرف إننا مش بنسجّل الحقل، مش إن السجل ناقص.
2. **كل عنصر موثّق جوه الملف نفسه.** مفتاح `elements` في `dublin-core.json`
   بيقول مصدر كل عنصر، فالملف يشرح نفسه من غير ما تقرا الكود.
3. **الترتيب ثابت** (قسم ثم معرّف) عشان الملف يتقارن نسخة بنسخة و`--check`
   يقدر يفشل لما البيانات تتغيّر والملف ما اتولّدش.
4. **الترخيص منفصل عن الحقوق.** `dc:rights` بيوصف حدود الاستخدام عندنا، وكود
   الترخيص (`external-link` مثلًا) في `ezz:license_code` — مش مخلوطين في جملة.
5. **المكتبة بتفهرس وبتدل، مش بتملك.** حقوق كل مورد عند صاحبه، والمكتبة بتوثّق
   الرابط الرسمي مش بتحفظ المحتوى.

## الاستخدام

- الباحث: `data/dublin-core.csv` بيفتح في Excel أو Google Sheets.
- المطوّر: `data/dublin-core.json` فيه `count` و`elements` و`items`.
- الروابط المنشورة على `/downloads/` في قسم «البيانات المفتوحة».
