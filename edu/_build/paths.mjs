import { esc, shell } from './html.mjs';

// مسار «مهندس الذكاء الاصطناعي» — ملخص خارطة طريق متداولة، المصدر الأصلي غير معروف.
// كل رابط هنا فُتح وتحقّق منه في 2026-12-23. لا يُنشر رابط لم يُفتح.
const VERIFIED = '2026-12-23';

const STAGES = [
  {
    n: '١', ar: 'أساسيات البرمجة', en: 'Programming basics',
    what: ['Python من الصفر: المتغيرات، الشروط، الحلقات، الدوال', 'البرمجة الكائنية (OOP): الصنف والكائن والوراثة', 'Git وGitHub: الحفظ، الفروع، طلب الدمج', 'SQL: الاستعلام والربط والتجميع'],
    ar_note: 'مسار «سطر» بالعربي يغطي البدايات، وبعده الانتقال لمصدر إنجليزي ضروري لأن بقية المسار إنجليزي في أغلبه.',
    src: [
      ['Python for Everybody', 'https://www.py4e.com/', 'en', 'free', 'محتوى مجاني كامل؛ الشهادة اختيارية بمقابل.'],
      ['Automate the Boring Stuff', 'https://automatetheboringstuff.com/', 'en', 'free', 'الكتاب كاملًا مجاني على الإنترنت.'],
      ['Pro Git', 'https://git-scm.com/book/en/v2', 'en', 'free', 'كتاب Git الرسمي مجانًا. النسخة العربية غير متاحة على الموقع (جرّبت مسارها فلم يوجد).'],
      ['SQLBolt', 'https://sqlbolt.com/', 'en', 'free', 'تمارين SQL تفاعلية في المتصفح بلا تسجيل.'],
      ['freeCodeCamp', 'https://www.freecodecamp.org/learn', 'en', 'free', 'شهادات مجانية فعلًا، بلا مقابل.'],
      ['منصة سطر', 'https://satr.codes/', 'ar', 'free', 'منصة عربية مجانية لتعلم البرمجة.'],
      ['CS50x', 'https://cs50.harvard.edu/x/', 'en', 'free', 'كورس هارفارد مجاني، وشهادته مجانية من موقع الكورس.'],
    ],
  },
  {
    n: '٢', ar: 'الرياضيات للذكاء الاصطناعي', en: 'Math for AI',
    what: ['الجبر الخطي: المتجهات والمصفوفات والتحويلات', 'التفاضل: المشتقة والقاعدة المتسلسلة', 'الاحتمالات والإحصاء الأساسي'],
    ar_note: 'أكاديمية خان بالعربي تغطي الجبر الخطي بالعربية، وهذا أفضل ما توجد عليه نسخة عربية.',
    src: [
      ['أكاديمية خان — الجبر الخطي', 'https://ar.khanacademy.org/math/linear-algebra', 'ar', 'free', 'بالعربية، مجاني بلا تسجيل إلزامي.'],
      ['3Blue1Brown — Linear Algebra', 'https://www.3blue1brown.com/topics/linear-algebra', 'en', 'free', 'شرح بصري للجبر الخطي.'],
      ['MIT OCW 18.06', 'https://ocw.mit.edu/courses/18-06-linear-algebra-spring-2010/', 'en', 'free', 'محاضرات جامعية كاملة مجانًا.'],
    ],
  },
  {
    n: '٣', ar: 'تحليل البيانات', en: 'Data analysis',
    what: ['NumPy وpandas: التنظيف والتحويل', 'الرسوم والاستكشاف', 'قراءة البيانات الحقيقية لا المنظّفة فقط'],
    ar_note: 'لا يوجد مصدر عربي مجاني متحقق منه لهذه المرحلة.',
    src: [
      ['Kaggle Learn', 'https://www.kaggle.com/learn', 'en', 'free', 'دروس قصيرة مجانية، وشهادات Kaggle مجانية.'],
      ['pandas — 10 minutes', 'https://pandas.pydata.org/docs/user_guide/10min.html', 'en', 'free', 'الوثائق الرسمية، مجانية.'],
    ],
  },
  {
    n: '٤', ar: 'تعلم الآلة', en: 'Machine learning',
    what: ['الانحدار والتصنيف والتجميع', 'التقييم والتضخيم والتحقق المتقاطع', 'أخطاء المبتدئين: تسريب البيانات والاعتماد على مقياس واحد'],
    ar_note: 'قناة هشام عاصم تشرح تعلم الآلة بالعربية مجانًا، وهي الأقرب لمصدر عربي منظم.',
    src: [
      ['Google — Machine Learning Crash Course', 'https://developers.google.com/machine-learning/crash-course', 'en', 'free', 'مجاني من جوجل بلا تسجيل.'],
      ['Machine Learning Specialization (Coursera)', 'https://www.coursera.org/specializations/machine-learning-introduction', 'en', 'limited', 'المشاهدة مجانية بحساب Coursera (Audit)؛ الشهادة بمقابل. لا نسميه مجانيًا كاملًا.'],
      ['هشام عاصم — بالعربي', 'https://www.youtube.com/@heshamasem', 'ar', 'free', 'شرح عربي لتعلم الآلة والتعلم العميق على يوتيوب.'],
    ],
  },
  {
    n: '٥', ar: 'التعلم العميق', en: 'Deep learning',
    what: ['الشبكات العصبية من الصفر', 'التدريب والتحسين والتنظيم', 'PyTorch عمليًا'],
    ar_note: 'لا يوجد مصدر عربي مجاني متحقق منه لهذه المرحلة.',
    src: [
      ['fast.ai — Practical Deep Learning', 'https://course.fast.ai/', 'en', 'free', 'الكورس كاملًا مجانًا.'],
      ['Karpathy — Zero to Hero', 'https://karpathy.ai/zero-to-hero.html', 'en', 'free', 'بناء الشبكات خطوة بخطوة بالفيديو.'],
      ['PyTorch Tutorials', 'https://pytorch.org/tutorials/', 'en', 'free', 'الوثائق الرسمية.'],
    ],
  },
  {
    n: '٦', ar: 'الذكاء التوليدي والنماذج اللغوية', en: 'Generative AI & LLMs',
    what: ['كيف يعمل النموذج اللغوي: الترميز والانتباه', 'الضبط الدقيق والمطالبة الفعّالة', 'التكلفة والحدود والأخطاء الواثقة'],
    ar_note: 'الجزء العملي المناسب لمحمد يبدأ من هنا: أوامر، ثم RAG، ثم وكلاء.',
    src: [
      ['Hugging Face — LLM Course', 'https://huggingface.co/learn/llm-course', 'en', 'free', 'مجاني بالكامل وشهادته مجانية.'],
      ['DeepLearning.AI — Short Courses', 'https://www.deeplearning.ai/short-courses/', 'en', 'free', 'كورسات قصيرة مجانية بلا شهادة.'],
      ['OpenAI Cookbook', 'https://github.com/openai/openai-cookbook', 'en', 'free', 'أمثلة كود مفتوحة على GitHub.'],
    ],
  },
  {
    n: '٧', ar: 'RAG وقواعد البيانات المتجهة', en: 'RAG & vector databases',
    what: ['التقطيع (chunking) والاسترجاع', 'قواعد البيانات المتجهة والفهرسة', 'تحسين دقة الإجابة وتقليل الهلوسة'],
    ar_note: 'هذه أهم مرحلة عملية لمن عنده مستندات حقيقية (PDF، سير ذاتية، تقارير).',
    src: [
      ['LangChain — RAG Tutorial', 'https://python.langchain.com/docs/tutorials/rag/', 'en', 'free', 'دليل رسمي مجاني.'],
      ['LlamaIndex Docs', 'https://docs.llamaindex.ai/', 'en', 'free', 'وثائق مجانية.'],
      ['Pinecone Learn', 'https://www.pinecone.io/learn/', 'en', 'free', 'شرح مجاني لقواعد البيانات المتجهة.'],
    ],
  },
  {
    n: '٨', ar: 'الوكلاء والأتمتة', en: 'Agents & automation',
    what: ['الوكيل مقابل الشات بوت', 'الأدوات والاستدعاء والذاكرة', 'التنسيق بين عدة وكلاء وMCP'],
    ar_note: 'هذه المرحلة هي الأقرب لشغل محمد: أتمتة مهام متكررة على ملفاته وحساباته.',
    src: [
      ['LangGraph Docs', 'https://docs.langchain.com/oss/python/langgraph/overview', 'en', 'free', 'وثائق رسمية مجانية.'],
      ['Model Context Protocol', 'https://modelcontextprotocol.io/', 'en', 'free', 'المواصفة الرسمية لربط الأدوات بالنماذج.'],
      ['CrewAI Docs', 'https://docs.crewai.com/', 'en', 'free', 'إطار مفتوح لتنسيق وكلاء متعددين.'],
    ],
  },
  {
    n: '٩', ar: 'الخادم والنشر', en: 'Backend & deployment',
    what: ['FastAPI: واجهة برمجية لنموذجك', 'Docker: تشغيل متكرر على أي جهاز', 'CI/CD: اختبار ونشر تلقائي'],
    ar_note: 'بلا هذه المرحلة يبقى المشروع على جهازك فقط.',
    src: [
      ['FastAPI Tutorial', 'https://fastapi.tiangolo.com/tutorial/', 'en', 'free', 'وثائق رسمية مجانية.'],
      ['Docker — Get Started', 'https://docs.docker.com/get-started/', 'en', 'free', 'وثائق رسمية مجانية.'],
      ['GitHub Actions Docs', 'https://docs.github.com/en/actions', 'en', 'free', 'مجاني للمستودعات العامة.'],
    ],
  },
  {
    n: '١٠', ar: 'المشاريع الأربعة', en: 'The four projects',
    what: ['شات بوت بسيط', 'RAG على ملف PDF', 'محلل سير ذاتية', 'وكيل متكامل ينفّذ مهمة كاملة'],
    ar_note: 'المشروع هو الفرق بين من شاهد ومن يعرف. كل مشروع ينشر برابط قبل الانتقال.',
    src: [
      ['Hugging Face Spaces', 'https://huggingface.co/spaces', 'en', 'free', 'استضافة مجانية للتطبيقات الصغيرة.'],
      ['Kaggle Datasets', 'https://www.kaggle.com/datasets', 'en', 'free', 'بيانات حقيقية للتدريب والمشاريع.'],
    ],
  },
  {
    n: '١١', ar: 'الاستمرار والتحديث', en: 'Keep going',
    what: ['متابعة تغيّر النماذج والأدوات', 'قياس جودة الإجابات لا الانطباع', 'توثيق ما بنيته ليعيد غيرك تشغيله'],
    ar_note: 'هذه ليست مرحلة تُنهى مرة واحدة؛ الأدوات تتغير كل أشهر.',
    src: [
      ['GitHub Docs', 'https://docs.github.com/en', 'en', 'free', 'إدارة المستودعات والإصدارات مجانًا.'],
    ],
  },
];

