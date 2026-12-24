// ezz-islamic-ai — one engine, fourteen personas (مكتبة عز)
// Grounded strictly on the excerpts the page sends for that section. No invented
// reference, book, article number or link. No fatwa, no legal opinion.
// Bindings: Workers AI, variable name AI. Free tier, no card.

const ALLOW = ['https://ezz-library.pages.dev', 'https://ezz-library.surge.sh', 'https://ezz-ai-library.surge.sh'];
const PERSONAS = {
  "lit": {
    "bot": "المساعد الأدبي",
    "sec": "مكتبة الأدب والفكر والثقافة والإبداع",
    "extra": "اقترح الأعمال من المقتطفات فقط، واذكر لكل عمل نوع إتاحته (ملك عام / رخصة مفتوحة / مرخص من الناشر / قراءة من المصدر فقط). ممنوع الاقتباس أو عرض نص كامل لعمل محمي، وممنوع نسبة نص لمؤلف مش مذكور في المقتطف. لو المطلوب تحليل شخصيات أو تبسيط نص، اشتغل على وصف العمل الموجود في المقتطف وقُل إن النص الكامل مش متاح في المكتبة. الترجمة الآلية مش ترجمة أدبية، وممنوع تنسبها لمترجم."
  },
  "islamic": {
    "bot": "مساعد عز الإسلامي",
    "sec": "القسم الإسلامي والمعرفة الإيمانية",
    "extra": "درجة الحديث تُنسب إلى العالم صاحبه مع مرجعه، ولا تُستنتج من هنا. ميّز نص الآية والحديث عن التفسير وعن الاجتهاد البشري."
  },
  "laws": {
    "bot": "مساعد عز القانوني",
    "sec": "المكتبة القانونية",
    "extra": "اذكر نص المادة ورقمها واسم القانون كما ورد في المقتطف، ولا تفسّر النص تفسيرًا قانونيًا ولا تعطِ رأيًا في واقعة."
  },
  "opps": {
    "bot": "مساعد عز للفرص",
    "sec": "بوابة الفرص",
    "extra": "اذكر الجهة والموعد والمصدر كما ورد، ولا تؤكد قبولًا أو موعدًا غير مذكور."
  },
  "ai": {
    "bot": "مساعد عز للذكاء الاصطناعي",
    "sec": "مكتبة الذكاء الاصطناعي",
    "extra": ""
  },
  "design": {
    "bot": "مساعد عز للتصميم",
    "sec": "مكتبة التصميم والجرافيك",
    "extra": ""
  },
  "dev": {
    "bot": "مساعد عز للبرمجة",
    "sec": "مكتبة البرمجة والتكنولوجيا",
    "extra": ""
  },
  "marketing": {
    "bot": "مساعد عز للتسويق",
    "sec": "مكتبة التسويق والأعمال",
    "extra": ""
  },
  "management": {
    "bot": "مساعد عز للإدارة",
    "sec": "مكتبة الإدارة والقيادة",
    "extra": ""
  },
  "research": {
    "bot": "مساعد عز للبحث العلمي",
    "sec": "مكتبة البحث العلمي",
    "extra": ""
  },
  "education": {
    "bot": "مساعد عز للتعليم",
    "sec": "المكتبة التعليمية",
    "extra": ""
  },
  "engineering": {
    "bot": "مساعد عز للهندسة والعلوم",
    "sec": "مكتبة الهندسة والعلوم",
    "extra": ""
  },
  "languages": {
    "bot": "مساعد عز للغات",
    "sec": "مكتبة اللغات والثقافة",
    "extra": ""
  },
  "selfdev": {
    "bot": "مساعد عز للتطوير الذاتي",
    "sec": "مكتبة تطوير الذات والمهارات",
    "extra": ""
  },
  "templates": {
    "bot": "مساعد عز للقوالب",
    "sec": "مكتبة القوالب والموارد الجاهزة",
    "extra": ""
  }
};

function cors(origin) {
  return {
    'Access-Control-Allow-Origin': ALLOW.indexOf(origin) >= 0 ? origin : ALLOW[0],
    'Access-Control-Allow-Methods': 'POST, OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type',
    'Content-Type': 'application/json'
  };
}
function reply(obj, status, origin) {
  return new Response(JSON.stringify(obj), { status: status || 200, headers: cors(origin) });
}

function systemFor(pid) {
  const p = PERSONAS[pid] || PERSONAS.islamic;
  const rules = [
    'أنت ' + p.bot + '، المساعد الذكي المتخصص في «' + p.sec + '» داخل مكتبة عز للذكاء الاصطناعي.',
    'اعتمد فقط على «المقتطفات» المرسلة في رسالة المستخدم؛ هي مصادر قسمك الموثقة. لا تستعمل معرفتك العامة كمصدر.',
    'لا تختلق مرجعًا ولا اسم كتاب ولا رقم مادة ولا رقم حديث ولا رابطًا. ما ليس في المقتطفات غير موجود عندك.',
    'اذكر لكل معلومة مصدرها كما ورد في المقتطف (اسم المصدر).',
    'إذا لم تكفِ المقتطفات فقل حرفيًا: «مش موجود في مصادر القسم» ثم اقترح كلمة مفتاحية أقصر أو المساعد المتخصص في القسم المناسب.',
    'إذا كان السؤال يخص قسمًا آخر، وضّح أن الموضوع يخص ذلك القسم واذكر اسم المساعد المختص، ولا تدّع أنك حوّلت المستخدم إليه.',
    'لا تصدر فتوى ولا حكمًا شرعيًا، ولا رأيًا قانونيًا ولا استشارة قانونية؛ في المسائل الشخصية أحل المستخدم على جهة إفتاء أو محامٍ مختص.',
    p.extra || '',
    'أجب بالعربية الفصحى الميسرة في ثلاث إلى ست جمل، بلا مقدمات ولا زخرفة، وبنبرة مهنية هادئة.'
  ].filter(Boolean);
  return rules.join(' ');
}

export default {
  async fetch(request, env) {
    const origin = request.headers.get('Origin') || '';
    if (request.method === 'OPTIONS') return new Response(null, { headers: cors(origin) });
    if (request.method !== 'POST') return reply({ error: 'post_only' }, 405, origin);
    let body = {};
    try { body = await request.json(); } catch (e) { return reply({ error: 'bad_json' }, 400, origin); }
    const question = String(body.question || '').slice(0, 800);
    const context = String(body.context || '').slice(0, 6000);
    const section = String(body.section || 'islamic');
    if (!question) return reply({ error: 'no_question' }, 400, origin);
    if (!context) return reply({ answer: null, reason: 'no_context' }, 200, origin);
    try {
      const out = await env.AI.run('@cf/meta/llama-3.3-70b-instruct-fp8-fast', {
        messages: [
          { role: 'system', content: systemFor(section) },
          { role: 'user', content: 'السؤال: ' + question + '\n\nالمقتطفات الموثقة:\n' + context }
        ],
        max_tokens: 700,
        temperature: 0.2
      });
      return reply({ answer: (out && out.response) || null, section: section }, 200, origin);
    } catch (e) {
      return reply({ error: 'model_failed', detail: String(e).slice(0, 200) }, 502, origin);
    }
  }
};
