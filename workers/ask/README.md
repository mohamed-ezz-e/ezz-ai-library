# workers/ask — نسخة الوركر في الريبو (غير منشورة)

**الحالة: غير مختبرة وغير منشورة.** الكود مكتوب هنا عشان كود البوت يبقى تحت إدارتنا بدل ما يعيش في حساب Cloudflare بس.

- `index.js` — Worker على Workers AI: برومبت عربي صارم + حارس لغة (`hasForeignScript`) + إعادة محاولة واحدة بحرارة أقل.
- `wrangler.toml` — اسم staging (`ezz-ask-staging`) وbinding الـ`AI`.

## قبل أي استخدام

1. صلاحية Workers على حساب Cloudflare (`69ae8586…`). التوكن الحالي خاص بـPages ويرجّع **403 No access to the specified resource** على Workers.
2. نشر على staging أولًا — **مش** على الاسم الشغال `ezz-islamic-ask`.
3. مقارنة ٢٠ سؤال على ٣ أقسام (قبل/بعد) قبل أي تبديل.

## ممنوع

- مايتوصلش بأي pipeline أو workflow أو `functions/api/ask.js` قبل المقارنة والموافقة.
