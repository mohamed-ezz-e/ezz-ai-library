/* مكتبة عز — service worker: الصفحات اللي اتزارت تفتح أوفلاين.
   HTML والبيانات (app.js, resources.json, data/*): الشبكة الأول عشان الأرقام
   والمحتوى الجديد يظهروا فورًا بعد أي نشر، والكاش وقت انقطاع الشبكة.
   الصور والخطوط: الكاش الأول مع تحديث في الخلفية. */
var CACHE = 'ezz-v2';
var CORE = ['/', '/index.html', '/style.css', '/app.js', '/fonts.css', '/manifest.webmanifest', '/logo.svg', '/icon-192.png'];

self.addEventListener('install', function (e) {
  e.waitUntil(caches.open(CACHE).then(function (c) { return c.addAll(CORE); }).then(function () { return self.skipWaiting(); }));
});

self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (keys) {
    return Promise.all(keys.filter(function (k) { return k !== CACHE; }).map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});

function networkFirst(req) {
  return fetch(req).then(function (res) {
    if (res && res.status === 200) {
      var copy = res.clone();
      caches.open(CACHE).then(function (c) { c.put(req, copy); });
    }
    return res;
  }).catch(function () {
    return caches.match(req).then(function (hit) { return hit || caches.match('/index.html'); });
  });
}

self.addEventListener('fetch', function (e) {
  var req = e.request;
  if (req.method !== 'GET') return;
  var url = new URL(req.url);
  if (url.origin !== location.origin) return;

  var isHTML = req.mode === 'navigate' || (req.headers.get('accept') || '').indexOf('text/html') >= 0;
  var isData = /\/(app\.js|resources\.json|data\/|catalog\/data\/)/.test(url.pathname);
  if (isHTML || isData) {
    e.respondWith(networkFirst(req));
    return;
  }
  e.respondWith(
    caches.match(req).then(function (hit) {
      var net = fetch(req).then(function (res) {
        if (res && res.status === 200) {
          var copy = res.clone();
          caches.open(CACHE).then(function (c) { c.put(req, copy); });
        }
        return res;
      }).catch(function () { return hit; });
      return hit || net;
    })
  );
});
