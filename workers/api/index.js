// وركر مستقل لـ/api/ask — بديل Pages Functions اللي مش بتتنفّذ على المشروع ده.
//
// ليه (١ يناير ٢٠٢٧): الـFunctions bundle بيترفع ويترجم بنجاح (مقروء من مخرجات
// wrangler) وبرضه GET /api/ask بيرد صفحة ٤٠٤ ستاتيك، حتى لدالة جديدة تمامًا
// (/api/ping). يعني التنفيذ نفسه مش متوصّل بالنشرة. قرار main: راوتر مستقل
// بدل ما نفضل نحفر في plumbing مش بتاعنا.
//
// الوركر بيعمل نفس اللي كان الـFunction بيعمله: فحص Origin، حد حجم، وتمرير
// للـupstream من غير ما الـhostname يظهر في أي صفحة منشورة.
const UPSTREAM = 'https://ezz-islamic-ask.dmohamedomar7.workers.dev/';
const ALLOWED_HOSTS = ['ezz-library.pages.dev'];
const MAX_BODY = 4096;

function cors(origin) {
  const allow = ALLOWED_HOSTS.includes(origin) ? origin : ALLOWED_HOSTS[0];
  return {
    'Access-Control-Allow-Origin': allow,
    'Access-Control-Allow-Methods': 'POST, GET, OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type',
    'Access-Control-Max-Age': '86400',
    Vary: 'Origin',
  };
}

function json(obj, status, origin) {
  return new Response(JSON.stringify(obj), {
    status,
    headers: Object.assign({
      'Content-Type': 'application/json; charset=utf-8',
      'Cache-Control': 'no-store',
    }, cors(origin)),
  });
}

function hostOf(request) {
  const origin = request.headers.get('Origin') || '';
  const referer = request.headers.get('Referer') || '';
  for (const raw of [origin, referer]) {
    if (!raw) continue;
    try {
      const h = new URL(raw).host.toLowerCase();
      if (h) return h;
    } catch (e) { /* مش URL */ }
  }
  return '';
}

async function handleAsk(request, env) {
  const origin = request.headers.get('Origin') || '';
  if (!ALLOWED_HOSTS.includes(hostOf(request))) {
    return json({ error: 'origin_not_allowed' }, 403, origin);
  }
  const declared = parseInt(request.headers.get('content-length') || '0', 10);
  if (declared > MAX_BODY) return json({ error: 'body_too_large', limit: MAX_BODY }, 413, origin);
  let body;
  try { body = await request.text(); } catch (e) { return json({ error: 'bad_body' }, 400, origin); }
  if (body.length > MAX_BODY) return json({ error: 'body_too_large', limit: MAX_BODY }, 413, origin);

  const headers = { 'Content-Type': 'application/json' };
  if (env && env.PROXY_SECRET) headers['X-Proxy-Secret'] = env.PROXY_SECRET;
  try {
    const r = await fetch(UPSTREAM, { method: 'POST', headers, body });
    const text = await r.text();
    return new Response(text, {
      status: r.status,
      headers: Object.assign({ 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' }, cors(origin)),
    });
  } catch (e) {
    return json({ error: 'upstream_failed' }, 502, origin);
  }
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const origin = request.headers.get('Origin') || '';

    if (request.method === 'OPTIONS') {
      return new Response(null, { status: 204, headers: cors(origin) });
    }
    if (url.pathname === '/ask' || url.pathname === '/') {
      if (request.method !== 'POST') return json({ error: 'post_only' }, 405, origin);
      return handleAsk(request, env);
    }
    return json({ error: 'not_found' }, 404, origin);
  },
};
