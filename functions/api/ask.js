// Same-origin proxy for the library's AI assistants.
// The assistant pages POST {question, context, section} here; this function
// forwards the request to the Workers AI endpoint server-side, so no worker
// hostname appears in any published page.
const UPSTREAM = 'https://ezz-islamic-ask.dmohamedomar7.workers.dev/';

// النطاقات المسموح لها تستخدم البروكسي. أي Origin/Referer تاني → 403.
const ALLOWED_HOSTS = ['ezz-library.pages.dev'];

// حد صلب لحجم الجسم (4 كيلوبايت) — قبل القراءة وقبل التمرير.
const MAX_BODY = 4096;

// حد بسيط لكل IP داخل نفس النسخة (isolate). مش حد صلب على مستوى الحساب،
// لكنه بيرفع كلفة أي سكريبت استنزاف بشكل حقيقي.
const WINDOW_MS = 60000;
const MAX_PER_WINDOW = 10;
const hits = new Map();

function json(obj, status) {
  return new Response(JSON.stringify(obj), {
    status,
    headers: { 'Content-Type': 'application/json; charset=utf-8' }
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
    } catch (e) { /* قيمة مش URL — نتجاهلها */ }
  }
  return '';
}

function originAllowed(request) {
  const host = hostOf(request);
  if (!host) return false; // من غير Origin ولا Referer = طلب من سكريبت، مش من صفحتنا
  return ALLOWED_HOSTS.includes(host);
}

function rateAllowed(ip) {
  const now = Date.now();
  const rec = hits.get(ip);
  if (!rec || now - rec.t > WINDOW_MS) {
    hits.set(ip, { n: 1, t: now });
    if (hits.size > 5000) {
      for (const [k, v] of hits) if (now - v.t > WINDOW_MS) hits.delete(k);
    }
    return true;
  }
  rec.n += 1;
  return rec.n <= MAX_PER_WINDOW;
}

export async function onRequestPost({ request, env }) {
  if (!originAllowed(request)) {
    return json({ error: 'origin_not_allowed' }, 403);
  }

  const ip = request.headers.get('CF-Connecting-IP') || 'unknown';
  if (!rateAllowed(ip)) {
    return json({ error: 'rate_limited', limit: MAX_PER_WINDOW, window_seconds: 60 }, 429);
  }

  const declared = parseInt(request.headers.get('content-length') || '0', 10);
  if (declared > MAX_BODY) {
    return json({ error: 'body_too_large', limit: MAX_BODY }, 413);
  }

  let body;
  try {
    body = await request.text();
  } catch (e) {
    return json({ error: 'bad_body' }, 400);
  }
  if (body.length > MAX_BODY) {
    return json({ error: 'body_too_large', limit: MAX_BODY }, 413);
  }

  const headers = { 'Content-Type': 'application/json' };
  // لو السر متسجّل كمتغيّر بيئة على مشروع Pages، بيتبعت للأب. الصفحة نفسها
  // مابتشوفهوش أبدًا — الكود ده بيتنفّذ على السيرفر بس.
  if (env && env.PROXY_SECRET) headers['X-Proxy-Secret'] = env.PROXY_SECRET;

  try {
    const r = await fetch(UPSTREAM, { method: 'POST', headers, body });
    const text = await r.text();
    return new Response(text, {
      status: r.status,
      headers: { 'Content-Type': 'application/json; charset=utf-8' }
    });
  } catch (e) {
    return json({ error: 'upstream_failed' }, 502);
  }
}

export async function onRequestGet() {
  return json({ error: 'post_only' }, 405);
}
