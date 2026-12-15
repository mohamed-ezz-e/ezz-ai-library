# دليل التشغيل والنشر — مكتبة عز للذكاء الاصطناعي

## أ) تشغيل الموقع عندك على الكمبيوتر (٥ دقايق)
1. نزّل مجلد `site` كامل.
2. افتح Terminal (أو CMD) جوه المجلد.
3. اكتب: `python3 -m http.server 8080` (لو ويندوز: `python -m http.server 8080`).
4. افتح المتصفح على: `http://localhost:8080`
   - مهم: متفتحش `index.html` بالدبل كليك، لأن البحث والمفضلة بيحتاجوا سيرفر.

## ب) النشر مجانًا على GitHub Pages (خطوة بخطوة)
1. سجّل دخول على github.com.
2. **New repository** → الاسم: `ezz-ai-library` → Public → Create.
3. جوه المستودع: **Add file → Upload files** → اسحب كل ملفات مجلد `site` (مع مجلدات `assets` و`data`) → **Commit changes**.
4. **Settings → Pages** → تحت Source اختار **Deploy from a branch** → Branch: **main** → Folder: **/ (root)** → **Save**.
5. استنى دقيقة، وافتح: `https://<اسم-حسابك>.github.io/ezz-ai-library/`
6. أي تحديث بعد كده: عدّل `resources.json` (من لوحة التحكم أو من GitHub) والموقع يتحدث لوحده.

## ج) التحديث من لوحة التحكم
1. افتح `admin.html` من الموقع نفسه.
2. أول مرة: اكتب كلمة مرور (٦ أحرف على الأقل) — هتتحفظ في المتصفح.
3. ضيف/عدّل/احذف الموردين، وبعدين:
   - «تصدير JSON» لو عايز تحفظ نسخة عندك، أو
   - «نشر التعديلات» بعد ما تحط رمز GitHub (Fine-grained token بصلاحية Contents: Read and write على المستودع فقط).

## د) إضافة قسم جديد أو مورد جديد يدويًا
- مورد جديد: ضيف عنصر في `resources.json` بنفس الحقول (id, n, e, s, c, d, u, t, l, f, r, v, st).
- قسم جديد: ضيفه في `sections` بنفس الشكل، واعمل صفحة HTML على نمط أي قسم موجود (انسخ `ai.html` وغيّر `data-section`).
- بعد أي تعديل يدوي: ارفع الملفات تاني (Upload files → Commit).

## هـ) ملاحظات
- الموقع ثابت بالكامل: مفيش خادم ولا قاعدة بيانات مدفوعة، ومفيش أي بيانات شخصية.
- المفضلة بتتحفظ في متصفح الزائر فقط.
- الروابط بتراجع دوريًا، ولو رابط اتوقف بيتشال أو بيتحدث.

## و) تشغيل مزامنة المفضلة (اختياري)
1. اعمل مشروع Firebase مجاني (بدون بطاقة).
2. فعّل Google في Authentication، وضيف الدومينين في Authorized domains: `mohamed-ezz-e.github.io` و `ezz-ai-library.surge.sh`.
3. اعمل Firestore database، والصق القواعد اللي في README.
4. انسخ firebaseConfig في ملف `firebase-config.js`.
5. ارفع الملفات تاني (أو اعمل push) — الزر هيظهر لوحده، ولو الملف فاضي مفيش أي حاجة بتتغير.
