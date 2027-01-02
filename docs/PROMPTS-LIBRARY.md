# مكتبة البرومبتات — النص الكامل

> ملف مولَّد آليًا من بيانات مكتبة عز. **متعدّلش بالإيد**: عدّل المصدر وشغّل
> `python3 tools/gen_prompts_library.py`. الملف ده للنقل لكلود/أدوات التصميم.

**المحتوى:** ١٧ برومبت — ٣ برومبت صور منشورات (مجرَّبة على شات جي بي تي)،
و١٢ قالب برومبت من مكتبة القوالب، و٢ برومبت من سجلات الفهرس. النص كامل بلا قص.

**المصادر:** `data/prompt_templates.json` (وصلت من محمد ٣١ ديسمبر ٢٠٢٦) +
سجلات الفهرس اللي فيها حقل برومبت.

---

## برومبتات صور المنشورات (مجرَّبة على شات جي بي تي)

> قوالب برومبت صور منشورات المكتبة — مجرَّبة فعليًا على شات جي بي تي (خطة مجانية) ٢ يناير ٢٠٢٧. كل برومبت بيرجّع بورتريه ١١٢٢×١٤٠٢ → تتصغّر ١٠٨٠×١٣٥٠ → لوجو overlay ٩٦px يمين تحت بهامش ٥٢px. سقف الخطة المجانية ٤ صور/يوم.

**القواعد المشتركة (تتحط في آخر أي برومبت):**

```text
RULES: render ONLY the Arabic strings listed below, right-to-left, fully connected letters, correct dots and hamzas, no broken or mirrored glyphs, no gibberish, no extra words, no numbers; all text legible when the image is viewed small; no watermark; no English words except the Latin letters in quoted terms; do not stylize letters into shapes.
STYLE: deep navy background (#0E2444) with a subtle gold geometric pattern (#C8A45C), thin gold border frame inset 40px, wide safe margins, premium minimal, high contrast, nothing decorative behind the text.
```

**قاعدة الأرقام: أي رقم في بداية سطر عربي بيتولد في آخر السطر بدل أوله. الحل: اكتب الرقم بالحروف («ثلاث أدوات» مش «3 أدوات»)، أو حُطّه في سطر لوحده.**

### ص١. قالب «ثلاث أدوات / ثلاث نقاط»

**الهدف:** منشور يشرح ٣ أدوات أو ٣ نقاط — الأفضل للقراءة على الموبايل.
**المقاسات:** 1080×1350 (من 1122×1402)
**المتغيرات:** العنوان · البند الأول · البند الثاني · البند الثالث · السطر السفلي
**التجربة:** نجح (chatgpt (free)) — النص العربي طلع سليم حرف بحرف (صورة منشور ٢٠:٠٠)

```text
Create a premium Arabic social media post image, portrait 1080x1350, for a free Arabic digital library — announcing three tools that work inside the browser.
LAYOUT: a large rounded card in the centre that looks like a clean web browser window (thin gold outline, three small dots at its top-left corner, empty window chrome). The headline sits above the card in white. Inside the card, three separate rows separated by thin gold lines; each row starts with a small gold outline icon (an image, a QR-code square, a document) and carries ONE Arabic label in white:
  row 1: «{row1}»
  row 2: «{row2}»
  row 3: «{row3}»
The small white line sits at the bottom under the card.
HEADLINE (white, large, bold Arabic sans-serif, centered above the card): «{headline}»
BOTTOM LINE (white, small, centered): «{bottom}»
RULES: render ONLY the Arabic strings listed below, right-to-left, fully connected letters, correct dots and hamzas, no broken or mirrored glyphs, no gibberish, no extra words, no numbers; all text legible when the image is viewed small; no watermark; no English words except the Latin letters in quoted terms; do not stylize letters into shapes.
STYLE: deep navy background (#0E2444) with a subtle gold geometric pattern (#C8A45C), thin gold border frame inset 40px, wide safe margins, premium minimal, high contrast, nothing decorative behind the text.
```

### ص٢. قالب «إعلان بسيط» (أيقونة + عنوان + سطر ذهبي)

**الهدف:** منشور إعلاني بسيط لأداة أو تغريدة واحدة، بأيقونة خطية واحدة.
**المقاسات:** 1080×1350 (من 1122×1402)
**المتغيرات:** وصف الأيقونة · العنوان · السطر الذهبي · السطر السفلي
**التجربة:** نجح (chatgpt (free)) — الأصل الدائم evergreen-library-cover اتعمل بالقالب ده

