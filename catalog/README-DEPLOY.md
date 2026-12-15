# الفهرس الشامل — الدفعة الأولى (catalog/)

## ما داخل الزيب
```
catalog/
  index.html            خريطة الأقسام الـ٢٤ + الإحصاءات
  search.html           البحث الموحد بفلاتر القسم والدولة واللغة والتكلفة
  about.html            المنهجية: الحقول، تصنيف التكلفة، دورية التحديث، قواعد النشر، حالة الأقسام
  s/<slug>.html         ٢٤ صفحة قسم (ai, dev, security, edu, university, grad, courses,
                        scholarships, jobs, sme, law, gov, management, finance, marketing,
                        languages, books, health, media, productivity, statistics,
                        environment, travel, culture)
  assets/catalog.css    تنسيق مستقل بنفس هوية المكتبة (كحلي/ذهبي)
  assets/catalog.js     قراءة البيانات من data/catalog.json وعرض البطاقات والفلاتر
  data/catalog.json     قاعدة البيانات الموحدة (729 بطاقة)
```

## ما لا يتغيّر
لا يوجد أي تعديل على ملف قائم. `/edu/` و`/opps/` وبقية صفحات المكتبة تبقى كما هي بالحرف.
الصفحات الجديدة تقرأ `../fonts.css` و`../logo.svg` من جذر الموقع فقط.

## خطوات النشر
1. فك الزيب فوق جذر المستودع (`catalog/` تصبح مجلدًا جديدًا في الجذر).
2. `git add catalog && git commit`، ثم دفع، ثم نشر Surge، ثم انتظار بناء Pages.
3. صفحات للتحقق (لازم ترجع 200 بعناوين صحيحة على المستضيفين):
   - `/catalog/` — الفهرس الشامل
   - `/catalog/search.html` — البحث الموحد
   - `/catalog/about.html` — المنهجية وقواعد النشر
   - `/catalog/s/edu.html` — التعليم قبل الجامعي (١٢٩ بطاقة)
   - `/catalog/s/law.html` — القانون والتشريعات (٤٤ بطاقة)
   - `/catalog/s/environment.html` — قسم قيد التعبئة (لازم يظهر تنبيه واضح)
   - `/catalog/data/catalog.json` — ملف البيانات (JSON)
4. تأكد أن `/edu/` و`/opps/` لم تتغير بصمتهما.

## إضافة اختيارية (تعدّل ملفات قائمة، فتُترك لقرار محمد)
لإظهار الفهرس في تنقل الصفحات الرئيسية، أضف بعد رابط بوابة الفرص:
```html
<a href="catalog/index.html" data-i18n="navCatalog">الفهرس الشامل</a>
```

## ملاحظات
- `data/catalog.json` حجمه حوالي ٤٦٠ ك.ب ويُقرأ مرة واحدة لكل صفحة (المتصفح يخزنه).
- كل بطاقة تحمل `checked` (تاريخ التحقق) و`link` (حالة الرابط: ok / cert / carried / library / blocked / error).
- الصفحات لا تعمل من `file://` لأنها تقرأ JSON بـ fetch؛ تحتاج مستضيفًا (Surge أو Pages).
