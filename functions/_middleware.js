// منع نشر ملفات داخلية على الموقع العام.
//
// ليه (٣١ ديسمبر ٢٠٢٦): الموقع بينشر جذر الريبو، فـ/tools/chain.py
// و/tools/ar_digits.py و/.github/workflows/deploy.yml كانوا بيردوا ٢٠٠
// بمحتواهم الحقيقي — كود البناء وإعدادات النشر مكشوفة للزائر.
//
// ليه middleware مش `_redirects`: Pages بتدعم في `_redirects` أكواد
// 200/301/302/303/307/308 بس — سطر `404` بيتجاهل بصمت (جرّبته ونشرته
// والملفات فضلت ٢٠٠). الـmiddleware بيرد 404 صريح قبل ما الملف يتقرأ.

const BLOCKED = [
  '/tools/',
  '/.github/',
  '/tests/',
  '/opps/tools/',
  '/node_modules/',
];

export async function onRequest(context) {
  const path = new URL(context.request.url).pathname;
  for (const prefix of BLOCKED) {
    if (path === prefix.slice(0, -1) || path.startsWith(prefix)) {
      return new Response('Not found', {
        status: 404,
        headers: { 'Content-Type': 'text/plain; charset=utf-8', 'Cache-Control': 'no-store' },
      });
    }
  }
  return context.next();
}
