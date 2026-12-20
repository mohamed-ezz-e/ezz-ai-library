# نموذج البيانات — بوابة عز للفرص

قاعدة البيانات ملفات JSON ثابتة تُقرأ من المتصفح. لا خادم ولا قاعدة بيانات مدفوعة. هذا الملف يشرح الجداول والحقول ومقابلها في بطاقات الفرص التي طلبها محمد عز (29 حقلًا للدورة، 29 للمنحة).

## 1. الجداول

| الجدول | الملف | الغرض |
| --- | --- | --- |
| `Organizations` | `lookups.json` → `organizations` | الجهات: حكومية، جامعة، دولية، أهلية، خاصة، منصة. |
| `Countries` | `lookups.json` → `countries` | الدول والمناطق (مصر، المجر، أوروبا، السعودية، الصين، تركيا، عالمي). |
| `Fields` | `lookups.json` → `fields` | 40 مجالًا تدريبيًا، قابلة للتوسع من لوحة الإدارة دون كود. |
| `Educational_Levels` | `lookups.json` → `levels` | ثانوي، بكالوريوس، ماجستير، دكتوراه، ما بعد الدكتوراه، زمالة، تبادل، تدريب صيفي، لغة، دراسة قصيرة، تطوير مهني، موهوبون. |
| `Languages` | `lookups.json` → `languages` | العربية، الإنجليزية، الصينية، التركية، المجرية. |
| `Funding_Types` | `lookups.json` → `funding_types` | 12 نوع تمويل من «تمويل كامل» إلى «دعم غير مغطٍّ بالكامل». |
| `Course_Cost_Types` | `lookups.json` → `course_cost_types` | 7 أنواع تكلفة للدورات (محتوى مجاني، شهادة مدفوعة، رسوم اختبار…). |
| `Official_Sources` | `lookups.json` → `sources` | كل مصدر رسمي مع تصنيفه A–F وتاريخ فحصه. |
| `Training_Programs` / `Scholarships` / `Fellowships` / `Opportunities` | `opps-*.json` → `opportunities` | جدول واحد موحّد لكل الفرص، يميّز بينها الحقل `kind`. |
| `Applications` | داخل كل فرصة → `links` و`steps` | روابط التقديم والإعلان والجهة وخطوات التقديم. |
| `Verification_Logs` | داخل كل فرصة → `evidence` | ما تحقق فعليًا وتاريخه ومصدره. |
| `Deadlines` | داخل كل فرصة → `dates` | الإعلان، الفتح، الإغلاق، الدورة القادمة. |
| `Change_Log` | `meta.json` → `change_log` | كل تغيير في حالة أو موعد، بتاريخه. |
| `Review_Queue` | `meta.json` → `manual_review` | قائمة المراجعة اليدوية ومواعيدها. |
| `User_Alerts` | `localStorage` | تنبيهات الزائر، على جهازه وحده. |
| `Saved_Opportunities` | `localStorage` (مرحلة قادمة) | حفظ الفرص. |
| `Admin_Users` | `localStorage` (أدوار للجلسة) | أدوار: مدير المكتبة، محرر، مراجع مصادر، مشرف قسم. المصادقة الحقيقية تحتاج خادمًا. |

## 2. حقول الفرصة (موحّدة)

```
id, kind (course|scholarship|fellowship|internship|competition|exchange|platform), section (A|B|C)
name{ar,en}, org_id, country_ids[], organizer_type, field_ids[], language_ids[]
summary{ar,en}, objectives{ar[]}, skills{ar[]}, audience{ar[]}
qualification, conditions{ar[]}, age, experience, duration, hours, mode
cost{type,amount,currency,note}                 # للدورات
certificate{available,cost,note}                # للدورات
funding{type,value,covers[],not_covers[]}       # للمنح والزمالات
stage_ids[], specialisations, nationalities, min_grade, language_conditions, return_condition
documents{ar[]}, steps{ar[]}, selection
dates{announced,opens,deadline,next_round,note}
status (open|upcoming|closed|expired|pending)
links{announcement,apply,organizer,university}
source_id, source_class, verified, evidence[{id,date,fact_ar,url}], caveats{ar[]}, tags[], featured
```

