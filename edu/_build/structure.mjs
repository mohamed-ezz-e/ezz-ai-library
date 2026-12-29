// بنية القسم التعليمي — الهيكل الكامل
export const SITE = {
  ar: 'مكتبة عز التعليمية الذكية',
  en: 'Ezz Smart Educational Library',
  taglineAr: 'رحلتك إلى التفوق تبدأ من هنا.. كل ما تحتاجه للتعلم في مكان واحد',
  taglineEn: 'Your road to excellence starts here',
  sloganAr: 'من الحضانة إلى الجامعة.. المعرفة طريق التفوق',
  sloganEn: 'From kindergarten to university — knowledge is the road to excellence',
  mainSite: 'https://ezz-library.pages.dev/',
  verified: '2026-12-15',
};

export const STAGES = [
  { id: 'kg', ar: 'مرحلة الحضانة', en: 'Kindergarten', icon: 'blocks',
    desc: 'من KG1 إلى KG2 ومراحل التهيئة: الأساسيات في العربية والإنجليزية والحساب، والمهارات المعرفية والحركية، والقصص والألعاب وأوراق العمل.' },
  { id: 'primary', ar: 'المرحلة الابتدائية', en: 'Primary', icon: 'pencil',
    desc: 'ست صفوف مستقلة من الأول إلى السادس، ولكل صف كتب ومناهج وشرح وملخصات وتدريبات وامتحانات ووسائل تعليمية.' },
  { id: 'prep', ar: 'المرحلة الإعدادية', en: 'Preparatory', icon: 'flask',
    desc: 'ثلاثة صفوف، ولكل صف تصنيف مستقل لكل مادة حسب المنهج المعتمد: عربي، إنجليزي، رياضيات، علوم، دراسات، دين، حاسب، ولغات إضافية.' },
  { id: 'secondary', ar: 'المرحلة الثانوية', en: 'Secondary', icon: 'cap',
    desc: 'الأول والثاني والثالث الثانوي، ولكل صف صفحة مستقلة وصفحات منفصلة للمواد، مع مساحة مخصصة للاستعداد للامتحان وخطط الدراسة.' },
];

export const GRADES = {
  kg: [
    { id: 'kg1', ar: 'KG1', en: 'KG1' },
    { id: 'kg2', ar: 'KG2', en: 'KG2' },
    { id: 'prep-level', ar: 'مراحل التهيئة', en: 'Readiness levels' },
  ],
  primary: [
    { id: 'p1', ar: 'الصف الأول الابتدائي', en: 'Grade 1' },
    { id: 'p2', ar: 'الصف الثاني الابتدائي', en: 'Grade 2' },
    { id: 'p3', ar: 'الصف الثالث الابتدائي', en: 'Grade 3' },
    { id: 'p4', ar: 'الصف الرابع الابتدائي', en: 'Grade 4' },
    { id: 'p5', ar: 'الصف الخامس الابتدائي', en: 'Grade 5' },
    { id: 'p6', ar: 'الصف السادس الابتدائي', en: 'Grade 6' },
  ],
  prep: [
    { id: 'pr1', ar: 'الصف الأول الإعدادي', en: 'Preparatory 1' },
    { id: 'pr2', ar: 'الصف الثاني الإعدادي', en: 'Preparatory 2' },
    { id: 'pr3', ar: 'الصف الثالث الإعدادي', en: 'Preparatory 3' },
  ],
  secondary: [
    { id: 's1', ar: 'الصف الأول الثانوي', en: 'Secondary 1' },
    { id: 's2', ar: 'الصف الثاني الثانوي', en: 'Secondary 2' },
    { id: 's3', ar: 'الصف الثالث الثانوي', en: 'Secondary 3' },
  ],
};

