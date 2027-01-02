// الموارد — الجزء الثاني: فيديو، رياضيات وعلوم، برمجة، اختبارات
export const RESOURCES_B = [
  {
    id: 'phet', ar: 'PhET — محاكاة علمية', en: 'PhET Interactive Simulations',
    url: 'https://phet.colorado.edu/', grp: 'stem', types: ['game', 'aids', 'explain'], stages: ['primary', 'prep', 'secondary'],
    subjects: ['physics', 'chemistry', 'biology', 'science', 'math'], curric: [],
    lang: 'ar', free: 'free', reg: 'none',
    desc: 'محاكاة تفاعلية للفيزياء والكيمياء والأحياء والرياضيات، تعمل على المتصفح والهاتف، وبالعربية أيضًا.',
    note: 'يمكن تشغيلها بلا تسجيل؛ بعض الأنشطة التعليمية المرافقة بالإنجليزية.',
    ev: 'HTTP 200 · PhET · 2026-12-15'
  },
  {
    id: 'nasa', ar: 'ناسا — مصادر التعلم', en: 'NASA Learning Resources',
    url: 'https://www.nasa.gov/learning-resources/', grp: 'stem', types: ['extra', 'aids', 'video'], stages: ['primary', 'prep', 'secondary'],
    subjects: ['science', 'physics', 'geography'], curric: [],
    lang: 'en', free: 'free', reg: 'none',
    desc: 'أنشطة وصور وفيديوهات ومواد تعليمية مجانية من ناسا في الفضاء وعلوم الأرض.',
    note: 'المحتوى بالإنجليزية ومستوياته متدرجة؛ الأنشطة العملية هي الأنفع منه للفصل.',
    ev: 'HTTP 200 · Learning Resources - NASA · 2026-12-15'
  },
  {
    id: 'teded', ar: 'TED-Ed', en: 'TED-Ed',
    url: 'https://ed.ted.com/', grp: 'video', types: ['video', 'explain'], stages: ['prep', 'secondary'],
    subjects: ['science', 'social', 'history', 'english'], curric: [],
    lang: 'en', free: 'free', reg: 'optional',
    desc: 'دروس مصورة قصيرة مع أسئلة ونقاش مرتبط بكل درس، في العلوم والاجتماعيات والفنون.',
    note: 'الترجمة العربية متاحة لبعض الدروس فقط، والحساب اختياري.',
    ev: 'قراءة صفحة · «Lessons Worth Sharing» · 2026-12-15'
  },
  {
    id: 'sciencebuddies', ar: 'Science Buddies', en: 'Science Buddies',
    url: 'https://www.sciencebuddies.org/', grp: 'stem', types: ['aids', 'extra'], stages: ['primary', 'prep', 'secondary'],
    subjects: ['science', 'physics', 'chemistry', 'biology'], curric: [],
    lang: 'en', free: 'free', reg: 'none',
    desc: 'أفكار تجارب علمية بمستويات صعوبة وخطوات عملية وقوائم أدوات، صالحة لمعرض العلوم المنزلي أو المدرسي.',
    note: 'بعض الأدوات مذكورة بأسماء أمريكية؛ استبدلها ببديل محلي عند التنفيذ.',
    ev: 'قراءة صفحة · Science Fair Project Ideas · 2026-12-15'
  },
  {
    id: 'natgeokids', ar: 'ناشيونال جيوغرافيك كيدز', en: 'National Geographic Kids',
    url: 'https://kids.nationalgeographic.com/', grp: 'reading', types: ['extra', 'video'], stages: ['primary', 'prep'],
    subjects: ['science', 'geography', 'english'], curric: [],
    lang: 'en', free: 'free', reg: 'none',
    desc: 'مقالات مصورة وفيديوهات وألعاب مبسطة عن الحيوان والطبيعة والجغرافيا، مناسبة للابتدائي.',
    note: 'بالإنجليزية وبأسلوب مبسط؛ جيد لتدريب القراءة العلمية.',
    ev: 'HTTP 200 · National Geographic Kids · 2026-12-15'
  },
  {
    id: 'ducksters', ar: 'Ducksters', en: 'Ducksters',
    url: 'https://www.ducksters.com/', grp: 'reading', types: ['explain', 'extra'], stages: ['primary', 'prep'],
    subjects: ['social', 'history', 'geography', 'science'], curric: [],
    lang: 'en', free: 'free', reg: 'none',
    desc: 'مقالات قصيرة مبسطة في التاريخ والجغرافيا والعلوم، مكتوبة لمستوى الابتدائي والإعدادي.',
    note: 'أمثلة تاريخية أمريكية في بعض الصفحات؛ راجعها قبل الاستخدام في المنهج المصري.',
    ev: 'HTTP 200 · Ducksters · 2026-12-15'
  },
  {
    id: 'pbskids', ar: 'PBS KIDS', en: 'PBS KIDS',
    url: 'https://pbskids.org/', grp: 'video', types: ['game', 'video'], stages: ['kg', 'primary'],
    subjects: ['english', 'math', 'cognitive'], curric: [],
    lang: 'en', free: 'free', reg: 'none',
    desc: 'ألعاب وفيديوهات تعليمية للأطفال الصغار في الحروف والأرقام والمهارات، مجانية بلا إعلانات تجارية.',
    note: 'المحتوى إنجليزي، والأنسب منه للحضانة وأول ابتدائي.',
    ev: 'HTTP 200 · PBS KIDS · 2026-12-15'
  },
  {
    id: 'storyline', ar: 'Storyline Online', en: 'Storyline Online',
    url: 'https://storylineonline.net/', grp: 'reading', types: ['video', 'extra'], stages: ['kg', 'primary'],
    subjects: ['english', 'stories'], curric: [],
    lang: 'en', free: 'free', reg: 'none',
    desc: 'قصص أطفال مقروءة بصوت عالٍ مع الصور المتحركة، مناسبة لتأسيس الاستماع للإنجليزية.',
    note: 'القصص إنجليزية ومدتها قصيرة؛ تُستخدم كجرعة استماع يومية.',
    ev: 'HTTP 200 · Storyline Online · 2026-12-15'
  },
  {
    id: 'starfall', ar: 'Starfall', en: 'Starfall',
    url: 'https://www.starfall.com/', grp: 'reading', types: ['game', 'explain'], stages: ['kg', 'primary'],
    subjects: ['english', 'math'], curric: [],
    lang: 'en', free: 'limited', reg: 'none',
    desc: 'تأسيس الحروف والأصوات والقراءة المبكرة بألعاب وأناشيد بسيطة.',
    note: 'جزء مجاني واضح، وباقي المكتبة باشتراك — لا يُقدَّم هنا إلا الجزء المجاني.',
    ev: 'HTTP 200 · Starfall · 2026-12-15'
  },
  {
    id: 'abcya', ar: 'ABCya', en: 'ABCya',
    url: 'https://www.abcya.com/', grp: 'reading', types: ['game'], stages: ['kg', 'primary'],
    subjects: ['english', 'math', 'cognitive'], curric: [],
    lang: 'en', free: 'limited', reg: 'none',
    desc: 'ألعاب تعليمية مرتبة بالصف والمادة في الحروف والأرقام والمنطق.',
    note: 'نسخة مجانية محدودة الألعاب، والكامل باشتراك.',
    ev: 'HTTP 200 · ABCya · 2026-12-15'
  },
  {
    id: 'storyweaver', ar: 'StoryWeaver', en: 'StoryWeaver',
    url: 'https://storyweaver.org.in/', grp: 'reading', types: ['ebook', 'extra'], stages: ['kg', 'primary'],
    subjects: ['english', 'stories', 'arabic'], curric: [],
    lang: 'en', free: 'free', reg: 'optional',
    desc: 'مكتبة قصص أطفال مفتوحة الترخيص بعشرات اللغات، قابلة للقراءة والترجمة والطباعة.',
    note: 'معظم القصص إنجليزية أو هندية؛ الترخيص مفتوح لكن راجع ترخيص كل قصة قبل إعادة النشر.',
    ev: 'HTTP 200 · Storyweaver · 2026-12-15'
  },
  {
    id: 'globalstorybooks', ar: 'Global Storybooks', en: 'Global Storybooks',
    url: 'https://globalstorybooks.net/', grp: 'reading', types: ['ebook'], stages: ['kg', 'primary'],
    subjects: ['arabic', 'stories'], curric: [],
    lang: 'ar', free: 'free', reg: 'none',
    desc: 'بوابة قصص أطفال مفتوحة بلغات كثيرة منها العربية، مع نسخ صوتية في بعض اللغات.',
    note: 'عدد القصص العربية محدود مقارنة بالإنجليزية.',
    ev: 'HTTP 200 · Global Storybooks Portal · 2026-12-15'
  },
  {
    id: 'gutenberg', ar: 'مشروع جوتنبرج', en: 'Project Gutenberg',
    url: 'https://www.gutenberg.org/', grp: 'reading', types: ['ebook', 'extra'], stages: ['secondary'],
    subjects: ['english', 'arabic', 'history', 'philosophy'], curric: [],
    lang: 'en', free: 'free', reg: 'none',
    desc: 'أكثر من 70 ألف كتاب في الملك العام بصيغ نصية وEPUB، للمطالعة والبحث.',
    note: 'أغلب الكتب بالإنجليزية والفرنسية والألمانية؛ الكتب العربية فيه قليلة.',
    ev: 'HTTP 200 · Free eBooks · 2026-12-15'
  },
  {
    id: 'librivox', ar: 'LibriVox', en: 'LibriVox',
    url: 'https://librivox.org/', grp: 'reading', types: ['extra'], stages: ['secondary'],
    subjects: ['english', 'arabic'], curric: [],
    lang: 'en', free: 'free', reg: 'none',
    desc: 'كتب صوتية مجانية من الملك العام يقرأها متطوعون، مفيدة للاستماع والتدريب اللغوي.',
    note: 'جودة القراءة تختلف من كتاب لآخر، والكتب العربية قليلة جدًا.',
    ev: 'HTTP 200 · free public domain audiobooks · 2026-12-15'
  },
  {
    id: 'openlibrary', ar: 'Open Library', en: 'Open Library',
    url: 'https://openlibrary.org/', grp: 'reading', types: ['ebook'], stages: ['secondary'],
    subjects: ['english', 'arabic', 'history'], curric: [],
    lang: 'en', free: 'free', reg: 'required',
    desc: 'فهرس مكتبات ضخم مع إمكانية استعارة نسخ رقمية من كتب محفوظة قانونًا.',
    note: 'الاستعارة تحتاج حسابًا مجانيًا، والكتب المحمية تُعار لمدة محددة — لا تُحمَّل ولا تُنسخ.',
    ev: 'HTTP 200 · Welcome to Open Library · 2026-12-15'
  },
];
