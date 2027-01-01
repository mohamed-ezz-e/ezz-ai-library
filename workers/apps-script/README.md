# نشر مساعد المكتبة على Apps Script

الخطوات بالحرف، من متصفح على حساب **ezz.ailibrary@gmail.com**:

1. افتح <https://script.google.com> ← **New project**، وسمّيه `ezz-ask`.
2. الصق محتوى `Code.gs` مكان المحتوى الافتراضي.
3. **Project Settings** ← **Script Properties** ← أضف:
   - `GEMINI_API_KEY` — من <https://aistudio.google.com/apikey> (مجاني، بلا كارت)
   - `GROQ_API_KEY` — اختياري، من <https://console.groq.com/keys>
   - `PROVIDER` — `GEMINI` أو `GROQ`
4. **Deploy** ← **New deployment** ← نوع **Web app**:
   - Execute as: **Me**
   - Who has access: **Anyone**
5. انسخ رابط `/exec` (شكله `https://script.google.com/macros/s/AKfy…/exec`).
6. اختبره في المتصفح: لازم يرد `{"ok":true,"provider":"GEMINI","gemini_key":true}`.
7. ابعت الرابط، وهو بيتحط في `ENDPOINT` في صفحات المساعدين بدل `/api/ask`.

**المفتاح مابيتكتبش في الريبو ولا في أي صفحة.** لو المفتاح اتسرّب يومًا:
امسحه من Script Properties وأنشئ واحد جديد — مفيش حاجة في الكود محتاجة تتغير.

**لحد ما ده يتنشر:** الصفحات بتعرض بحث المكتبة المحلي، فمفيش زائر بياخد ٤٠٤.