// subjects: id, ar, en
const S = (id, ar, en) => ({ id, ar, en });
export const SUBJECTS = {
  kg: [
    S('arabic', 'اللغة العربية', 'Arabic'), S('english', 'اللغة الإنجليزية', 'English'),
    S('math', 'الحساب والأرقام', 'Math'), S('cognitive', 'المهارات المعرفية', 'Cognitive skills'),
    S('motor', 'المهارات الحركية', 'Motor skills'), S('stories', 'القصص المصورة', 'Picture stories'),
    S('songs', 'الأغاني التعليمية المسموحة', 'Songs'), S('games', 'الألعاب التفاعلية', 'Interactive games'),
    S('worksheets', 'أوراق العمل المطبوعة', 'Worksheets'), S('coloring', 'التلوين والرسم', 'Colouring & drawing'),
  ],
  primary: [
    S('arabic', 'اللغة العربية', 'Arabic'), S('english', 'اللغة الإنجليزية', 'English'),
    S('math', 'الرياضيات', 'Mathematics'), S('science', 'العلوم', 'Science'),
    S('social', 'الدراسات الاجتماعية', 'Social studies'), S('religion', 'التربية الدينية', 'Religious education'),
    S('ict', 'تكنولوجيا المعلومات', 'ICT'), S('french', 'اللغة الفرنسية', 'French'),
    S('skills', 'المهارات الحياتية', 'Life skills'),
  ],
  prep: [
    S('arabic', 'اللغة العربية', 'Arabic'), S('english', 'اللغة الإنجليزية', 'English'),
    S('math', 'الرياضيات', 'Mathematics'), S('science', 'العلوم', 'Science'),
    S('social', 'الدراسات الاجتماعية', 'Social studies'), S('religion', 'التربية الدينية', 'Religious education'),
    S('ict', 'تكنولوجيا المعلومات', 'ICT'), S('french', 'اللغة الفرنسية', 'French'),
  ],
  secondary: [
    S('arabic', 'اللغة العربية', 'Arabic'), S('english', 'اللغة الإنجليزية', 'English'),
    S('math', 'الرياضيات', 'Mathematics'), S('physics', 'الفيزياء', 'Physics'),
    S('chemistry', 'الكيمياء', 'Chemistry'), S('biology', 'الأحياء', 'Biology'),
    S('science', 'العلوم المتكاملة', 'Integrated science'), S('social', 'الدراسات الاجتماعية', 'Social studies'),
    S('history', 'التاريخ', 'History'), S('geography', 'الجغرافيا', 'Geography'),
    S('philosophy', 'الفلسفة والمنطق', 'Philosophy & logic'), S('psychology', 'علم النفس', 'Psychology'),
    S('religion', 'التربية الدينية', 'Religious education'), S('lang2', 'اللغة الثانية', 'Second language'),
    S('geology', 'الجيولوجيا', 'Geology'), S('statistics', 'الإحصاء', 'Statistics'),
  ],
};

// أنواع المحتوى داخل صفحة المادة
export const CONTENT_TYPES = [
  { id: 'book', ar: 'الكتاب المدرسي', en: 'Textbook', note: 'نسخة رسمية أو رابط رسمي للناشر' },
  { id: 'ebook', ar: 'كتاب إلكتروني', en: 'E-book', note: 'إصدار إلكتروني متاح قانونًا' },
  { id: 'explain', ar: 'شرح درس بدرس', en: 'Lesson-by-lesson explanation', note: 'شرح مرتب على وحدات المنهج' },
  { id: 'video', ar: 'فيديو تعليمي', en: 'Video', note: 'قناة أو منصة فيديو مجانية' },
  { id: 'summary', ar: 'ملخصات ومراجعة', en: 'Summaries & revision', note: 'ملخصات الوحدات والمراجعة النهائية' },
  { id: 'notes', ar: 'مذكرات', en: 'Notes', note: 'مذكرات مسموح بنشرها أو روابطها' },
  { id: 'drill', ar: 'تدريبات', en: 'Drills', note: 'تدريبات متنوعة بمستويات متدرجة' },
  { id: 'exam', ar: 'امتحانات', en: 'Exams', note: 'امتحانات شهرية وترم ونهاية العام' },
  { id: 'answers', ar: 'نماذج إجابات', en: 'Model answers', note: 'إجابات نموذجية وحلول خطوة بخطوة' },
  { id: 'aids', ar: 'وسائل تعليمية', en: 'Teaching aids', note: 'بطاقات ومطبوعات ووسائل للفصل' },
  { id: 'game', ar: 'ألعاب تعليمية', en: 'Games', note: 'ألعاب وتطبيقات تفاعلية' },
  { id: 'extra', ar: 'مصادر إضافية', en: 'Extra sources', note: 'مراجع وموسوعات ومكتبات مفتوحة' },
];

