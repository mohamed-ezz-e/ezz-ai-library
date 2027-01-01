/* مكتبة عز — service worker (v3)
   الهدف: الموقع يتثبت على الشاشة الرئيسية، والصفحات اللي اتزارت تفتح أوفلاين،
   وأي صفحة مش متخزنة تطلع رسالة أوفلاين واضحة بدل شاشة الخطأ بتاعة المتصفح.

   السياسات:
   - /api/* (العدّاد وغيره): الشبكة بس — مفيش كاش أبدًا، عشان الأرقام متبقاش قديمة.
   - التنقل بين الصفحات (HTML): stale-while-revalidate — الكاش فورًا، والتحديث في
     الخلفية، عشان النشر الجديد يوصل من غير ما الصفحة تستنى الشبكة.
   - الأصول الثابتة (css/js/خطوط/صور/بيانات): الكاش الأول مع تحديث في الخلفية.
   - أوفلاين ومفيش نسخة متخزنة: /offline.html.
   - الصفحات الثقيلة (تقريبًا ٤٧٠ صفحة) مش في الـprecache: بس الهيكل وصفحات
     الأقسام الرئيسية، عشان أول زيارة على نت ضعيف متبقاش تحميل كبير. */

var VERSION = 'vae03c6fdec';
var SHELL = 'ezz-shell-' + VERSION;
var RUNTIME = 'ezz-runtime-' + VERSION;

var CORE = [
  '/',
  '/index.html',
  '/offline.html',
  '/style.css',
  '/fonts.css',
  '/app.js',
  '/count.js',
  '/a11y.js',
  '/pwa.js',
  '/manifest.webmanifest',
  '/logo.svg',
  '/icon-192.png',
  '/icon-512.png',
  '/icon-maskable-512.png',
  '/apple-touch-icon.png'
];

var SECTIONS = [
  '/catalog/',
  '/lit/',
  '/studies/',
  '/laws/',
  '/islamic/',
  '/edu/',
  '/opps/',
  '/life/',
  '/assistants/',
  '/tasks.html',
  '/team.html'
];

self.addEventListener('install', function (e) {
  e.waitUntil(
    caches.open(SHELL).then(function (c) {
      // كل ملف لوحده: لو واحد فشل (404 مؤقت أو شبكة) التركيب مايفشلش كله
      return Promise.all(
        CORE.concat(SECTIONS).map(function (u) {
          return c.add(new Request(u, {cache: 'reload'})).catch(function () {});
        })
      );
    }).then(function () { return self.skipWaiting(); })
  );
});

self.addEventListener('activate', function (e) {
  e.waitUntil(
    caches.keys().then(function (keys) {
      return Promise.all(
        keys.filter(function (k) { return k !== SHELL && k !== RUNTIME; })
            .map(function (k) { return caches.delete(k); })
      );
    }).then(function () { return self.clients.claim(); })
  );
});

function putIn(cacheName, req, res) {
  if (!res || res.status !== 200 || (res.type !== 'basic' && res.type !== 'default')) return;
  var copy = res.clone();
  caches.open(cacheName).then(function (c) { c.put(req, copy); }).catch(function () {});
}

// الكاش فورًا + تحديث في الخلفية
function staleWhileRevalidate(req, cacheName, fallback) {
  return caches.open(cacheName).then(function (c) {
    return c.match(req).then(function (hit) {
      var net = fetch(req).then(function (res) {
        putIn(cacheName, req, res);
        return res;
      }).catch(function () {
        return hit || (fallback ? c.match(fallback) : undefined);
      });
      return hit || net;
    });
  });
}

// HTML: الشبكة الأول، والكاش للاوفلاين بس.
// قبل كده كان stale-while-revalidate، فكل زائر راجع بيشوف نسخة الزيارة اللي
// فاتت — وكل تحديث يومي كان بيوصل بعد زيارة تانية أو مبيوصلش. محتوى بيتغير
// كل يوم لازم يجي من الشبكة.
function matchAny(cacheName, req, fallback) {
  return caches.open(cacheName).then(function (c) {
    return c.match(req).then(function (hit) {
      if (hit) return hit;
      return caches.open(SHELL).then(function (sh) {
        return sh.match(req).then(function (s) {
          if (s) return s;
          return fallback ? c.match(fallback).then(function (f) {
            return f || sh.match(fallback);
          }) : undefined;
        });
      });
    });
  });
}

function networkFirst(req, cacheName, fallback) {
  return fetch(req).then(function (res) {
    putIn(cacheName, req, res);
    return res;
  }).catch(function () {
    return matchAny(cacheName, req, fallback);
  });
}

// الكاش الأول مع تحديث في الخلفية
function cacheFirst(req, cacheName) {
  return caches.open(cacheName).then(function (c) {
    return c.match(req).then(function (hit) {
      var net = fetch(req).then(function (res) {
        putIn(cacheName, req, res);
        return res;
      }).catch(function () { return hit; });
      return hit || net;
    });
  });
}

var STATIC_RE = /\.(css|js|mjs|json|webmanifest|svg|png|jpg|jpeg|webp|gif|ico|woff2?|ttf|otf|mp4|webm|pdf)$/i;

self.addEventListener('fetch', function (e) {
  var req = e.request;
  if (req.method !== 'GET') return;

  var url;
  try { url = new URL(req.url); } catch (err) { return; }
  if (url.origin !== self.location.origin) return;
  if (url.pathname.indexOf('/api/') === 0) return;          // العدّاد: شبكة بس
  if (url.search.indexOf('nocache') !== -1) return;          // طلب كسر كاش صريح

  var isHTML = req.mode === 'navigate' ||
    (req.headers.get('accept') || '').indexOf('text/html') !== -1;

  if (isHTML) {
    e.respondWith(networkFirst(req, RUNTIME, '/offline.html'));
    return;
  }
  if (STATIC_RE.test(url.pathname)) {
    // الأصول الثابتة: زي الصفحات بالظبط — الكاش فورًا والتحديث في الخلفية.
    // كانت cache-first، فأي تعديل CSS/JS كان بيوصل للزائر اللي زار قبل النشر
    // بعد زيارة تانية أو تالتة (أو مبيوصلش) — وده اللي خلّى إصلاحات التباين
    // ومقاسات اللمس تبان متأخرة على اللايف.
    e.respondWith(staleWhileRevalidate(req, RUNTIME, '/offline.html'));
    return;
  }
  e.respondWith(staleWhileRevalidate(req, RUNTIME, '/offline.html'));
});

self.addEventListener('message', function (e) {
  if (e.data === 'skip-waiting') self.skipWaiting();
});
