import { esc, shell } from './html.mjs';

// أدوات مسار مهندس الذكاء الاصطناعي — كل رابط رسمي فُتح وتحقّق منه في 2026-12-23.
// التصنيف: open = مفتوح المصدر مجانًا بالكامل · freemium = مجاني بحدود أو رصيد · paid = مدفوع من الأول
const VERIFIED = '2026-12-23';

const BADGE = {
  open: ['مفتوح المصدر — مجاني', 'ok'],
  freemium: ['مجاني بحدود', 'warn'],
  paid: ['مدفوع', 'bad'],
};

const LEVEL = { beginner: 'مبتدئ', mid: 'متوسط', adv: 'متقدم' };

const TOOLS = [
  { id: 'python', ar: 'Python', stage: '١', level: 'beginner', kind: 'open', url: 'https://www.python.org/',
    what: 'لغة البرمجة التي يُكتب بها معظم كود الذكاء الاصطناعي.',
    role: 'أساس المراحل ١ إلى ١١: كل مكتبة بعدها تُستدعى من Python.',
    free: 'مجانية بالكامل ومفتوحة المصدر (رخصة PSF). لا اشتراك ولا حدود استخدام.' },
  { id: 'git', ar: 'Git', stage: '١', level: 'beginner', kind: 'open', url: 'https://git-scm.com/',
    what: 'نظام تتبّع تغييرات الملفات.',
    role: 'يحفظ نسخ مشروعك ويسمح بالرجوع لأي نسخة، وهو شرط العمل على أي مشروع حقيقي.',
    free: 'مجاني ومفتوح المصدر بالكامل.' },
  { id: 'github', ar: 'GitHub', stage: '١', level: 'beginner', kind: 'freemium', url: 'https://github.com/',
    what: 'منصة استضافة مستودعات Git والتعاون عليها.',
    role: 'مكان نشر الكود والمشاريع، ومنه تعمل الأتمتة (Actions).',
    free: 'الحساب مجاني بمستودعات عامة وخاصة. القيود تظهر في دقائق التشغيل الآلي للمستودعات الخاصة ومساحة الحزم؛ راجع صفحة الأسعار للحدود الحالية.' },
  { id: 'sql', ar: 'SQL — PostgreSQL', stage: '١', level: 'beginner', kind: 'open', url: 'https://www.postgresql.org/',
    what: 'لغة الاستعلام عن البيانات، وPostgreSQL قاعدة بيانات مفتوحة لتشغيلها.',
    role: 'قراءة البيانات من قواعدها قبل تحليلها أو تدريب نموذج عليها.',
    free: 'PostgreSQL مجاني ومفتوح المصدر بالكامل. (SQLite بديل أخف ومجاني أيضًا.)' },
  { id: 'numpy', ar: 'NumPy', stage: '٣', level: 'beginner', kind: 'open', url: 'https://numpy.org/',
    what: 'مكتبة الحسابات على المصفوفات.',
    role: 'أساس كل ما بعده: pandas وPyTorch يبنيان على مفاهيمه.',
    free: 'مفتوحة المصدر (رخصة BSD) ومجانية.' },
  { id: 'pandas', ar: 'pandas', stage: '٣', level: 'beginner', kind: 'open', url: 'https://pandas.pydata.org/',
    what: 'مكتبة تحليل الجداول.',
    role: 'تنظيف البيانات وتجميعها وقراءة CSV وExcel.',
    free: 'مفتوحة المصدر (BSD) ومجانية.' },
  { id: 'matplotlib', ar: 'Matplotlib', stage: '٣', level: 'beginner', kind: 'open', url: 'https://matplotlib.org/',
    what: 'مكتبة الرسم البياني الأساسية.',
    role: 'رؤية البيانات قبل بناء النموذج وبعد تقييمه.',
    free: 'مفتوحة المصدر (BSD) ومجانية.' },
  { id: 'seaborn', ar: 'Seaborn', stage: '٣', level: 'mid', kind: 'open', url: 'https://seaborn.pydata.org/',
    what: 'رسوم إحصائية جاهزة مبنية على Matplotlib.',
    role: 'توزيعات وعلاقات بين المتغيرات بسرعة وبشكل مقروء.',
    free: 'مفتوحة المصدر (BSD) ومجانية.' },
  { id: 'pytorch', ar: 'PyTorch', stage: '٥', level: 'mid', kind: 'open', url: 'https://pytorch.org/',
    what: 'إطار التعلم العميق الأكثر استخدامًا في البحث.',
    role: 'بناء الشبكات العصبية وتدريبها، وعليه تعتمد معظم مكتبات النماذج.',
    free: 'مفتوح المصدر (BSD) ومجاني، ويعمل على جهازك بلا حساب سحابي.' },
  { id: 'tensorflow', ar: 'TensorFlow', stage: '٥', level: 'mid', kind: 'open', url: 'https://www.tensorflow.org/',
    what: 'إطار تعلم عميق من Google.',
    role: 'بديل لـPyTorch؛ أنسب إن كنت ستنشر على منصات Google أو تستخدم TFLite على الهاتف.',
    free: 'مفتوح المصدر (Apache 2.0) ومجاني.' },
  { id: 'huggingface', ar: 'Hugging Face', stage: '٦', level: 'mid', kind: 'freemium', url: 'https://huggingface.co/',
    what: 'مستودع النماذج والمجموعات المكتبية الأكبر، ومنصة استضافة تطبيقات.',
    role: 'تحميل نموذج جاهز ونشره، وSpaces لنشر مشاريعك برابط.',
    free: 'الاستخدام العام مجاني. المساحات المجانية تنام بعد خمول وتعمل بموارد محدودة؛ خطة PRO مدفوعة اختيارية.' },
  { id: 'openai', ar: 'OpenAI API', stage: '٦', level: 'mid', kind: 'paid', url: 'https://platform.openai.com/',
    what: 'واجهة برمجية للنماذج اللغوية.',
    role: 'أسرع طريق لبناء شات بوت أو RAG، لكنه ليس الطريق الوحيد.',
    free: 'مدفوع بالاستخدام (تُحسب التكلفة بعدد الرموز). لا توجد طبقة مجانية دائمة. البديل المجاني: تشغيل نموذج مفتوح على جهازك عبر Hugging Face أو Ollama.' },
  { id: 'langchain', ar: 'LangChain', stage: '٧', level: 'mid', kind: 'open', url: 'https://www.langchain.com/',
    what: 'إطار لبناء تطبيقات تعتمد على النماذج اللغوية.',
    role: 'يربط النموذج بمصادرك وأدواتك: تقطيع، استرجاع، أوامر، ذاكرة.',
    free: 'مفتوح المصدر (MIT) ومجاني؛ لا حساب ولا اشتراك.' },
  { id: 'langgraph', ar: 'LangGraph', stage: '٨', level: 'adv', kind: 'open', url: 'https://www.langchain.com/langgraph',
    what: 'بناء وكلاء كرسوم بيانية بحالة وحلقات.',
    role: 'التحكم في وكيل متعدد الخطوات بدل سلسلة أوامر خطية.',
    free: 'مفتوح المصدر (MIT) ومجاني. توجد طبقة سحابية مُدارة اختيارية بمقابل.' },
  { id: 'llamaindex', ar: 'LlamaIndex', stage: '٧', level: 'mid', kind: 'open', url: 'https://www.llamaindex.ai/',
    what: 'إطار للفهرسة والاسترجاع فوق مستنداتك.',
    role: 'أسرع من LangChain حين يكون الهدف RAG على PDF ومستندات فقط.',
    free: 'مفتوح المصدر (MIT) ومجاني.' },
  { id: 'faiss', ar: 'FAISS', stage: '٧', level: 'adv', kind: 'open', url: 'https://github.com/facebookresearch/faiss',
    what: 'مكتبة بحث تشابه عالية السرعة.',
    role: 'فهرسة المتجهات محليًا بلا خدمة سحابية.',
    free: 'مفتوحة المصدر (MIT) ومجانية، تعمل على جهازك.' },
  { id: 'chroma', ar: 'Chroma', stage: '٧', level: 'beginner', kind: 'open', url: 'https://www.trychroma.com/',
    what: 'قاعدة بيانات متجهات خفيفة تعمل داخل مشروعك.',
    role: 'أسهل بداية لـRAG: تخزين المقاطع واسترجاعها بلا إعداد خادم.',
    free: 'مفتوحة المصدر (Apache 2.0) ومجانية محليًا.' },
  { id: 'pinecone', ar: 'Pinecone', stage: '٧', level: 'mid', kind: 'freemium', url: 'https://www.pinecone.io/',
    what: 'قاعدة بيانات متجهات سحابية مُدارة.',
    role: 'استرجاع سريع حين تكبر البيانات ولا تريد إدارة خادم.',
    free: 'طبقة مجانية محدودة بحدود تخزين وفهارس. الحدود تتغير، فراجع صفحة الأسعار قبل الاعتماد عليها.' },
  { id: 'qdrant', ar: 'Qdrant', stage: '٧', level: 'mid', kind: 'freemium', url: 'https://qdrant.tech/',
    what: 'قاعدة بيانات متجهات مفتوحة المصدر.',
    role: 'بديل مجاني بالكامل عند تشغيله على جهازك أو خادمك.',
    free: 'مفتوحة المصدر (Apache 2.0) ومجانية بلا حدود عند التشغيل الذاتي. السحابة المُدارة لها طبقة مجانية محدودة وخطط مدفوعة.' },
  { id: 'fastapi', ar: 'FastAPI', stage: '٩', level: 'mid', kind: 'open', url: 'https://fastapi.tiangolo.com/',
    what: 'إطار لبناء واجهات برمجية بلغة Python.',
    role: 'تحويل النموذج إلى خدمة يستدعيها تطبيق أو موقع.',
    free: 'مفتوح المصدر (MIT) ومجاني.' },
  { id: 'docker', ar: 'Docker', stage: '٩', level: 'mid', kind: 'freemium', url: 'https://www.docker.com/',
    what: 'حزم التطبيق في حاوية تعمل بنفس الطريقة على أي جهاز.',
    role: 'ينهي مشكلة «يعمل عندي فقط» قبل النشر.',
    free: 'المحرّك (Docker Engine) مجاني ومفتوح المصدر. Docker Desktop مجاني للاستخدام الشخصي والتعليمي والشركات الصغيرة، وبترخيص مدفوع للشركات الكبيرة؛ راجع شروط الترخيص الحالية.' },
  { id: 'aws', ar: 'AWS', stage: '٩', level: 'adv', kind: 'freemium', url: 'https://aws.amazon.com/free/',
    what: 'أكبر منصة سحابية.',
    role: 'تشغيل الخدمة على خادم حقيقي عند الحاجة.',
    free: 'طبقة مجانية محدودة بحدود استخدام ومدة، وبعض الخدمات مجانية دائمًا بحد صغير. التسجيل يطلب بطاقة، وما يتجاوز الحد يُحاسب.' },
  { id: 'azure', ar: 'Azure', stage: '٩', level: 'adv', kind: 'freemium', url: 'https://azure.microsoft.com/en-us/free/',
    what: 'سحابة مايكروسوفت.',
    role: 'بديل للسحابة مع تكامل مع أدوات مايكروسوفت.',
    free: 'رصيد محدود عند التسجيل وخدمات مجانية محدودة المدة، ثم تصبح مدفوعة. راجع الحدود الحالية.' },
  { id: 'gcp', ar: 'Google Cloud', stage: '٩', level: 'adv', kind: 'freemium', url: 'https://cloud.google.com/free',
    what: 'سحابة Google، وفيها مسرّعات ونماذج جاهزة.',
    role: 'مناسب لتشغيل نماذج أو تدريب صغير بتكلفة منخفضة.',
    free: 'طبقة مجانية بحدود استخدام شهري وخدمات «دائمة المجانية» محدودة، ورصيد تجريبي للمشروع الجديد. ما يتجاوزها مدفوع.' },
  { id: 'gha', ar: 'GitHub Actions (CI/CD)', stage: '٩', level: 'mid', kind: 'freemium', url: 'https://github.com/features/actions',
    what: 'أتمتة الاختبار والبناء والنشر داخل GitHub.',
    role: 'كل دفعة إلى المستودع تُختبر وتُنشر تلقائيًا بلا خطوات يدوية.',
    free: 'مجاني بحد دقائق شهريًا للمستودعات الخاصة، وأوسع للمستودعات العامة. الحدود قابلة للتغيير من GitHub.' },
];

