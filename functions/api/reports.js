// قراءة البلاغات لصفحة الإدارة — محمية بتوكن في متغير بيئة (ADMIN_TOKEN).
// من غير التوكن: 403. مفيش أي بلاغ بيطلع للعامة من هنا.
function json(obj, status) {
  return new Response(JSON.stringify(obj), {
    status,
    headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' }
  });
}

export async function onRequestGet({ request, env }) {
  const token = env.ADMIN_TOKEN;
  if (!token) return json({ error: 'not_configured' }, 503);
  const given = request.headers.get('x-admin-token') || new URL(request.url).searchParams.get('token') || '';
  if (given !== token) return json({ error: 'forbidden' }, 403);
  const kv = env.REPORTS_KV;
  if (!kv) return json({ error: 'no_storage' }, 503);

  const out = [];
  let cursor;
  for (let i = 0; i < 10; i++) {
    const page = await kv.list({ prefix: 'report:', cursor });
    for (const k of page.keys) {
      const v = await kv.get(k.name);
      if (v) { try { out.push(JSON.parse(v)); } catch (e) {} }
    }
    if (page.list_complete) break;
    cursor = page.cursor;
  }
  out.sort((a, b) => (b.ts || '').localeCompare(a.ts || ''));
  return json({ count: out.length, reports: out.slice(0, 500) }, 200);
}
