// Same-origin proxy for the library's AI assistants.
// The assistant pages POST {question, context, section} here; this function
// forwards the request to the Workers AI endpoint server-side, so no worker
// hostname appears in any published page.
const UPSTREAM = 'https://ezz-islamic-ask.dmohamedomar7.workers.dev/';

function json(obj, status) {
  return new Response(JSON.stringify(obj), {
    status,
    headers: { 'Content-Type': 'application/json; charset=utf-8' }
  });
}

export async function onRequestPost({ request }) {
  let body;
  try {
    body = await request.text();
  } catch (e) {
    return json({ error: 'bad_body' }, 400);
  }
  try {
    const r = await fetch(UPSTREAM, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body
    });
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
