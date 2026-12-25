// First-party visit counter. Replaces the external abacus service.
//
// The pages call GET /api/hit?k=total, /api/hit?k=dYYYY-MM-DD and
// /api/hit?k=p-<page>. Nothing but that key is sent: no cookies, no visitor id,
// no IP stored. The value lives in the COUNTER KV namespace bound to this Pages
// project, so the number stays ours.
//
// If the binding is missing the function answers 503 instead of pretending to
// count, so a broken binding shows up instead of silently losing visits.

function json(obj, status) {
  return new Response(JSON.stringify(obj), {
    status,
    headers: {
      'Content-Type': 'application/json; charset=utf-8',
      'Cache-Control': 'no-store'
    }
  });
}

const KEY = /^(total|d\d{4}-\d{2}-\d{2}|p-[a-z0-9-]{1,60}|c-report)$/;

export async function onRequestGet({ request, env }) {
  const url = new URL(request.url);
  const k = (url.searchParams.get('k') || '').trim();
  if (!KEY.test(k)) return json({ error: 'bad_key' }, 400);
  if (!env || !env.COUNTER) return json({ error: 'counter_not_bound' }, 503);
  try {
    const cur = parseInt((await env.COUNTER.get('v:' + k)) || '0', 10) || 0;
    const next = cur + 1;
    await env.COUNTER.put('v:' + k, String(next));
    return json({ key: k, value: next });
  } catch (e) {
    return json({ error: 'counter_failed' }, 500);
  }
}
