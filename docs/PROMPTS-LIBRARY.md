# مكتبة البرومبتات — النص الكامل

> ملف مولَّد آليًا من بيانات مكتبة عز. **متعدّلش بالإيد**: عدّل المصدر وشغّل
> `python3 tools/gen_prompts_library.py`. الملف ده للنقل لكلود/أدوات التصميم.

**المحتوى:** ١٤ برومبت — ١٢ قالب برومبت من مكتبة القوالب، و٢ برومبت من
سجلات الفهرس. النص كامل بلا قص.

**المصادر:** `data/prompt_templates.json` (وصلت من محمد ٣١ ديسمبر ٢٠٢٦) +
سجلات الفهرس اللي فيها حقل برومبت.

---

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
