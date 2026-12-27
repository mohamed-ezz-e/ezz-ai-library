# البيانات: مصدر واحد وملفات مولّدة

## المصدر الوحيد
`data/canonical.json` هو قاعدة البيانات الوحيدة. كل مورد أو بطاقة أو رقم في الموقع بيتولّد منه.

## ملفات مولّدة (ممنوع تعديلها باليد)
| الملف | مين بيقراه | بيتولّد بـ |
|---|---|---|
| `resources.json` | `app.js` (الرئيسية وصفحات المكتبة) | `tools/gen_views.py` |
| `catalog/data/catalog.json` | `catalog/assets/catalog.js` (الفهرس) | `tools/gen_views.py` |
| `data/stats.json` | `stats.js` (كل رقم معروض في أي صفحة) | `tools/build_stats.py` |

## حالة الكشف (محفوظة، مش مولّدة)
`data/candidates.json` بيكتبه `tools/discover.py` وهو **محفوظ في الريبو عن قصد**: أي وكيل جديد لازم يلاقي شغل اللي قبله. اللي اتقيّم بيفضل جواه بـ`status` و`reason` و`judged_by`/`judged_at`، و`discover.py` بينقلهم مع كل تشغيل. الملف مش منشور على الموقع (مش في `tools/deploy_allow.txt`).

## شكل الـcanonical
- `views.library` و`views.catalog`: بيانات كل عرض كما هي (meta + sections + ترتيب المعرفات). العرضين ليهم نطاقين مختلفين عن قصد: المكتبة الرئيسية ١١ قسمًا، والفهرس ٢٥ قسمًا.
- `entries[]`: كل بطاقة مرة واحدة، فيها `views` (نفس السجل بكامل حقوله لكل عرض)، و`links` (روابط مطبَّعة للتجميع بس)، و`order` (مكانها في كل عرض)، و`match`:
  - `exact` = نفس الرابط في العرضين.
  - `name` = نفس الاسم الرسمي برابط مختلف (٤ صفحات سمارت شيت).
  - `none` = موجودة في عرض واحد بس.
- `group`: بيتحدد لما أكتر من بطاقة تشترك في نفس الرابط. **التجميع للعرض فقط — مفيش بطاقة بتتحذف أو بتتدمج.**

## دورة العمل
```bash
python3 tools/build_canonical.py .    # يبني الـcanonical ويلم أي تعديل اتعمل مباشرة في الملفين
python3 tools/gen_views.py .          # يكتب resources.json و catalog/data/catalog.json
python3 tools/build_stats.py .        # يكتب data/stats.json
python3 tools/apply_stats.py .        # يوصّل الأرقام في الصفحات (مرة واحدة لكل صفحة جديدة)
python3 tools/verify_roundtrip.py .   # ٤٠ فحص: مفيش سجل ضاع، والمولد بيطلع الملفين بايت-بايت زي المنشور
```

## قواعد
1. ممنوع رقم مكتوب باليد في صفحة: الرقم بيتضاف لـ`stats.json` والصفحة بتقراه بـ`data-stat="..."`.
2. `meta.count` و`meta.total` و`sections_live/partial` و`verified` و`checked` بيتحسبوا وقت التوليد، مش بيتكتبوا.
3. الأصل هو الـcanonical. `build_canonical.py` استيراد عكسي للاسترجاع أو الهجرة فقط: بيلتقط أي تعديل مباشر في الملفين، ومش جزء من الدورة العادية.
4. فحص الانحراف: `bash tools/check_canonical.sh` — بيرفض أي فرق بين الـcanonical والملفات المولّدة أو أي رقم مش مطابق، وبيتشغّل تلقائيًا في CI على كل دفعة.

## `free_facts` — الطبقة المجانية الحقيقية

أي بطاقة «مجاني جزئيًا» (أو مدفوعة ليها طبقة مجانية) بتاخد الحقل ده جوه سجل العرض:

```json
"free_facts": {
  "free": "٣ مشاريع/شهر",
  "quality": "٧٢٠p · ٣٠ ثانية",
  "wm": false,
  "comm": true,
  "src": "https://…/pricing",
  "checked": "2026-12-23"
}
```

- `free` المجاني بالظبط (كام وكام مرة) · `quality` أقصى مدة/دقة · `wm` علامة مائية (true/false) · `comm` استخدام تجاري (true/false).
- `src` رابط الصفحة اللي منها الأرقام، و`checked` تاريخ قراءتها. ممنوع رقم من غير `src`.
- الحارس: `tools/check_free_facts.py` (خطوة ١٤/١٤ في `check_canonical.sh`).