const FREE = {
  free: ['مجاني', 'ok'],
  limited: ['مجاني محدود', 'warn'],
};

function srcRow(s) {
  const [title, url, lang, free, note] = s;
  const [label, cls] = FREE[free] || FREE.free;
  return `<li class="src">
    <a href="${esc(url)}" target="_blank" rel="noopener noreferrer">${esc(title)}</a>
    <span class="badge ${cls}">${label}</span>
    <span class="badge ghost">${lang === 'ar' ? 'عربي' : 'إنجليزي'}</span>
    <span class="tiny">آخر تحقق: <span dir="ltr">${VERIFIED}</span></span>
    ${note ? `<p class="rcard-note">${esc(note)}</p>` : ''}
  </li>`;
}

function stageCard(st) {
  return `<article class="unit" id="s${st.n}">
    <h3>المرحلة ${st.n} — ${esc(st.ar)}</h3>
    <ul class="prose-list">${st.what.map((w) => `<li>${esc(w)}</li>`).join('')}</ul>
    <p class="rcard-note">${esc(st.ar_note)}</p>
    <ul class="srcs">${st.src.map(srcRow).join('')}</ul>
  </article>`;
}

export function aiPathPage() {
  const body = `
<section class="page-head"><div class="wrap">
  <h1>مسار مهندس الذكاء الاصطناعي</h1>
  <p>ملخص خارطة طريق متداولة، مقسّمة إلى ١١ مرحلة، ومع كل مرحلة مصادر مجانية فُتحت وتحقّق منها في <span dir="ltr">${VERIFIED}</span>. المصدر الأصلي للخريطة غير معروف، ولذلك لا ننسبها لجهة.</p>
</div></section>

<section class="block"><div class="wrap">
  <div class="sec-head"><div><h2>قبل ما تبدأ</h2></div></div>
  <ul class="prose-list">
    <li><strong>المسار كامل طويل.</strong> أحد عشر مرحلة بمشاريعها تحتاج شهورًا من العمل المنتظم، وليست مناسبة لمن يذاكر ساعتين في اليوم إن كان الهدف إتقان كل مرحلة.</li>
    <li><strong>الجزء العملي المناسب لمحمد هو المراحل ٦ و٧ و٨</strong>: أوامر النماذج، ثم RAG على ملفاته، ثم الوكلاء والأتمتة. هذه الثلاث تعطي نتيجة عملية سريعة قبل إكمال الأساسيات.</li>
    <li>معظم المصادر إنجليزية. العربية متاحة في البداية (سطر، أكاديمية خان، هشام عاصم) ثم تقل جدًا بعد المرحلة الرابعة.</li>
    <li>الشهادة ليست الهدف. المشروع المنشور برابط هو الدليل الوحيد على أنك تعرف.</li>
    <li>كل رابط هنا مجاني اليوم. أي مصدر شهادته بمقابل مكتوب عليه «مجاني محدود» صراحةً، ولا نسميه مجانيًا.</li>
  </ul>
</div></section>

<section class="block"><div class="wrap">
  <div class="sec-head"><div><h2>أدوات المسار</h2><p>٢٥ أداة بتصنيف المجانية والمرحلة ومستوى الصعوبة.</p></div>
  <a class="more" href="tools.html">كل الأدوات</a></div>
</div></section>

<section class="block alt"><div class="wrap">
  <div class="sec-head"><div><h2>المراحل والمصادر</h2><p>${STAGES.length} مرحلة · ${STAGES.reduce((a, s) => a + s.src.length, 0)} مصدرًا متحققًا</p></div></div>
  <div class="units">${STAGES.map(stageCard).join('')}</div>
</div></section>

<section class="block"><div class="wrap">
  <div class="sec-head"><div><h2>ما لم نجده</h2></div></div>
  <ul class="prose-list">
    <li>لا يوجد مصدر عربي مجاني متحقق منه لتحليل البيانات (المرحلة ٣) ولا للتعلم العميق (المرحلة ٥).</li>
    <li>النسخة العربية من كتاب Pro Git غير متاحة على موقع Git الرسمي.</li>
    <li>خارطة الطريق نفسها وصلت كملخص لصورة، بلا رابط أصلي، فلم ننسبها لأي جهة.</li>
  </ul>
</div></section>`;

  return shell({
    page: 'paths/ai-engineer.html',
    depth: 1,
    title: 'مسار مهندس الذكاء الاصطناعي — مكتبة عز التعليمية الذكية',
    desc: 'خارطة طريق من ١١ مرحلة لتعلم هندسة الذكاء الاصطناعي، مع مصادر مجانية متحقق منها لكل مرحلة.',
    crumb: [{ ar: 'الرئيسية', href: 'index.html' }, { ar: 'المسارات', href: 'paths/index.html' }, { ar: 'مهندس الذكاء الاصطناعي' }],
    body,
  });
}

