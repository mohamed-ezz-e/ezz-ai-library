/* مكتبة عز — تثبيت التطبيق (PWA)
   - بيسجّل الـservice worker عشان الموقع يفتح أوفلاين.
   - بيوري زرار تثبيت لطيف على أندرويد/كروم لما المتصفح يسمح.
   - على آيفون/آيباد (مفيش beforeinstallprompt) بيوري تعليمات قصيرة مرة واحدة.
   - لو الموقع مفتوح أصلًا كتطبيق مثبّت، مفيش أي حاجة بتظهر.
   ملف واحد لكل الصفحات، ومفيش أي طلب خارجي. */
(function () {
  'use strict';
  if (!('serviceWorker' in navigator) && !window.matchMedia) return;

  var STANDALONE = false;
  try {
    STANDALONE = window.matchMedia('(display-mode: standalone)').matches ||
                 window.navigator.standalone === true;
  } catch (e) { STANDALONE = false; }

  // 1) service worker
  if ('serviceWorker' in navigator) {
    window.addEventListener('load', function () {
      navigator.serviceWorker.register('/sw.js', {scope: '/'}).then(function (reg) {
        // كل تحميل بيسأل: فيه نسخة أحدث من sw.js؟ (صامت — مفيش إعادة تحميل تلقائية)
        if (reg && reg.update) reg.update().catch(function () {});
      }).catch(function () {});
    });
  }

  if (STANDALONE) return;

  var KEY_IOS = 'ezz-ios-hint-at';
  var KEY_HIDE = 'ezz-install-hide-at';
  var DAY = 86400000;

  function daysAgo(key) {
    try {
      var v = parseInt(localStorage.getItem(key) || '0', 10);
      if (!v) return Infinity;
      return (Date.now() - v) / DAY;
    } catch (e) { return Infinity; }
  }
  function remember(key) {
    try { localStorage.setItem(key, String(Date.now())); } catch (e) {}
  }

  function css() {
    if (document.getElementById('ezz-pwa-css')) return;
    var s = document.createElement('style');
    s.id = 'ezz-pwa-css';
    s.textContent =
      '.ezz-pwa{position:fixed;inset-inline:8px;bottom:8px;z-index:9999;max-width:520px;margin:auto;' +
      'background:#0A1A33;color:#fff;border:1px solid rgba(200,164,92,.55);border-radius:10px;' +
      'padding:6px 10px;display:flex;gap:8px;align-items:center;flex-wrap:nowrap;' +
      'font-family:inherit;font-size:13px;line-height:1.35;box-shadow:0 6px 18px rgba(10,26,51,.3)}' +
      '.ezz-pwa b{font-size:13.5px}' +
      '.ezz-pwa .ezz-pwa-txt{flex:1 1 200px;min-width:160px}' +
      '.ezz-pwa button{font:inherit;font-weight:700;border:0;border-radius:8px;padding:4px 10px;cursor:pointer;min-height:44px;min-width:44px;display:inline-flex;align-items:center;justify-content:center}' +
      '.ezz-pwa .ezz-yes{background:#C8A45C;color:#0A1A33}' +
      '.ezz-pwa .ezz-no{background:transparent;color:#C8A45C;border:1px solid rgba(200,164,92,.5)}' +
      '.ezz-pwa small{display:none}' + '.ezz-pwa .ezz-pwa-txt{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}';
    document.head.appendChild(s);
  }

  function bar(html, onYes, yesLabel, onNo, noLabel) {
    css();
    var el = document.createElement('div');
    el.className = 'ezz-pwa';
    el.setAttribute('role', 'region');
    el.setAttribute('aria-label', 'تثبيت تطبيق مكتبة عز');
    el.innerHTML = html;
    var yes = el.querySelector('.ezz-yes');
    var no = el.querySelector('.ezz-no');
    if (yes && onYes) yes.addEventListener('click', function () { onYes(el); });
    if (no && onNo) { no.textContent = noLabel || 'مش دلوقتي'; no.addEventListener('click', function () { onNo(el); }); }
    // مايظهرش فوق أول الشاشة (كان بيغطي أرقام هيرو المكتبات على الديسكتوب):
    // بيظهر بعد ما المستخدم ينزل شوية.
    el.style.display = 'none';
    (function reveal() {
      function check() {
        var y = window.pageYOffset || document.documentElement.scrollTop || 0;
        if (y > (window.innerHeight || 700)) {
          el.style.display = 'flex';
          window.removeEventListener('scroll', check);
        }
      }
      window.addEventListener('scroll', check, { passive: true });
      check();
    })();
    document.body.appendChild(el);
    return el;
  }

  function remove(el) { if (el && el.parentNode) el.parentNode.removeChild(el); }

  // 2) أندرويد / كروم
  var deferred = null;
  window.addEventListener('beforeinstallprompt', function (e) {
    if (daysAgo(KEY_HIDE) < 14) return;
    e.preventDefault();
    deferred = e;
    if (document.querySelector('.ezz-pwa')) return;
    bar(
      '<div class="ezz-pwa-txt"><b>ثبّت المكتبة على موبايلك</b>' +
      '<small>تفتح من الشاشة الرئيسية زي أي تطبيق، وتشتغل أوفلاين للصفحات اللي زرتها.</small></div>' +
      '<button class="ezz-yes" type="button">ثبّت</button>' +
      '<button class="ezz-no" type="button">مش دلوقتي</button>',
      function (el) {
        if (!deferred) { remove(el); return; }
        deferred.prompt();
        deferred.userChoice.then(function () { deferred = null; remove(el); });
      },
      'ثبّت',
      function (el) { remember(KEY_HIDE); remove(el); }
    );
  });

  window.addEventListener('appinstalled', function () {
    var el = document.querySelector('.ezz-pwa');
    remove(el);
  });

  // 3) آيفون / آيباد — تعليمات مرة كل ٣٠ يوم
  var ua = navigator.userAgent || '';
  var isIOS = /iPad|iPhone|iPod/.test(ua) ||
              (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  var isSafari = /Safari/.test(ua) && !/CriOS|FxiOS|EdgiOS|OPiOS/.test(ua);

  if (isIOS && isSafari && daysAgo(KEY_IOS) > 30) {
    window.addEventListener('load', function () {
      setTimeout(function () {
        if (document.querySelector('.ezz-pwa')) return;
        bar(
          '<div class="ezz-pwa-txt"><b>ثبّت المكتبة على الآيفون</b>' +
          '<small>اضغط زرار المشاركة (المربع اللي فيه سهم لفوق) ← «إضافة إلى الشاشة الرئيسية» ← «إضافة».</small></div>' +
          '<button class="ezz-yes" type="button">تمام</button>' +
          '<button class="ezz-no" type="button">مش دلوقتي</button>',
          function (el) { remember(KEY_IOS); remove(el); },
          'تمام',
          function (el) { remember(KEY_IOS); remove(el); }
        );
      }, 2500);
    });
  }
})();