export const CURRICULA = [
  { id: 'gov-ar', ar: 'حكومي عربي', en: 'Government — Arabic', group: 'egypt', authority: 'وزارة التربية والتعليم المصرية', country: 'مصر', lang: 'العربية', stages: 'kg,primary,prep,secondary', note: 'المنهج الوطني المصري باللغة العربية. الكتب والمواد تتغير بقرارات الوزارة، ولذلك يُراجع هذا القسم كل فصل دراسي.' },
  { id: 'official-lang', ar: 'مدارس اللغات الرسمية', en: 'Official language schools', group: 'egypt', authority: 'وزارة التربية والتعليم المصرية', country: 'مصر', lang: 'العربية + الإنجليزية', stages: 'primary,prep,secondary', note: 'مناهج الوزارة نفسها مع تدريس العلوم والرياضيات بالإنجليزية في الغالب. لا تفترض تطابق ترتيب الدروس مع المدارس الحكومية.' },
  { id: 'official-distinguished', ar: 'المدارس الرسمية المتميزة للغات', en: 'Official distinguished language schools', group: 'egypt', authority: 'وزارة التربية والتعليم المصرية', country: 'مصر', lang: 'العربية + الإنجليزية', stages: 'primary,prep,secondary', note: 'مدارس حكومية بمستوى لغوي أعلى ومحتوى إثرائي إضافي. تحتاج كتبها الخاصة، ولا يصح خلطها بكتب المدارس الحكومية.' },
  { id: 'private-ar', ar: 'خاص عربي', en: 'Private — Arabic', group: 'egypt', authority: 'مدارس خاصة معتمدة من الوزارة', country: 'مصر', lang: 'العربية', stages: 'kg,primary,prep,secondary', note: 'مناهج الوزارة في الأغلب مع إضافات من المدرسة. الكتب تختلف من مدرسة لأخرى، فراجع قائمة كتب المدرسة قبل استخدام أي مصدر.' },
  { id: 'private-en', ar: 'خاص إنجليزي', en: 'Private — English', group: 'egypt', authority: 'مدارس خاصة معتمدة من الوزارة', country: 'مصر', lang: 'الإنجليزية', stages: 'kg,primary,prep,secondary', note: 'تدريس بالإنجليزية مع مناهج دولية أو وطنية مترجمة. تحتاج تحديد النظام المتبع في المدرسة أولًا.' },
  { id: 'private-fr', ar: 'خاص فرنسي أو لغات أخرى', en: 'Private — French / other languages', group: 'egypt', authority: 'مدارس خاصة معتمدة', country: 'مصر', lang: 'الفرنسية أو غيرها', stages: 'kg,primary,prep,secondary', note: 'مدارس اللغات الفرنسية والألمانية وغيرها داخل مصر. لكل مدرسة كتبها، وبعضها يتبع مناهج أجنبية كاملة.' },
  { id: 'intl-british', ar: 'بريطاني', en: 'British curriculum', group: 'intl', authority: 'Cambridge Assessment International Education / Pearson Edexcel', country: 'المملكة المتحدة', lang: 'الإنجليزية', stages: 'kg,primary,prep,secondary', note: 'منهج وطني إنجليزي بمراحل Key Stage وIGCSE وA Level. الجهة المانحة تحدد الكتب والامتحانات، وتتغير المواصفات دوريًا.' },
  { id: 'intl-american', ar: 'أمريكي', en: 'American curriculum', group: 'intl', authority: 'معايير ولاية أو منظمة (Common Core في الرياضيات والقراءة غالبًا)', country: 'الولايات المتحدة', lang: 'الإنجليزية', stages: 'kg,primary,prep,secondary', note: 'لا يوجد منهج أمريكي واحد؛ المدارس تتبع ولاية أو منظمة. راجع خطة المدرسة قبل أي مصدر، وامتحانات SAT/AP لها مصادرها الخاصة.' },
  { id: 'intl-ib', ar: 'البكالوريا الدولية IB', en: 'International Baccalaureate', group: 'intl', authority: 'International Baccalaureate Organization (IBO)', country: 'سويسرا', lang: 'الإنجليزية أو الفرنسية', stages: 'primary,prep,secondary', note: 'برامج PYP وMYP وDP. لا كتب مقررة واحدة، بل وحدات تحقيق، فالموارد هنا مساندة لا بديلة عن خطة المدرسة.' },
  { id: 'intl-french', ar: 'فرنسي', en: 'French curriculum', group: 'intl', authority: 'AEFE / Ministère de l\'Éducation nationale', country: 'فرنسا', lang: 'الفرنسية', stages: 'kg,primary,prep,secondary', note: 'منهج فرنسي بمراحل maternelle وélémentaire وcollège وlycée، وينتهي بامتحان البكالوريا الفرنسية.' },
  { id: 'intl-german', ar: 'ألماني', en: 'German curriculum', group: 'intl', authority: 'Kultusministerkonferenz / DSD', country: 'ألمانيا', lang: 'الألمانية', stages: 'kg,primary,prep,secondary', note: 'منهج ألماني أو مدارس DSD. اللغة هي العائق الأول، فالمصادر المجانية بالألمانية قليلة مقارنة بالإنجليزية.' },
  { id: 'intl-other', ar: 'مناهج دولية أخرى', en: 'Other international curricula', group: 'intl', authority: 'جهات مانحة مختلفة', country: 'متعدد', lang: 'متعدد', stages: 'kg,primary,prep,secondary', note: 'مكان مخصص لإضافة أي منهج جديد دون تغيير بنية الموقع: كندي، أسترالي، سعودي، إماراتي، أو غيرها.' },
];

