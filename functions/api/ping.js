// تشخيص: هل الـFunctions بتتنفّذ على اللايف أصلًا؟
//
// (١ يناير ٢٠٢٧) wrangler بيقول «Uploading Functions bundle» و«Compiled Worker
// successfully»، و`pages functions build` بينجح محليًا، و`functions/` موجودة في
// الـcwd، وبرضه GET /api/ask بيرد صفحة ٤٠٤ ستاتيك. المسار ده أصغر ما يمكن:
// لو رد JSON يبقى التوجيه شغال والمشكلة في ask.js؛ لو رد ٤٠٤ يبقى الـFunctions
// مش متوصّلة بالنشرة خالص.
export async function onRequestGet() {
  return new Response(JSON.stringify({ ok: true, fn: 'ping' }), {
    headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' },
  });
}