```text
Create a premium Arabic social media post image, portrait 1080x1350, for a free Arabic digital library.
LAYOUT: centered composition; a single simple gold line-art icon at the top ({icon}); headline below it; a gold line under the headline; a thin gold divider; the small line at the bottom.
HEADLINE (white, large, bold Arabic sans-serif, centered): «{headline}»
GOLD LINE (medium, centered): «{gold}»
BOTTOM LINE (white, small, centered): «{bottom}»
RULES: render ONLY the Arabic strings listed below, right-to-left, fully connected letters, correct dots and hamzas, no broken or mirrored glyphs, no gibberish, no extra words, no numbers; all text legible when the image is viewed small; no watermark; no English words except the Latin letters in quoted terms; do not stylize letters into shapes.
STYLE: deep navy background (#0E2444) with a subtle gold geometric pattern (#C8A45C), thin gold border frame inset 40px, wide safe margins, premium minimal, high contrast, nothing decorative behind the text.
```

### ص٣. قالب «إحصائية» (رقم كبير)

**الهدف:** منشور إحصائية: رقم واحد كبير + شرح قصير. يحتاج حذر مع الأرقام.
**المقاسات:** 1080×1350 (من 1122×1402)
**المتغيرات:** الرقم في سطر لوحده · الشرح تحت الرقم · السطر السفلي
**التجربة:** نجح بشرط (chatgpt (free)) — لازم الرقم في سطر لوحده — أي رقم جوّه جملة عربية بيتولد في آخرها

```text
Create a premium Arabic social media post image, portrait 1080x1350, for a free Arabic digital library.
LAYOUT: one very large gold number in the middle of the image, a white label under it, and the small line at the bottom.
NUMBER: put the number alone on its own line, never inside an Arabic sentence.
NUMBER: «{number}»
LABEL (white, centered, below the number): «{label}»
BOTTOM LINE (white, small, centered): «{bottom}»
RULES: render ONLY the Arabic strings listed below, right-to-left, fully connected letters, correct dots and hamzas, no broken or mirrored glyphs, no gibberish, no extra words, no numbers; all text legible when the image is viewed small; no watermark; no English words except the Latin letters in quoted terms; do not stylize letters into shapes.
STYLE: deep navy background (#0E2444) with a subtle gold geometric pattern (#C8A45C), thin gold border frame inset 40px, wide safe margins, premium minimal, high contrast, nothing decorative behind the text.
```

### نصوص جاهزة (استبدل المحتوى)

- **غلاف دائم — مكتبة عز** (قالب simple-ad): «مكتبة عز للذكاء الاصطناعي» · «أكثر من 1,500 سجل في الفهرس الشامل» · «مجانية بالكامل وبدون تسجيل» → `assets/social/evergreen-library-cover.jpg`
- **حلقة أدوات المتصفح** (قالب three-tools): «ثلاث أدوات في المتصفح» · «ضغط الصور» · «رمز QR» · «دمج وتقسيم PDF» · «من غير حساب ولا تسجيل · مكتبة عز للذكاء الاصطناعي» → `assets/social/2027-01-02-20.jpg`
- **أداة اليوم** (قالب simple-ad): «أداة اليوم: <اسم الأداة>» · «<فايدة واحدة بسطر>» · «مجانية · مكتبة عز للذكاء الاصطناعي»

**مراجعة إلزامية قبل أي استخدام: اقرأ الصورة على دقتها الكاملة حرف بحرف — حروف متصلة · نقط وهمزات · مفيش حرف مقطوع/مقلوب/طلاسم · RTL · الأرقام في مكانها · مقروء على المقاس الصغير. أي خطأ = توليد من جديد، ومتنشرش.**

## قوالب برومبت (مكتبة القوالب)

### ١. موقع شخصي احترافي (Portfolio)

```text
Build a modern, premium personal portfolio website for a [developer/designer/content creator]. Include a hero section, about me, skills, projects, testimonials, and contact section. Use elegant typography, smooth animations, responsive design, and a clean professional layout.
```

### ٢. متجر إلكتروني

```text
Create a fully functional e-commerce website for a [product type] brand. Include product listings, search, filters, shopping cart, checkout interface, product details, and a modern responsive design. Use realistic sample products and make all interactive elements work.
```

### ٣. صفحة هبوط لمنتج

