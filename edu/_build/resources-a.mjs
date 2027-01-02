// الموارد — الجزء الأول: مصرية وعربية ومفتوحة
// كل رابط هنا فُتح فعليًا في 2026-12-15 (HTTP 200 أو قراءة صفحة بالمتصفح)، ولم يُضف أي رابط لم نتحقق منه.
export const RESOURCES_A = [
  {
    id: 'claude-work-tools', ar: 'Claude — جداول البيانات واللوحات وبيانات العمل', en: 'Claude Sheets, Whiteboards & Data',
    url: 'https://claude.com/resources/articles/sheets-whiteboards-data', grp: 'teachers', types: ['tool'], stages: ['prep', 'secondary'],
    subjects: ['ict'], curric: ['gov-ar', 'official-lang', 'private-ar', 'intl-british', 'intl-american'],
    lang: 'en', free: 'free', reg: 'required',
    desc: 'أدوات Anthropic داخل Claude: جداول بيانات يبنيها Claude بالمعادلات والصفحات، ولوحة عمل مشتركة، وتحليل بيانات. الشرح على الموقع الرسمي لا على مقال وسيط.',
    note: 'أُعلنت في ١٠ نوفمبر ٢٠٢٦ كميزة تجريبية للمشتركين، ثم صارت متاحة على كل الخطط بما فيها المجانية من ١٧ ديسمبر ٢٠٢٦ (تحديث منشور على نفس الصفحة). مصر ضمن الدول المدعومة رسميًا. تحتاج حسابًا مجانيًا، والوظائف أبسط من Excel.',
    ev: 'HTTP 200 · claude.com صفحة Anthropic الرسمية · سياسة الدول المدعومة تحديث 2026-11-12 · 2026-12-23'
  },
  {
    id: 'bc-learnenglish', ar: 'British Council — LearnEnglish', en: 'British Council LearnEnglish',
    url: 'https://learnenglish.britishcouncil.org/', grp: 'langs', types: ['video', 'explain', 'drill'], stages: ['prep', 'secondary'],
    subjects: ['english'], curric: ['gov-ar', 'official-lang', 'official-distinguished', 'private-ar', 'intl-british', 'intl-american'],
    lang: 'en', free: 'free', reg: 'optional',
    desc: 'مكتبة المجلس الثقافي البريطاني المجانية لتعلم الإنجليزية: قراءة واستماع وقواعد ومفردات وأنشطة قصيرة من ٥ إلى ٣٠ دقيقة، مصنفة بمستويات CEFR من A1 إلى C1.',
    note: 'المحتوى مجاني بالكامل بلا كارت. الحساب اختياري ويُستخدم لحفظ التقدم فقط. لا يمنح هذا القسم شهادة معتمدة.',
    ev: 'HTTP 200 · صفحة رسمية من المجلس الثقافي البريطاني · فُتحت ورُوجعت · 2026-12-23'
  },
  {
    id: 'bc-kids', ar: 'British Council — LearnEnglish Kids', en: 'British Council LearnEnglish Kids',
    url: 'https://learnenglishkids.britishcouncil.org/', grp: 'langs', types: ['video', 'game', 'story'], stages: ['kg', 'primary'],
    subjects: ['english'], curric: ['gov-ar', 'official-lang', 'official-distinguished', 'private-ar', 'intl-british', 'intl-american'],
    lang: 'en', free: 'free', reg: 'optional',
    desc: 'موقع المجلس الثقافي البريطاني للأطفال: قصص وأغاني وألعاب وأنشطة طباعة لتعلم الإنجليزية من الحضانة إلى الابتدائي.',
    note: 'مجاني بالكامل وبلا كارت. مناسب للأطفال، ولا يطلب بيانات شخصية عند الاستخدام بدون حساب.',
    ev: 'HTTP 200 · صفحة رسمية من المجلس الثقافي البريطاني · فُتحت ورُوجعت · 2026-12-23'
  },
  {
    id: 'bc-teens', ar: 'British Council — LearnEnglish Teens', en: 'British Council LearnEnglish Teens',
    url: 'https://learnenglishteens.britishcouncil.org/', grp: 'langs', types: ['video', 'explain', 'drill'], stages: ['prep', 'secondary'],
    subjects: ['english'], curric: ['gov-ar', 'official-lang', 'official-distinguished', 'private-ar', 'intl-british', 'intl-american'],
    lang: 'en', free: 'free', reg: 'optional',
    desc: 'نسخة المجلس الثقافي البريطاني للمراهقين: مهارات القراءة والكتابة والاستماع والمحادثة، مع تدريبات على الامتحانات.',
    note: 'مجاني بالكامل بلا كارت.',
    ev: 'HTTP 200 · صفحة رسمية من المجلس الثقافي البريطاني · فُتحت ورُوجعت · 2026-12-23'
  },
  {
    id: 'bc-level-test', ar: 'British Council — اختبار تحديد المستوى', en: 'British Council free level test',
    url: 'https://learnenglish.britishcouncil.org/english-levels/online-english-level-test', grp: 'tests', types: ['test'], stages: ['prep', 'secondary'],
    subjects: ['english'], curric: ['gov-ar', 'official-lang', 'official-distinguished', 'private-ar', 'intl-british', 'intl-american'],
    lang: 'en', free: 'free', reg: 'optional',
    desc: 'اختبار مجاني عبر الإنترنت يعطي مؤشرًا تقريبيًا لمستوى المتعلم في الإنجليزية قبل اختيار المواد المناسبة.',
    note: 'مجاني بلا كارت. النتيجة تقديرية وليست شهادة معتمدة.',
    ev: 'HTTP 200 · صفحة رسمية من المجلس الثقافي البريطاني · فُتحت ورُوجعت · 2026-12-23'
  },
  {
    id: 'bc-podcasts', ar: 'British Council — LearnEnglish Podcasts', en: 'British Council LearnEnglish Podcasts',
    url: 'https://learnenglish.britishcouncil.org/general-english/podcasts', grp: 'langs', types: ['audio'], stages: ['prep', 'secondary'],
    subjects: ['english'], curric: ['gov-ar', 'official-lang', 'official-distinguished', 'private-ar', 'intl-british', 'intl-american'],
    lang: 'en', free: 'free', reg: 'optional',
    desc: 'بودكاست المجلس الثقافي البريطاني لتعلم الإنجليزية بالاستماع، مع نصوص الأنشطة والتمارين المصاحبة.',
    note: 'مجاني بالكامل بلا كارت.',
    ev: 'HTTP 200 · صفحة رسمية من المجلس الثقافي البريطاني · فُتحت ورُوجعت · 2026-12-23'
  },
  {
    id: 'bc-apps', ar: 'British Council — تطبيقات LearnEnglish', en: 'British Council LearnEnglish apps',
    url: 'https://learnenglish.britishcouncil.org/apps', grp: 'langs', types: ['app'], stages: ['primary', 'prep', 'secondary'],
    subjects: ['english'], curric: ['gov-ar', 'official-lang', 'official-distinguished', 'private-ar', 'intl-british', 'intl-american'],
    lang: 'en', free: 'free', reg: 'optional',
    desc: 'تطبيقات المجلس الثقافي البريطاني لتعلم الإنجليزية على الهاتف، منها تطبيق القواعد والمفردات والاستماع.',
    note: 'التطبيقات مجانية للتحميل والاستخدام.',
    ev: 'HTTP 200 · صفحة رسمية من المجلس الثقافي البريطاني · فُتحت ورُوجعت · 2026-12-23'
  },
  {
    id: 'bc-listening', ar: 'British Council — مهارة الاستماع', en: 'British Council listening practice',
    url: 'https://learnenglish.britishcouncil.org/skills/listening', grp: 'langs', types: ['audio', 'drill'], stages: ['prep', 'secondary'],
    subjects: ['english'], curric: ['gov-ar', 'official-lang', 'official-distinguished', 'private-ar', 'intl-british', 'intl-american'],
    lang: 'en', free: 'free', reg: 'optional',
    desc: 'تمارين استماع متدرجة بمستويات CEFR، مع النص المكتوب والأسئلة بعد كل مقطع.',
    note: 'مجاني بالكامل بلا كارت.',
    ev: 'HTTP 200 · صفحة رسمية من المجلس الثقافي البريطاني · فُتحت ورُوجعت · 2026-12-23'
  },
  {
    id: 'bc-reading', ar: 'British Council — مهارة القراءة', en: 'British Council reading practice',
    url: 'https://learnenglish.britishcouncil.org/skills/reading', grp: 'langs', types: ['explain', 'drill'], stages: ['prep', 'secondary'],
    subjects: ['english'], curric: ['gov-ar', 'official-lang', 'official-distinguished', 'private-ar', 'intl-british', 'intl-american'],
    lang: 'en', free: 'free', reg: 'optional',
    desc: 'نصوص قراءة متدرجة من A1 إلى C1 مع أسئلة فهم وتدريبات مفردات.',
    note: 'مجاني بالكامل بلا كارت.',
    ev: 'HTTP 200 · صفحة رسمية من المجلس الثقافي البريطاني · فُتحت ورُوجعت · 2026-12-23'
  },
  {
    id: 'bc-vocab', ar: 'British Council — المفردات', en: 'British Council vocabulary',
    url: 'https://learnenglish.britishcouncil.org/vocabulary', grp: 'langs', types: ['explain', 'drill'], stages: ['prep', 'secondary'],
    subjects: ['english'], curric: ['gov-ar', 'official-lang', 'official-distinguished', 'private-ar', 'intl-british', 'intl-american'],
    lang: 'en', free: 'free', reg: 'optional',
    desc: 'تدريبات مفردات مرتبة بالمستوى والموضوع، مع أمثلة ونطق.',
    note: 'مجاني بالكامل بلا كارت.',
    ev: 'HTTP 200 · صفحة رسمية من المجلس الثقافي البريطاني · فُتحت ورُوجعت · 2026-12-23'
  },
  {
    id: 'bc-business', ar: 'British Council — إنجليزي العمل', en: 'British Council Business English',
    url: 'https://learnenglish.britishcouncil.org/business-english', grp: 'langs', types: ['explain', 'drill'], stages: ['secondary'],
    subjects: ['english'], curric: ['gov-ar', 'official-lang', 'official-distinguished', 'private-ar', 'intl-british', 'intl-american'],
    lang: 'en', free: 'free', reg: 'optional',
    desc: 'إنجليزية العمل: البريد والاجتماعات والعروض والمصطلحات الوظيفية، بمستويات متدرجة.',
    note: 'مجاني بالكامل بلا كارت.',
    ev: 'HTTP 200 · صفحة رسمية من المجلس الثقافي البريطاني · فُتحت ورُوجعت · 2026-12-23'
  },
  {
    id: 'moe-eg', ar: 'وزارة التربية والتعليم المصرية', en: 'Egyptian Ministry of Education',
    url: 'https://moe.gov.eg/', grp: 'egypt', types: ['extra'], stages: ['kg', 'primary', 'prep', 'secondary'],
    subjects: [], curric: ['gov-ar', 'official-lang', 'official-distinguished', 'private-ar', 'private-en', 'private-fr'],
    lang: 'ar', free: 'free', reg: 'none',
    desc: 'الموقع الرسمي للوزارة: القرارات والامتحانات والجداول والأخبار الرسمية التي تُبنى عليها بقية المصادر.',
    note: 'المحتوى يتغير بقرارات الوزارة؛ راجع تاريخ آخر تحقق قبل الاعتماد على أي قرار أو جدول.',
    ev: 'HTTP 200 · صفحة رئيسية كاملة · 2026-12-15'
  },
  {
    id: 'madrasa', ar: 'منصة مدرسة', en: 'Madrasa',
    url: 'https://madrasa.org/', grp: 'arabic', types: ['video', 'explain'], stages: ['kg', 'primary', 'prep', 'secondary'],
    subjects: ['arabic', 'english', 'math', 'science', 'social', 'religion', 'ict'], curric: ['gov-ar', 'official-lang', 'private-ar'],
    lang: 'ar', free: 'free', reg: 'none',
    desc: 'منصة عربية مجانية بدروس مصورة مرتبة حسب الصف والمادة، من الابتدائي إلى الثانوي، مع مسارات للحضانة.',
    note: 'منهجها عربي عام وليس نسخة حرفية من منهج وزارة التربية والتعليم المصرية؛ استخدمها كشرح مساند.',
    ev: 'HTTP 200 · Madrasa · 2026-12-15'
  },
  {
    id: 'edraak', ar: 'منصة إدراك', en: 'Edraak',
    url: 'https://www.edraak.org/', grp: 'arabic', types: ['explain', 'extra'], stages: ['prep', 'secondary'],
    subjects: ['math', 'science', 'english', 'skills'], curric: ['gov-ar'],
    lang: 'ar', free: 'free', reg: 'required',
    desc: 'دورات عربية مجانية في المواد الدراسية والمهارات، بمسارات مرتبة واختبارات قصيرة.',
    note: 'التسجيل مجاني ومطلوب لمتابعة الدورة، وبعض المسارات قد تُغلق أو تتغير مواعيدها.',
    ev: 'HTTP 200 · 2026-12-15'
  },
  {
    id: 'rwaq', ar: 'منصة رواق', en: 'Rwaq',
    url: 'https://rwaq.org/', grp: 'arabic', types: ['explain', 'extra'], stages: ['secondary'],
    subjects: ['arabic', 'science', 'skills'], curric: [],
    lang: 'ar', free: 'free', reg: 'required',
    desc: 'منصة عربية للتعليم المفتوح بدورات مسجلة في مواد أكاديمية ومهارات، مجانية بالكامل.',
    note: 'التسجيل مطلوب لمتابعة المسار، والدورات تفتح وتُغلق على دفعات.',
    ev: 'HTTP 200 · 2026-12-15'
  },
  {
    id: '3asafeer', ar: 'عصافير', en: '3asafeer',
    url: 'https://www.3asafeer.com/', grp: 'arabic', types: ['extra', 'ebook'], stages: ['kg', 'primary'],
    subjects: ['arabic', 'stories', 'worksheets'], curric: ['gov-ar', 'private-ar'],
    lang: 'ar', free: 'free', reg: 'optional',
    desc: 'قصص أطفال عربية متدرجة المستوى بالصوت والصورة، مناسبة لتأسيس القراءة في الحضانة والابتدائي.',
    note: 'جزء من المكتبة مجاني بالكامل، وبعض المسارات تحتاج حسابًا أو اشتراكًا؛ افتح القصة وتأكد قبل الاعتماد عليها.',
    ev: 'قراءة صفحة بالمتصفح · «عصافير | قصص أطفال وتعلم اللغة العربية» · 2026-12-15'
  },
  {
    id: 'hindawi', ar: 'مؤسسة هنداوي', en: 'Hindawi Foundation',
    url: 'https://www.hindawi.org/', grp: 'reading', types: ['ebook', 'extra'], stages: ['prep', 'secondary'],
    subjects: ['arabic', 'history', 'philosophy', 'psychology'], curric: [],
    lang: 'ar', free: 'free', reg: 'none',
    desc: 'آلاف الكتب العربية في الأدب والفكر والتاريخ والعلوم، تُنشر مجانًا بصيغ PDF وEPUB من المؤسسة نفسها.',
    note: 'الكتب المنشورة هنا من إصدارات المؤسسة نفسها أو من الملك العام؛ لا تنسخ كتبًا من مصادر أخرى باسمها.',
    ev: 'قراءة صفحة بالمتصفح · hindawi.org · 2026-12-15'
  },
  {
    id: 'marefa', ar: 'المعرفة — الموسوعة العربية', en: 'Marefa Arabic Encyclopedia',
    url: 'https://www.marefa.org/', grp: 'reading', types: ['extra'], stages: ['prep', 'secondary'],
    subjects: ['social', 'history', 'geography', 'science'], curric: [],
    lang: 'ar', free: 'free', reg: 'none',
    desc: 'موسوعة عربية مفتوحة بمقالات مرجعية في التاريخ والجغرافيا والعلوم، مفيدة للبحث المدرسي.',
    note: 'موسوعة يحررها مستخدمون؛ استخدمها كبداية بحث ثم ارجع إلى مصدر أكاديمي.',
    ev: 'قراءة صفحة بالمتصفح · الصفحة الرئيسية · 2026-12-15'
  },
  {
    id: 'khan-ar', ar: 'أكاديمية خان بالعربية', en: 'Khan Academy Arabic',
    url: 'https://ar.khanacademy.org/', grp: 'arabic', types: ['video', 'explain', 'drill'], stages: ['primary', 'prep', 'secondary'],
    subjects: ['math', 'science', 'english'], curric: ['gov-ar', 'official-lang', 'private-ar'],
    lang: 'ar', free: 'free', reg: 'optional',
    desc: 'نسخة عربية من دروس خان: فيديو وشرح وتمارين تفاعلية في الرياضيات والعلوم، مرتبة من الأساسيات إلى المستوى الأعلى.',
    note: 'الترجمة العربية لا تغطي كل الدروس؛ بعض المسارات يفتح بالإنجليزية.',
    ev: 'HTTP 200 · ar.khanacademy.org · 2026-12-15'
  },
  {
    id: 'khan', ar: 'أكاديمية خان', en: 'Khan Academy',
    url: 'https://www.khanacademy.org/', grp: 'video', types: ['video', 'explain', 'drill'], stages: ['primary', 'prep', 'secondary'],
    subjects: ['math', 'science', 'english', 'physics', 'chemistry', 'biology'], curric: ['intl-american', 'intl-british', 'gov-ar'],
    lang: 'en', free: 'free', reg: 'optional',
    desc: 'دروس فيديو وتمارين متدرجة مع تصحيح فوري في الرياضيات والعلوم والقراءة، من الحضانة إلى الجامعة.',
    note: 'الحساب مجاني ويُستخدم لحفظ التقدم فقط؛ المحتوى نفسه مفتوح بدون تسجيل.',
    ev: 'HTTP 200 · 2026-12-15'
  },
  {
    id: 'ck12', ar: 'CK-12', en: 'CK-12',
    url: 'https://www.ck12.org/', grp: 'open', types: ['book', 'ebook', 'explain', 'drill'], stages: ['prep', 'secondary'],
    subjects: ['math', 'science', 'physics', 'chemistry', 'biology'], curric: ['intl-american', 'gov-ar'],
    lang: 'en', free: 'free', reg: 'optional',
    desc: 'كتب مدرسية مرنة (FlexBooks) ومحاكاة وتدريبات في العلوم والرياضيات، تُعدّل وتُطبع مجانًا.',
    note: 'المحتوى مبني على معايير أمريكية، فاستخدمه كشرح مساند لا كبديل للكتاب المصري.',
    ev: 'HTTP 200 · CK12-Foundation · 2026-12-15'
  },
  {
    id: 'openstax', ar: 'OpenStax', en: 'OpenStax',
    url: 'https://openstax.org/', grp: 'open', types: ['book', 'ebook'], stages: ['secondary'],
    subjects: ['physics', 'chemistry', 'biology', 'math', 'statistics'], curric: ['intl-american'],
    lang: 'en', free: 'free', reg: 'none',
    desc: 'كتب جامعية محكّمة مجانية في الفيزياء والكيمياء والأحياء والرياضيات والإحصاء، بصيغ PDF ونسخ ويب.',
    note: 'مستوى الكتب جامعي؛ مناسب للثانوي المتفوق وللمراجعة المتقدمة.',
    ev: 'HTTP 200 · OpenStax · 2026-12-15'
  },
  {
    id: 'libretexts', ar: 'LibreTexts', en: 'LibreTexts',
    url: 'https://libretexts.org/', grp: 'open', types: ['book', 'ebook', 'explain'], stages: ['secondary'],
    subjects: ['math', 'physics', 'chemistry', 'biology', 'statistics'], curric: [],
    lang: 'en', free: 'free', reg: 'none',
    desc: 'مكتبة كتب مفتوحة مقسمة بالمادة والمستوى، مع إمكانية تحميل نسخة PDF من كل كتاب.',
    note: 'الترتيب يتبع مقررات جامعية أمريكية، وليس المنهج المصري.',
    ev: 'HTTP 200 · LibreTexts · 2026-12-15'
  },
  {
    id: 'oercommons', ar: 'OER Commons', en: 'OER Commons',
    url: 'https://www.oercommons.org/', grp: 'open', types: ['extra', 'aids', 'explain'], stages: ['kg', 'primary', 'prep', 'secondary'],
    subjects: [], curric: [],
    lang: 'en', free: 'free', reg: 'optional',
    desc: 'محرك بحث لمصادر تعليمية مفتوحة الترخيص، يمكن تصفيتها بالمادة والمرحلة ونوع المورد والترخيص.',
    note: 'كل مورد له ترخيص مختلف؛ افتح صفحة المورد واقرأ الترخيص قبل إعادة النشر.',
    ev: 'HTTP 200 · OER Commons · 2026-12-15'
  },
  {
    id: 'saylor', ar: 'أكاديمية سيلور', en: 'Saylor Academy',
    url: 'https://www.saylor.org/', grp: 'open', types: ['explain', 'drill'], stages: ['secondary'],
    subjects: ['math', 'science', 'english', 'skills'], curric: [],
    lang: 'en', free: 'free', reg: 'required',
    desc: 'دورات مجانية كاملة بمنهج مرتب واختبارات، مع شهادة مجانية عند إتمام الدورة.',
    note: 'التسجيل مجاني ومطلوب، والمستوى جامعي تمهيدي.',
    ev: 'HTTP 200 · Saylor · 2026-12-15'
  },
  {
    id: 'openlearn', ar: 'OpenLearn — الجامعة المفتوحة', en: 'OpenLearn (The Open University)',
    url: 'https://www.open.edu/openlearn/', grp: 'open', types: ['explain', 'extra'], stages: ['secondary'],
    subjects: ['science', 'math', 'skills'], curric: [],
    lang: 'en', free: 'free', reg: 'optional',
    desc: 'مئات الدورات المجانية القصيرة من الجامعة المفتوحة البريطانية، بمواد قراءة وأنشطة واختبارات.',
    note: 'الشهادة الرسمية مدفوعة، أما الدراسة والمحتوى فمجانيان.',
    ev: 'قراءة صفحة · «The home of free learning» · 2026-12-15'
  },
  {
    id: 'futurelearn', ar: 'FutureLearn', en: 'FutureLearn',
    url: 'https://www.futurelearn.com/', grp: 'open', types: ['explain', 'extra'], stages: ['secondary'],
    subjects: ['science', 'skills', 'english'], curric: [],
    lang: 'en', free: 'limited', reg: 'required',
    desc: 'دورات قصيرة من جامعات ومؤسسات، يمكن متابعتها مجانًا لمدة محددة لكل دورة.',
    note: 'الوصول المجاني محدود بالمدة، والشهادة والوصول الدائم مدفوعان — لا نقدّمها هنا كمجانية كاملة.',
    ev: 'قراءة صفحة · FutureLearn · 2026-12-15'
  },
  {
    id: 'alison', ar: 'Alison', en: 'Alison',
    url: 'https://alison.com/', grp: 'open', types: ['explain', 'extra'], stages: ['secondary'],
    subjects: ['skills', 'english', 'ict'], curric: [],
    lang: 'en', free: 'free', reg: 'required',
    desc: 'دورات مجانية في المهارات والحاسب واللغات، مع اختبارات قصيرة بعد كل وحدة.',
    note: 'الشهادة المطبوعة مدفوعة؛ الدراسة نفسها مجانية.',
    ev: 'HTTP 200 · «Free Online Courses» · 2026-12-15'
  },
  {
    id: 'bbc-bitesize', ar: 'BBC Bitesize', en: 'BBC Bitesize',
    url: 'https://www.bbc.co.uk/bitesize', grp: 'open', types: ['explain', 'summary', 'drill', 'exam'], stages: ['primary', 'prep', 'secondary'],
    subjects: ['math', 'science', 'english', 'history', 'geography'], curric: ['intl-british'],
    lang: 'en', free: 'free', reg: 'none',
    desc: 'مراجعة وشرح واختبارات قصيرة مرتبة على المراحل البريطانية من الابتدائي إلى GCSE.',
    note: 'مبني على المنهج البريطاني؛ مفيد لمدارس المنهج البريطاني وللغة الإنجليزية عمومًا.',
    ev: 'HTTP 200 · Home - BBC Bitesize · 2026-12-15'
  },
  {
    id: 'mit-ocw', ar: 'MIT OpenCourseWare', en: 'MIT OpenCourseWare',
    url: 'https://ocw.mit.edu/', grp: 'open', types: ['explain', 'book'], stages: ['secondary'],
    subjects: ['math', 'physics', 'chemistry', 'biology', 'ict'], curric: [],
    lang: 'en', free: 'free', reg: 'none',
    desc: 'مواد مقررات معهد MIT كاملة: محاضرات وواجبات وامتحانات سابقة وحلولها، مجانًا وبدون تسجيل.',
    note: 'مستوى جامعي؛ مناسب للطالب المتفوق في الثانوي وللمعلم الذي يريد تعميق المادة.',
    ev: 'HTTP 200 · MIT OpenCourseWare · 2026-12-15'
  },
];