## 3. مقابل الحقول الـ29 لبطاقة الدورة

| # | الحقل المطلوب | في النموذج |
| --- | --- | --- |
| 1 | الاسم بالعربية | `name.ar` |
| 2 | الاسم الأصلي | `name.en` |
| 3 | المجال | `field_ids` |
| 4 | الجهة المنظمة | `org_id` → Organizations |
| 5 | الدولة | `country_ids` |
| 6 | نوع الجهة | `organizer_type` |
| 7 | اللغة | `language_ids` |
| 8 | الوصف | `summary` |
| 9 | الأهداف | `objectives` |
| 10 | المهارات المكتسبة | `skills` |
| 11 | الفئة المستهدفة | `audience` |
| 12 | المؤهل المطلوب | `qualification` |
| 13 | شروط الالتحاق | `conditions` |
| 14 | العمر | `age` |
| 15 | الخبرة | `experience` |
| 16 | المدة | `duration` |
| 17 | الساعات | `hours` |
| 18 | النمط (حضوري/عن بُعد) | `mode` |
| 19 | التكلفة الحقيقية | `cost.amount` + `cost.note` |
| 20 | شهادة (نعم/لا) | `certificate.available` |
| 21 | تكلفة الشهادة | `certificate.cost` |
| 22 | فتح التسجيل | `dates.opens` |
| 23 | آخر موعد | `dates.deadline` |
| 24 | حالة التسجيل | `status` |
| 25 | رابط الإعلان الرسمي | `links.announcement` |
| 26 | رابط التسجيل المباشر | `links.apply` |
| 27 | رابط الجهة | `links.organizer` |
| 28 | المستندات المطلوبة | `documents` |
| 29 | تاريخ آخر مراجعة | `verified` |

## 4. مقابل الحقول الـ29 لبطاقة المنحة

| # | الحقل | في النموذج |
| --- | --- | --- |
| 1 | الاسم | `name` |
| 2 | الدولة | `country_ids` |
| 3 | الجهة المانحة | `funder` |
| 4 | الجامعة المستضيفة | `host` |
| 5 | المرحلة | `stage_ids` |
| 6 | التخصصات المتاحة | `specialisations` |
| 7 | الجنسيات المؤهلة | `nationalities` |
| 8 | شروط العمر | `age` |
| 9 | المؤهل المطلوب | `qualification` |
| 10 | الحد الأدنى للتقدير | `min_grade` |
| 11 | شروط اللغة | `language_conditions` |
| 12 | شرط الخبرة | `experience` |
| 13 | شرط العودة للوطن | `return_condition` |
| 14 | المستندات | `documents` |
| 15 | قيمة التمويل | `funding.value` |
| 16 | ما يغطيه | `funding.covers` |
| 17 | ما لا يغطيه | `funding.not_covers` |
| 18 | المدة | `duration` |
| 19 | النمط | `mode` |
| 20 | لغة الدراسة | `study_language` |
| 21 | تاريخ الفتح | `dates.opens` |
| 22 | آخر موعد | `dates.deadline` |
| 23 | الحالة | `status` |
| 24 | رابط الإعلان | `links.announcement` |
| 25 | رابط التقديم | `links.apply` |
| 26 | رابط الجامعة | `links.university` |
| 27 | خطوات التقديم | `steps` |
| 28 | الاختيار والمقابلات | `selection` |
| 29 | آخر تحديث | `verified` |

## 5. إضافة مجال جديد أو جهة جديدة
أضف عنصرًا في `lookups.json` (`fields` أو `organizations`) بمعرّف لاتيني قصير، وسيظهر تلقائيًا في كل الفلاتر ولوحة الإدارة دون أي تعديل على الكود.