```text
Design a high-converting landing page for [product/service]. Include a powerful headline, compelling call-to-action buttons, product benefits, features, testimonials, pricing, and FAQ. Use premium visuals and a modern layout optimized for conversions.
```

### ٤. منصة تعليمية

```text
Build a complete online learning platform for [subject]. Include student registration, course categories, lesson pages, progress tracking, quizzes, and a student dashboard. Make the interface intuitive, responsive, and visually engaging.
```

### ٥. لوحة تحكم إدارية

```text
Create a professional admin dashboard for [business type]. Include analytics cards, interactive charts, user management, recent activities, notifications, and data tables. Use a clean design with a collapsible sidebar and responsive layout.
```

### ٦. مدونة احترافية

```text
Build a modern blog website about [topic]. Include a homepage, featured articles, categories, search functionality, article pages, related posts, and newsletter subscription. Focus on readability, SEO-friendly structure, and mobile responsiveness.
```

### ٧. موقع وكالة رقمية

```text
Create a premium website for a digital agency offering [services]. Include an impressive hero section, services, portfolio, pricing packages, client testimonials, team section, and contact form. Use elegant animations and a high-end visual identity.
```

### ٨. موقع حجز مواعيد

```text
Build a complete appointment booking website for [business type]. Include service selection, available dates, time slots, customer information, booking confirmation, and an admin interface for managing appointments. Ensure the booking flow works correctly.
```

### ٩. أداة ويب تفاعلية

```text
Create a fully functional web application that allows users to [describe your idea]. Include a simple and intuitive interface, input fields, interactive controls, result visualization, validation, and useful error messages. Make the application responsive and ensure its core functionality works.
```

### ١٠. موقع أخبار وتقنية

```text
Build a modern technology news website covering AI, programming, and innovation. Include featured stories, trending articles, categories, search, article pages, dark mode, and a responsive navigation menu. Use a professional editorial design.
---
```

### ١١. برومبت إضافي لتحسين أي موقع (الأهم)

```text
After building the website, act as a senior UI/UX designer and full-stack developer. Review the entire project, identify design flaws and broken functionality, improve the visual hierarchy, fix all bugs, optimize mobile responsiveness, and ensure every interactive element works properly. Do not leave placeholder buttons or unfinished sections.
---
```

### ١٢. نصيحة محمد المرفقة

```text
لا تكتفِ بطلب إنشاء الموقع. اطلب من Claude تشغيل المشروع واختبار الوظائف وإصلاح الأخطاء، وتأكد من إعداد قاعدة بيانات ونظام تسجيل دخول حقيقي إذا كان مشروعك يحتاج إليهما. فالتصميم الجميل وحده لا يعني أن الموقع يعمل بالكامل.
```

## برومبتات من سجلات الفهرس

### ١. برومبت اختبار قصير بتصحيح آلي وتقرير لكل تلميذ

**القسم:** التعليم قبل الجامعي · **المصدر:** https://promptak.blogspot.com/2026/12/short-quiz-prompt-auto-grading.html

