// منع نشر ملفات داخلية على الموقع العام.
//
// ليه (٣١ ديسمبر ٢٠٢٦): الموقع بينشر جذر الريبو، فـ/tools/chain.py
// و/.github/workflows/deploy.yml كانوا بيردوا ٢٠٠ بمحتواهم الحقيقي.
//
// ليه middleware مش `_redirects`: Pages بتدعم في `_redirects` أكواد
// 200/301/302/303/307/308 بس — سطر `404` بيتجاهل بصمت (جرّبته ونشرته
// والملفات فضلت ٢٠٠). الـmiddleware بيرد 404 صريح قبل ما الملف يتقرأ.
//
// (١ يناير ٢٠٢٧) التدقيق طلّع إن **كل** مجلد data/ كان متاح: طابور النشر
// data/post_queue.json، وملفات مراجعة داخلية data/approved_review_*.json،
// ودفعات وليدجرات — كلها ٢٠٠ لأي حد. فبقى data/ **محجوب افتراضيًا**،
// والمسموح بس القايمة اللي تحت (ملفات الصفحات بتقراها فعلًا أو بيانات
// مفتوحة معلنة للزائر).

const BLOCKED_PREFIX = [
  '/tools/',
  // (١ يناير ٢٠٢٧) سجل القنوات: فيه إيميلات وحسابات، والمطلوب إنه يبقى مرجع
  // داخلي مش صفحة منشورة. الموقع بينشر جذر الريبو، فمن غير السطر ده الملف
  // بيبقى متاح على /data/channels.json.
  '/data/channels.json',
  '/.github/',
  '/.git/',
  '/tests/',
  '/opps/tools/',
  '/node_modules/',
  '/data/',            // افتراضيًا محجوب — ما عدا القايمة تحت
];

// ملفات data/ مسموحة: يقراها الموقع وقت التشغيل، أو بيانات مفتوحة معلنة.
const DATA_ALLOWED = new Set([
  // (١ يناير ٢٠٢٧) ملف تشغيل مش سر: الناشر بيقرا الطابور من الدومين،
  // وحجبه وقّف النشر. مفيش فيه إيميل ولا رقم ولا توكن (متأكد بالفحص).
  '/data/post_queue.json',
  '/data/stats.json',           // الإحصاءات اللي الصفحات بتقراها
  '/data/sa-index.json',        // فهرس البحث
  '/data/life_services.json',   // دليل الخدمات اليومية (الرئيسية)
  '/data/islamic-index.json',   // فهرس المكتبة الإسلامية
  '/data/changelog.json',       // سجل التحديثات (لينك من /status)
  '/data/role_tools.json',      // أدوات الأدوار (لينك من /team)
  '/data/team_map.json',        // خريطة الأدوار (لينك من /team)
  '/data/dublin-core.json',     // بيانات مفتوحة معلنة
  '/data/dublin-core.csv',
  '/data/library-export.json',  // تصدير المكتبة المعلن
  '/data/library-export.csv',
  // (١ يناير ٢٠٢٧، ٤:٢٥م) فهرس مفتوح معلن + ملفات بتقراها الصفحات فعليًا،
  // اتفحصوا: صفر إيميل شخصي وصفر رقم تليفون. كانوا ٤٠٤ بسبب القايمة دي مش النشر.
  '/data/canonical.json',       // الفهرس المفتوح (٥٫٦ ميجا) — المكتبة بتوعد بيه
  '/data/open-data.json',       // إعلان البيانات المفتوحة نفسه
  '/data/team_roles.json',      // أدوار الفريق
  // (٢ يناير ٢٠٢٧، main) صفحة /team بتقراه وكان ٤٠٤. اتفحص: صفر إيميل شخصي
  // وصفر رقم تليفون — عدّادات وحالات أدوار بس.
  '/data/team_status.json',
  '/data/discovery_sources.json',
]);

function notFound() {
  return new Response('Not found', {
    status: 404,
    headers: { 'Content-Type': 'text/plain; charset=utf-8', 'Cache-Control': 'no-store' },
  });
}

export async function onRequest(context) {
  const path = new URL(context.request.url).pathname;

  // (٢ يناير ٢٠٢٧) ملف توثيق ملكية الموقع في Yandex Webmaster. مش صفحة محتوى:
  // مفيش زائر بيوصله، ومكانه مش الريبو كصفحة (كان بيكسر بوابات الصفحات —
  // canonical · هيكل الصفحة · idempotency · خريطة الموقع). بيتخدم من هنا بس
  // بالكود اللي Yandex أداه بالحرف.
  if (path === '/yandex_7324ab136404dd82.html' || path === '/yandex_7324ab136404dd82') {
    return new Response(
      '<html><head><meta http-equiv="Content-Type" content="text/html; charset=UTF-8">' +
      '</head><body>Verification: 7324ab136404dd82</body></html>',
      { status: 200,
        headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store' } });
  }

  for (const prefix of BLOCKED_PREFIX) {
    if (path === prefix.slice(0, -1) || path.startsWith(prefix)) {
      if (prefix === '/data/' && DATA_ALLOWED.has(path)) break;  // مسموح
      return notFound();
    }
  }
  return context.next();
}
