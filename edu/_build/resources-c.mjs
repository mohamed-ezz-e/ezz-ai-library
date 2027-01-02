// الموارد — الجزء الثالث: رياضيات، برمجة، اختبارات، لغات، أدوات المعلم
export const RESOURCES_C = [
  {
    id: 'geogebra', ar: 'GeoGebra', en: 'GeoGebra',
    url: 'https://www.geogebra.org/', grp: 'stem', types: ['aids', 'explain', 'game'], stages: ['prep', 'secondary'],
    subjects: ['math', 'physics', 'statistics'], curric: [],
    lang: 'ar', free: 'free', reg: 'optional',
    desc: 'أدوات هندسة جبرية تفاعلية ورسوم بيانية وأنشطة جاهزة، وواجهتها متاحة بالعربية.',
    note: 'الحساب اختياري لحفظ الأعمال؛ الأدوات نفسها تعمل بدون تسجيل.',
    ev: 'HTTP 200 · GeoGebra · 2026-12-15'
  },
  {
    id: 'desmos', ar: 'Desmos', en: 'Desmos',
    url: 'https://www.desmos.com/', grp: 'stem', types: ['aids', 'explain'], stages: ['prep', 'secondary'],
    subjects: ['math', 'statistics'], curric: [],
    lang: 'en', free: 'free', reg: 'optional',
    desc: 'آلة حاسبة بيانية سريعة وأنشطة فصلية جاهزة، تُستخدم في تدريس الدوال والإحصاء.',
    note: 'الواجهة إنجليزية، والحساب مطلوب فقط لحفظ الأنشطة ومشاركتها.',
    ev: 'HTTP 200 · Desmos · 2026-12-15'
  },
  {
    id: 'mathsisfun', ar: 'Math is Fun', en: 'Math is Fun',
    url: 'https://www.mathsisfun.com/', grp: 'stem', types: ['explain', 'drill'], stages: ['primary', 'prep'],
    subjects: ['math'], curric: [],
    lang: 'en', free: 'free', reg: 'none',
    desc: 'شرح مبسط لكل موضوعات الرياضيات المدرسية مع أمثلة وتدريبات قصيرة.',
    note: 'بالإنجليزية وبأسلوب سهل؛ الأنسب كشرح مساند للطالب الذي يقرأ بالإنجليزية.',
    ev: 'HTTP 200 · Math is Fun · 2026-12-15'
  },
  {
    id: 'coolmath4kids', ar: 'CoolMath4Kids', en: 'CoolMath4Kids',
    url: 'https://www.coolmath4kids.com/', grp: 'stem', types: ['game', 'explain'], stages: ['kg', 'primary'],
    subjects: ['math'], curric: [],
    lang: 'en', free: 'free', reg: 'none',
    desc: 'دروس وألعاب حسابية للأطفال في الجمع والطرح والضرب والكسور.',
    note: 'بالإنجليزية، ومناسب للتدريب الحر لا للتقييم.',
    ev: 'HTTP 200 · CoolMath4Kids · 2026-12-15'
  },
  {
    id: 'mathplayground', ar: 'Math Playground', en: 'Math Playground',
    url: 'https://www.mathplayground.com/', grp: 'stem', types: ['game', 'drill'], stages: ['primary', 'prep'],
    subjects: ['math'], curric: [],
    lang: 'en', free: 'free', reg: 'none',
    desc: 'ألعاب وتحديات رياضية مرتبة بالمهارة، مع مسائل كلامية.',
    note: 'إعلانات في النسخة المجانية؛ استخدمها بإشراف ولي الأمر.',
    ev: 'HTTP 200 · Math Playground · 2026-12-15'
  },
  {
    id: 'mathdrills', ar: 'Math-Drills', en: 'Math-Drills',
    url: 'https://www.math-drills.com/', grp: 'teachers', types: ['aids', 'drill'], stages: ['primary', 'prep'],
    subjects: ['math'], curric: [],
    lang: 'en', free: 'free', reg: 'none',
    desc: 'آلاف أوراق تدريب الرياضيات جاهزة للطباعة مع نماذج إجابات.',
    note: 'أوراق إنجليزية؛ الأرقام والعمليات صالحة لأي منهج.',
    ev: 'HTTP 200 · Free Math Worksheets · 2026-12-15'
  },
  {
    id: 'commoncoresheets', ar: 'Common Core Sheets', en: 'Common Core Sheets',
    url: 'https://www.commoncoresheets.com/', grp: 'teachers', types: ['aids', 'drill', 'exam'], stages: ['primary', 'prep'],
    subjects: ['math', 'english'], curric: ['intl-american'],
    lang: 'en', free: 'free', reg: 'none',
    desc: 'مولّد أوراق عمل واختبارات قصيرة في الرياضيات والقراءة، مع إجابات.',
    note: 'مبني على معايير أمريكية؛ مفيد للتدريب لا لمطابقة المنهج المصري.',
    ev: 'HTTP 200 · 2026-12-15'
  },
  {
    id: 'worksheetworks', ar: 'WorksheetWorks', en: 'WorksheetWorks',
    url: 'https://www.worksheetworks.com/', grp: 'teachers', types: ['aids'], stages: ['primary', 'prep'],
    subjects: ['math', 'english', 'arabic'], curric: [],
    lang: 'en', free: 'free', reg: 'none',
    desc: 'مولّد أوراق عمل قابل للتخصيص في الرياضيات واللغة والخرائط، تُطبع مباشرة.',
    note: 'المحتوى إنجليزي، لكن مولّد الخط والنسخ يصلح للتدريب على الكتابة.',
    ev: 'HTTP 200 · WorksheetWorks.com · 2026-12-15'
  },
  {
    id: 'k5learning', ar: 'K5 Learning', en: 'K5 Learning',
    url: 'https://www.k5learning.com/', grp: 'teachers', types: ['aids', 'drill'], stages: ['kg', 'primary'],
    subjects: ['math', 'english'], curric: [],
    lang: 'en', free: 'limited', reg: 'optional',
    desc: 'أوراق عمل مجانية للقراءة والرياضيات من الحضانة إلى الخامس، مع برنامج مدفوع منفصل.',
    note: 'الأوراق مجانية، والبرنامج التفاعلي مدفوع — نعرض هنا الأوراق فقط.',
    ev: 'HTTP 200 · Free worksheets · 2026-12-15'
  },
  {
    id: 'thatquiz', ar: 'ThatQuiz', en: 'ThatQuiz',
    url: 'https://www.thatquiz.org/', grp: 'tests', types: ['exam', 'drill'], stages: ['primary', 'prep', 'secondary'],
    subjects: ['math', 'science', 'geography', 'english'], curric: [],
    lang: 'ar', free: 'free', reg: 'none',
    desc: 'اختبارات قصيرة جاهزة ومصححة آليًا في الرياضيات والعلوم والجغرافيا، وبواجهة عربية.',
    note: 'يمكن للمعلم إنشاء اختبار برابط للطلاب؛ لا يحتاج الطالب حسابًا.',
    ev: 'HTTP 200 · ThatQuiz · 2026-12-15'
  },
  {
    id: 'kahoot', ar: 'Kahoot!', en: 'Kahoot!',
    url: 'https://kahoot.com/', grp: 'tests', types: ['game', 'exam'], stages: ['primary', 'prep', 'secondary'],
    subjects: [], curric: [],
    lang: 'en', free: 'limited', reg: 'required',
    desc: 'مسابقات صفية تفاعلية على الهاتف، مع بنك أسئلة جاهز وإنشاء أسئلة خاصة.',
    note: 'الخطة المجانية محدودة بعدد اللاعبين والأسئلة؛ بعض المزايا باشتراك.',
    ev: 'HTTP 200 · Kahoot! · 2026-12-15'
  },
  {
    id: 'wayground', ar: 'Wayground (Quizizz)', en: 'Wayground (Quizizz)',
    url: 'https://wayground.com/', grp: 'tests', types: ['exam', 'drill'], stages: ['primary', 'prep', 'secondary'],
    subjects: [], curric: [],
    lang: 'en', free: 'limited', reg: 'required',
    desc: 'اختبارات وتدريبات تفاعلية بأسئلة متنوعة وتقارير مباشرة للمعلم.',
    note: 'الخطة المجانية محدودة، والاسم تغيّر من Quizizz إلى Wayground.',
    ev: 'HTTP 200 · wayground.com · 2026-12-15'
  },
  {
    id: 'codeorg', ar: 'Code.org', en: 'Code.org',
    url: 'https://code.org/', grp: 'coding', types: ['explain', 'game', 'aids'], stages: ['kg', 'primary', 'prep', 'secondary'],
    subjects: ['ict'], curric: [],
    lang: 'ar', free: 'free', reg: 'optional',
    desc: 'مناهج برمجة مجانية كاملة من الحضانة إلى الثانوي، ودروس «ساعة البرمجة» بالعربية.',
    note: 'بعض المسارات مترجمة للعربية بالكامل، وبعضها إنجليزي.',
    ev: 'HTTP 200 · Free K–12 Curriculum · 2026-12-15'
  },
  {
    id: 'scratch', ar: 'Scratch', en: 'Scratch',
    url: 'https://scratch.mit.edu/', grp: 'coding', types: ['game', 'aids'], stages: ['primary', 'prep'],
    subjects: ['ict'], curric: [],
    lang: 'ar', free: 'free', reg: 'required',
    desc: 'لغة برمجة بالكتل للأطفال، بواجهة عربية ومجتمع مشاريع مفتوح.',
    note: 'الحساب مطلوب لحفظ المشاريع ومشاركتها؛ لا تسمح للطفل بنشر بيانات شخصية في الملف التعريفي.',
    ev: 'HTTP 200 · Scratch · 2026-12-15'
  },
  {
    id: 'tinkercad', ar: 'Tinkercad', en: 'Tinkercad',
    url: 'https://www.tinkercad.com/', grp: 'coding', types: ['aids', 'game'], stages: ['prep', 'secondary'],
    subjects: ['ict', 'science'], curric: [],
    lang: 'en', free: 'free', reg: 'required',
    desc: 'تصميم ثلاثي الأبعاد ودوائر إلكترونية في المتصفح، مناسب لمشاريع التصميم والتكنولوجيا.',
    note: 'الحساب مجاني؛ حساب الطفل يُنشأ بإشراف ولي الأمر.',
    ev: 'HTTP 200 · Tinkercad · 2026-12-15'
  },
  {
    id: 'blocklygames', ar: 'Blockly Games', en: 'Blockly Games',
    url: 'https://blockly.games/', grp: 'coding', types: ['game'], stages: ['primary', 'prep'],
    subjects: ['ict'], curric: [],
    lang: 'ar', free: 'free', reg: 'none',
    desc: 'ألعاب برمجة متدرجة من المتاهة إلى الجمل، بدون حساب وبدون تثبيت.',
    note: 'الواجهة متعددة اللغات وتعمل بالعربية.',
    ev: 'HTTP 200 · Blockly Games · 2026-12-15'
  },
  {
    id: 'duolingo', ar: 'Duolingo', en: 'Duolingo',
    url: 'https://www.duolingo.com/', grp: 'langs', types: ['game', 'drill'], stages: ['primary', 'prep', 'secondary'],
    subjects: ['english', 'french', 'lang2'], curric: [],
    lang: 'ar', free: 'limited', reg: 'required',
    desc: 'تدريب يومي قصير على اللغات بالقراءة والاستماع والنطق، من العربية إلى الإنجليزية أو الفرنسية.',
    note: 'الخطة المجانية بها إعلانات وحدود يومية؛ النسخة الخالية من الإعلانات مدفوعة.',
    ev: 'HTTP 200 · Duolingo · 2026-12-15'
  },
  {
    id: 'teachingenglish', ar: 'TeachingEnglish — المجلس الثقافي البريطاني', en: 'TeachingEnglish (British Council)',
    url: 'https://www.teachingenglish.org.uk/', grp: 'teachers', types: ['aids', 'explain'], stages: ['primary', 'prep', 'secondary'],
    subjects: ['english'], curric: [],
    lang: 'en', free: 'free', reg: 'optional',
    desc: 'خطط دروس وأوراق عمل وأنشطة صفية مجانية لمدرسي الإنجليزية، مع دورات تطوير مهني مجانية.',
    note: 'التسجيل اختياري لتحميل بعض الملفات وحفظ الدورات.',
    ev: 'قراءة صفحة · «Welcome to TeachingEnglish» · 2026-12-15'
  },
  {
    id: 'slidescarnival', ar: 'SlidesCarnival', en: 'SlidesCarnival',
    url: 'https://www.slidescarnival.com/', grp: 'teachers', types: ['aids'], stages: ['primary', 'prep', 'secondary'],
    subjects: [], curric: [],
    lang: 'en', free: 'free', reg: 'none',
    desc: 'قوالب عروض تقديمية مجانية متوافقة مع PowerPoint وGoogle Slides، بترخيص واضح لكل قالب.',
    note: 'بعض القوالب تتطلب ذكر المصدر؛ اقرأ شرط كل قالب قبل النشر.',
    ev: 'HTTP 200 · SlidesCarnival · 2026-12-15'
  },
  {
    id: 'slidesgo', ar: 'Slidesgo', en: 'Slidesgo',
    url: 'https://www.slidesgo.com/', grp: 'teachers', types: ['aids'], stages: ['primary', 'prep', 'secondary'],
    subjects: [], curric: [],
    lang: 'en', free: 'limited', reg: 'optional',
    desc: 'قوالب عروض مجانية لمواضيع تعليمية، مع نسخة مدفوعة للمزايا الإضافية.',
    note: 'القوالب المجانية تتطلب أحيانًا ذكر المصدر، والخطة المميزة مدفوعة.',
    ev: 'HTTP 200 · Slidesgo · 2026-12-15'
  },
];