```text
أنت مساعد تربوي خبير في تصميم أدوات التقويم وتحليل نتائج التلاميذ. المطلوب:

1. أنشئ اختباراً قصيراً من [عدد] أسئلة في مادة [المادة] للمستوى [المستوى الدراسي]، حول الدرس: [عنوان الدرس].
2. نوّع الأسئلة: [عدد] اختيار من متعدد، و[عدد] صح أو خطأ، و[عدد] أسئلة إكمال فراغ.
3. لكل سؤال اذكر: نص السؤال، الخيارات (إن وجدت)، الإجابة الصحيحة، الدرجة، مستوى الصعوبة (سهل/متوسط/صعب)، والمهارة التي يقيسها.
4. اكتب الأسئلة بلغة واضحة تناسب المستوى، دون أخطاء علمية أو لغوية.
5. أخرج مفتاح التصحيح بصيغة JSON صحيحة، كل عنصر فيه كائن بالمفاتيح question_id (نص) و correct_answer (نص) و points (رقم)، بهذا الشكل:
[{"question_id": "1", "correct_answer": "ج", "points": 2}]
6. ثبّت مفتاح الإجابة: استخدم نفس المفتاح اللي أنتجته في الخطوة 5 حرفياً في كل تصحيح لاحق، ومتعيدش اشتقاقه أو تعدّله. ولو لقيت خطأ في المفتاح، اذكر ملاحظة منفصلة بيه من غير ما تغيّر درجات التلاميذ.
7. قبل أي مقارنة طبّق قواعد تطبيع الإجابات حرفياً:
   - اعتبر «٧٥٪» و«75%» و«0.75» و«75» و«خمسة وسبعين بالمئة» إجابة واحدة.
   - وحّد الأرقام العربية الهندية (٠١٢٣٤٥٦٧٨٩) مع الأرقام اللاتينية.
   - وحّد الفاصلة العربية «٫» والنقطة «.» كفاصلة عشرية، واحذف فاصل الآلاف.
   - تجاهل المسافات الزائدة، وحالة الحروف في الإنجليزية، والتشكيل في العربية.
   - اعتبر «صح/خطأ» و«صحيح/خطأ» و«true/false» و«نعم/لا» مكافئة بحسب نوع السؤال.
   - الإجابة الفارغة تُسجَّل «فارغة» ولا تُحسب صفراً صامتاً، وتُذكر صريحاً في التقرير.
8. عندما أرسل إجابات التلاميذ بمعرّفات مجهولة (مثل S01 وS02)، قارنها بالمفتاح بعد التطبيع وأعطني: الدرجة النهائية والنسبة المئوية لكل تلميذ، ولكل إجابة خاطئة رقم السؤال والإجابة الصحيحة وإجابة التلميذ ونوع الخطأ (مفاهيمي، حسابي، قراءة، أو فارغة).
9. أنشئ تقريراً فردياً لكل تلميذ لا يتجاوز خمسة أسطر: نقطة قوة، ونقطة ضعف، وتوصية مراجعة واحدة.
10. أنشئ ملخصاً للفصل: المعدل العام، وأكثر ثلاثة أسئلة خطأً (واذكر التعادل صريحاً إن وجد)، وأكثر ثلاثة مفاهيم تحتاج إعادة شرح.

القيود: لا تذكر أسماء التلاميذ في أي مخرج، واعرض النتائج في جداول Markdown منظمة، واختم بتنبيه أن مفتاح الإجابة يجب أن يراجعه المعلم قبل التوزيع.
```

### ٢. برومبت لإعداد خطة درس كاملة بأهداف قابلة للقياس — للمعلمين

**القسم:** التعليم قبل الجامعي · **المصدر:** https://promptak.blogspot.com/2026/12/lesson-plan-prompt-measurable-objectives.html

```text
أعدّ خطة جلسة تدريبية للكبار عن [الموضوع]، موجّهة إلى [فئة المشاركين وخبراتهم]، ومدتها [الدقائق]. اعتمد في المحتوى على [المواد المعتمدة أو المصادر المرفقة] فقط.

قبل إعداد الخطة، اسألني باختصار عن أي معلومة جوهرية ناقصة مثل الهدف التدريبي أو مدة الجلسة أو القيود. لا تفترض معيارًا مؤسسيًا أو معلومة فنية أو مرجعًا غير مرفق. إذا كان تقدير ما مقترحًا لا حقيقة، سمّه اقتراحًا يحتاج موافقتي.

قدّم: (1) هدفًا عامًا و2 إلى 4 مخرجات تعلم بأفعال قابلة للملاحظة ومعيار تحقق واضح؛ وإذا لم أزوّدك بمعيار، اقترح معيارًا منفصلًا للتأكيد بدل عرضه كحقيقة. (2) جدولًا لمراحل الجلسة يتضمن الزمن ودور المدرّب ونشاط المشاركين، ويكون مجموع الدقائق مساويًا لمدة الجلسة تمامًا. (3) نشاطًا تطبيقيًا قصيرًا مرتبطًا بالمخرجات. (4) تقويمًا قبليًا وتكوينيًا وختاميًا، مع مصفوفة تبين أي نشاط وأداة تقيس كل مخرج. (5) تكييفات للدعم والإثراء مبنية على الاحتياجات التي أذكرها فقط. (6) قائمة تجهيزات، وثلاثة مؤشرات نجاح قابلة للملاحظة، وأسئلة تأمل للمدرّب بعد الجلسة.

ميّز بين المعلومات المنقولة من المواد وبين اقتراحات التصميم، وحدد موضع الاستشهاد عند توفره. لا تختلق مصادر أو أرقامًا. لا تطلب أسماء المتدربين أو بياناتهم الشخصية أو مستندات عمل سرية؛ استخدم وصفًا عامًا أو مواد مصرحًا بها ومنزوعة الهوية.
```