function toolCard(t) {
  const [label, cls] = BADGE[t.kind];
  return `<article class="rcard" id="t-${esc(t.id)}">
    <div class="rcard-top">
      <span class="badge ${cls}">${label}</span>
      <span class="badge ghost">المرحلة ${esc(t.stage)}</span>
      <span class="badge ghost">${LEVEL[t.level]}</span>
    </div>
    <h3><a href="${esc(t.url)}" target="_blank" rel="noopener noreferrer">${esc(t.ar)}</a></h3>
    <p class="rcard-desc"><strong>إيه هي:</strong> ${esc(t.what)}</p>
    <p class="rcard-desc"><strong>دورها في المسار:</strong> ${esc(t.role)}</p>
    <p class="rcard-note"><strong>المجانية:</strong> ${esc(t.free)}</p>
    <div class="rcard-meta"><span>آخر تحقق: <span dir="ltr">${VERIFIED}</span></span></div>
    <a class="btn-open" href="${esc(t.url)}" target="_blank" rel="noopener noreferrer">الموقع الرسمي ↗</a>
  </article>`;
}

export function toolsPage() {
  const counts = {
    open: TOOLS.filter((t) => t.kind === 'open').length,
    freemium: TOOLS.filter((t) => t.kind === 'freemium').length,
    paid: TOOLS.filter((t) => t.kind === 'paid').length,
  };
  const body = `
<section class="page-head"><div class="wrap">
  <h1>أدوات مسار مهندس الذكاء الاصطناعي</h1>
  <p>${TOOLS.length} أداة، كل واحدة بتصنيف واضح: مفتوحة المصدر مجانًا بالكامل (${counts.open})، أو مجانية بحدود (${counts.freemium})، أو مدفوعة من الأول (${counts.paid}). كل رابط رسمي فُتح وتحقّق منه في <span dir="ltr">${VERIFIED}</span>.</p>
</div></section>

<section class="block"><div class="wrap">
  <div class="sec-head"><div><h2>اقرأ التصنيف قبل ما تحمّل</h2></div></div>
  <ul class="prose-list">
    <li><strong>مفتوح المصدر — مجاني:</strong> الكود متاح ويعمل على جهازك بلا حساب ولا حدود. هذا هو الأغلب في هذه القائمة، وهو الأنسب للتعلم.</li>
    <li><strong>مجاني بحدود:</strong> الحساب مجاني لكن هناك سقف (تخزين، دقائق تشغيل، رصيد، أو نوم بعد خمول). السقف يتغير من وقت لآخر، فنراجع صفحة الأسعار قبل الاعتماد عليه.</li>
    <li><strong>مدفوع:</strong> لا يُضاف إلا بتنبيه صريح. في القائمة أداة واحدة مدفوعة (OpenAI API)، ومكتوب لها البديل المجاني.</li>
    <li>لا نضع هنا أي أداة لم نفتح موقعها الرسمي ونتأكد أنه هو الموقع الصحيح.</li>
  </ul>
</div></section>

<section class="block alt"><div class="wrap">
  <div class="sec-head"><div><h2>الأدوات</h2><p>مرتبة حسب ترتيب ظهورها في المسار</p></div></div>
  <div class="grid-cards">${TOOLS.map(toolCard).join('')}</div>
</div></section>`;

  return shell({
    page: 'paths/tools.html',
    depth: 1,
    title: 'أدوات مسار مهندس الذكاء الاصطناعي — مكتبة عز التعليمية الذكية',
    desc: 'أدوات المسار مع تصنيف المجانية: مفتوحة المصدر، مجانية بحدود، ومدفوعة، بروابط رسمية متحقق منها.',
    crumb: [{ ar: 'الرئيسية', href: 'index.html' }, { ar: 'المسارات', href: 'paths/index.html' }, { ar: 'أدوات المسار' }],
    body,
  });
}
