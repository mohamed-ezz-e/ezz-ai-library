// ⚠️ غير مختبر وغير منشور.
// الكود ده نسخة جديدة مكتوبة في الريبو عشان كود البوت يبقى تحت إدارتنا.
// مااتنشرش على أي اسم، ومااتوصلش بأي pipeline أو workflow أو صفحة.
// تشغيله واختباره محتاجين صلاحية Workers على حساب Cloudflare (التوكن الحالي
// بيرجّع 403 No access to the specified resource على Workers).
//
// العقد مع الواجهة: POST {question, context, section} → {answer, section} أو {answer:null, reason}

const MODEL = '@cf/meta/llama-3.1-8b-instruct';

const SYSTEM = `أنت مساعد مكتبة عز. بتجاوب بالعربية الفصحى المبسطة فقط.
قواعد ملزمة:
1) جاوب من "المصادر" اللي هتوصلك بس. ممنوع تخترع معلومة أو مرجع أو رقم مادة.
2) لو المصادر مش كفاية قول بالحرف: "مش موجود في مصادر القسم".
3) اكتب بالعربية فقط. ممنوع أي كلمة أو حرف من أي لغة تانية، وممنوع أي رمز غريب.
4) جاوب في ٣ جمل كحد أقصى، واذكر اسم المصدر اللي اعتمدت عليه.
5) متديش رأي قانوني ولا فتوى؛ اعرض النص والمصدر بس.`;

function json(obj, status = 200) {
  return new Response(JSON.stringify(obj), {
    status,
    headers: { 'Content-Type': 'application/json; charset=utf-8' }
  });
}

export function hasForeignScript(text) {
  for (const ch of String(text || '')) {
    const c = ch.codePointAt(0);
    if (c < 128) continue;
    if (c >= 0x0600 && c <= 0x06ff) continue;
    if (c >= 0x0750 && c <= 0x077f) continue;
    if (c >= 0xfb50 && c <= 0xfdff) continue;
    if (c >= 0xfe70 && c <= 0xfeff) continue;
    return true;
  }
  return false;
}

async function answer(env, question, context, temperature) {
  const messages = [
    { role: 'system', content: SYSTEM },
    { role: 'user', content: `المصادر:\n${context}\n\nالسؤال: ${question}` }
  ];
  const out = await env.AI.run(MODEL, { messages, max_tokens: 400, temperature });
  const text = typeof out === 'string' ? out : (out && (out.response || out.result || '')) || '';
  return String(text).trim();
}

export default {
  async fetch(request, env) {
    if (request.method !== 'POST') return json({ error: 'post_only' }, 405);
    let body;
    try { body = await request.json(); } catch { return json({ error: 'bad_body' }, 400); }
    const question = String(body.question || '').trim();
    const context = String(body.context || '').trim();
    const section = String(body.section || '').trim();
    if (!question) return json({ error: 'no_question' }, 400);
    if (!context) return json({ answer: null, reason: 'no_context' });

    let text = '';
    for (const temperature of [0.2, 0.0]) {
      try {
        text = await answer(env, question, context, temperature);
      } catch (e) {
        return json({ answer: null, reason: 'upstream_failed' }, 502);
      }
      if (text && !hasForeignScript(text)) return json({ answer: text, section });
    }
    return json({ answer: null, reason: 'foreign_script' });
  }
};