export function pathsIndexPage() {
  const body = `
<section class="page-head"><div class="wrap">
  <h1>المسارات التعليمية</h1>
  <p>مسارات كاملة خطوة بخطوة، بمصادر مجانية متحقق منها. كل مسار يذكر ما هو مناسب لمن ومتى.</p>
</div></section>
<section class="block"><div class="wrap">
  <div class="grid-cards">
    <article class="rcard">
      <div class="rcard-top"><span class="badge ok">مسار</span><span class="badge ghost">عربي وإنجليزي</span></div>
      <h3><a href="ai-engineer.html">مسار مهندس الذكاء الاصطناعي</a></h3>
      <p class="rcard-desc">١١ مرحلة من أساسيات البرمجة إلى نشر وكيل يعمل، بمصادر مجانية متحقق منها في <span dir="ltr">${VERIFIED}</span>.</p>
      <div class="rcard-meta"><span>${STAGES.reduce((a, s) => a + s.src.length, 0)} مصدرًا</span><span class="dot">·</span><span>آخر تحقق: <span dir="ltr">${VERIFIED}</span></span></div>
      <a class="btn-open" href="ai-engineer.html">افتح المسار ←</a>
    </article>
    <article class="rcard">
      <div class="rcard-top"><span class="badge ok">مرجع</span><span class="badge ghost">عربي</span></div>
      <h3><a href="tools.html">أدوات المسار</a></h3>
      <p class="rcard-desc">٢٥ أداة يستخدمها مهندس الذكاء الاصطناعي، بتصنيف واضح: مفتوحة المصدر، مجانية بحدود، ومدفوعة.</p>
      <div class="rcard-meta"><span>٢٥ أداة</span><span class="dot">·</span><span>آخر تحقق: <span dir="ltr">2026-12-23</span></span></div>
      <a class="btn-open" href="tools.html">افتح الأدوات ←</a>
    </article>
  </div>
</div></section>`;
  return shell({
    page: 'paths/index.html',
    depth: 1,
    title: 'المسارات التعليمية — مكتبة عز التعليمية الذكية',
    desc: 'مسارات تعليمية كاملة بمصادر مجانية متحقق منها.',
    crumb: [{ ar: 'الرئيسية', href: 'index.html' }, { ar: 'المسارات', href: 'paths/index.html' }],
    body,
  });
}
