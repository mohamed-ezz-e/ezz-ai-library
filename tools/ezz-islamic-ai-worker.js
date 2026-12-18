// ezz-islamic-ai — Cloudflare Worker for «المساعد الإسلامي الذكي»
// Grounded only on the excerpts the site sends; no invented verse, hadith or reference.
// Bindings: Workers AI, variable name AI. Free tier, no card.

const ALLOW = ['https://mohamed-ezz-e.github.io', 'https://ezz-ai-library.surge.sh', 'https://ezz-ai-library.netlify.app'];
const SYS = 'أنت مساعد معرفي إسلامي داخل «مكتبة عز»، تلتزم بالأمانة العلمية. اعتمد فقط على المقتطفات المرفقة في رسالة المستخدم. '
  + 'لا تضف آية ولا حديثًا ولا كتابًا ولا مرجعًا غير موجود في المقتطفات، ولا تنسب قولًا إلى عالم لم يرد فيها. '
  + 'لكل معلومة تذكرها، اذكر مصدرها من المقتطفات (اسم المصدر كما ورد). ميّز نص الآية أو الحديث عن التفسير وعن الاجتهاد البشري. '
  + 'لا تصدر فتوى ولا حكمًا شرعيًا على شخص أو واقعة، ولا تجزم في الغيب. إذا لم تكفِ المقتطفات للإجابة فقل بوضوح: '
  + '«المصادر المتاحة عندي لا تكفي للإجابة عن هذا السؤال» ثم اقترح إعادة الصياغة أو الرجوع إلى جهة إفتاء. '
  + 'أجب بالعربية الفصحى الميسرة في ثلاث إلى ست جمل، بلا مقدمات ولا زخرفة.';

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

export default {
  async fetch(request, env) {
    const origin = request.headers.get('Origin') || '';
    if (request.method === 'OPTIONS') return new Response(null, { headers: cors(origin) });
    if (request.method !== 'POST') return reply({ error: 'post_only' }, 405, origin);
    let body = {};
    try { body = await request.json(); } catch (e) { return reply({ error: 'bad_json' }, 400, origin); }
    const question = String(body.question || '').slice(0, 800);
    const context = String(body.context || '').slice(0, 6000);
    if (!question) return reply({ error: 'no_question' }, 400, origin);
    if (!context) return reply({ answer: null, reason: 'no_context' }, 200, origin);
    try {
      const out = await env.AI.run('@cf/meta/llama-3.3-70b-instruct-fp8-fast', {
        messages: [
          { role: 'system', content: SYS },
          { role: 'user', content: 'السؤال: ' + question + '\n\nالمقتطفات الموثقة:\n' + context }
        ],
        max_tokens: 700,
        temperature: 0.2
      });
      return reply({ answer: (out && out.response) || null }, 200, origin);
    } catch (e) {
      return reply({ error: 'model_failed', detail: String(e).slice(0, 200) }, 502, origin);
    }
  }
};