export const LIBRARIES = [
  { id: 'kg', ar: 'مكتبة الحضانة', en: 'Kindergarten library', href: 'kg/', icon: 'blocks',
    desc: 'KG1 وKG2 ومراحل التهيئة: حروف وأرقام، مهارات، قصص، ألعاب، أوراق عمل، وأنشطة للمعلم والأسرة.' },
  { id: 'primary', ar: 'مكتبة الابتدائي', en: 'Primary library', href: 'primary/', icon: 'pencil',
    desc: 'ستة صفوف مستقلة، ولكل صف كتب وشرح وملخصات وتدريبات وامتحانات ووسائل تعليمية.' },
  { id: 'prep', ar: 'مكتبة الإعدادي', en: 'Preparatory library', href: 'prep/', icon: 'flask',
    desc: 'ثلاثة صفوف، ولكل مادة تصنيف مستقل حسب المنهج المعتمد مع تدريبات وامتحانات ونماذج إجابات.' },
  { id: 'secondary', ar: 'مكتبة الثانوي', en: 'Secondary library', href: 'secondary/', icon: 'cap',
    desc: 'أول وثاني وثالث ثانوي، بصفحات منفصلة للمواد ومساحة للاستعداد للامتحان وخطط الدراسة.' },
  { id: 'curricula', ar: 'أنواع المدارس والمناهج', en: 'School types & curricula', href: 'curricula/', icon: 'globe',
    desc: 'حكومي ولغات ورسمي متميز وخاص، ودولي بريطاني وأمريكي وIB وفرنسي وألماني. لكل منهج صفحة مستقلة.' },
  { id: 'teachers', ar: 'المعلمون والوسائل التعليمية', en: 'Teachers & teaching aids', href: 'teachers/', icon: 'board',
    desc: 'تحضير الدروس، توزيع المنهج، عروض، أوراق عمل، استراتيجيات تعلم نشط، نماذج تقييم، وأدوات مساعدة.' },
  { id: 'parents', ar: 'أولياء الأمور والمتابعة', en: 'Parents & follow-up', href: 'parents/', icon: 'home',
    desc: 'متابعة التقدم، جداول المراجعة، صعوبات التعلم، التركيز، أنشطة منزلية، نماذج متابعة، وأمان الإنترنت.' },
];

export const PLATFORM_GROUPS = [
  { id: 'egypt', ar: 'مصادر مصرية رسمية', en: 'Egyptian official sources' },
  { id: 'arabic', ar: 'منصات عربية مجانية', en: 'Free Arabic platforms' },
  { id: 'open', ar: 'مناهج وكتب مفتوحة', en: 'Open curricula & textbooks' },
  { id: 'video', ar: 'فيديو وشرح', en: 'Video & explanation' },
  { id: 'stem', ar: 'رياضيات وعلوم', en: 'Maths & science' },
  { id: 'coding', ar: 'برمجة للأطفال', en: 'Coding for children' },
  { id: 'tests', ar: 'اختبارات وتدريبات', en: 'Tests & drills' },
  { id: 'reading', ar: 'قراءة ومكتبات رقمية', en: 'Reading & digital libraries' },
  { id: 'langs', ar: 'لغات', en: 'Languages' },
  { id: 'teachers', ar: 'أدوات المعلم', en: 'Teacher tools' },
];
