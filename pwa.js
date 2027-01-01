/* مكتبة عز — تثبيت التطبيق (PWA)
   - بيسجّل الـservice worker عشان الموقع يفتح أوفلاين.
   - بيعرض مدخل تثبيت واضح: عنصر «ثبّت المكتبة» في قائمة ☰ على الموبايل
     وفي الهيدر على الديسكتوب.
   - وشريط رفيع بعد ما الزائر يعدّي أول شاشة، مش كارت فوق قسم.
   - لو الموقع مفتوح أصلًا كتطبيق مثبّت، مفيش أي حاجة بتظهر.
   - مفيش أي طلب خارجي. ملف واحد لكل الصفحات.

   (١ يناير ٢٠٢٧) محمد سأل: «ليه مش ظاهر تثبيت المكتبة للموبايل أو الكمبيوتر؟»
   السبب إن الشريط كان اتحوّل لبلوك آخر الصفحة عشان مايغطيش المحتوى — فمحدش
   كان بيشوفه. الحل: مدخل ظاهر في القائمة والهيدر + شريط رفيع بعد أول شاشة،
   والاتنين بيستخدموا نفس الـprompt بتاع المتصفح. */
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

  var ua = navigator.userAgent || '';
  var isIOS = /iPad|iPhone|iPod/.test(ua) ||
              (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  var isSafari = /Safari/.test(ua) && !/CriOS|FxiOS|EdgiOS|OPiOS/.test(ua);
  var deferred = null;          // حدث beforeinstallprompt
  var strip = null;             // الشريط الرفيع

  function css() {
    if (document.getElementById('ezz-pwa-css')) return;
    var s = document.createElement('style');
    s.id = 'ezz-pwa-css';
    s.textContent =
      // الشريط: رفيع، ثابت تحت، وبيظهر بعد أول شاشة بس
      '.ezz-pwa{position:fixed;inset-inline:8px;bottom:8px;z-index:9998;max-width:560px;margin:auto;' +
      'background:#0A1A33;color:#fff;border:1px solid rgba(200,164,92,.55);border-radius:10px;' +
      'padding:6px 10px;display:flex;gap:8px;align-items:center;flex-wrap:nowrap;' +
      'font-family:inherit;font-size:13px;line-height:1.35;box-shadow:0 6px 18px rgba(10,26,51,.3)}' +
      '.ezz-pwa .ezz-pwa-txt{flex:1 1 auto;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-weight:700}' +
      '.ezz-pwa button{font:inherit;font-weight:700;border:0;border-radius:8px;padding:4px 10px;cursor:pointer;' +
      'min-height:40px;min-width:44px;display:inline-flex;align-items:center;justify-content:center;flex:0 0 auto}' +
      '.ezz-pwa .ezz-yes{background:#C8A45C;color:#0A1A33}' +
      '.ezz-pwa .ezz-no{background:transparent;color:#C8A45C;border:1px solid rgba(200,164,92,.5)}' +
      '.ezz-pwa small{display:none}' +
      // مدخل التثبيت
      '.ezz-install-btn{font:inherit;font-weight:700;cursor:pointer;background:#C8A45C;color:#0A1A33;' +
      'border:0;border-radius:10px;padding:8px 14px;min-height:44px;display:inline-flex;align-items:center;gap:6px}' +
      '.ezz-install-li{display:none}' +
      '.ezz-install-desktop{display:none;margin-inline-start:8px}' +
      '@media(max-width:900px){.ezz-install-li{display:block}}' +
      '@media(min-width:901px){.ezz-install-desktop{display:inline-flex}}';
    document.head.appendChild(s);
  }

  function remove(el) { if (el && el.parentNode) el.parentNode.removeChild(el); }

  // كل مسارات التثبيت بتعدّي من هنا
  function startInstall() {
    if (deferred) {
      deferred.prompt();
      deferred.userChoice.then(function () { deferred = null; dropEntry(); remove(strip); });
      return;
    }
    if (isIOS) { showStrip(true); return; }
    showStrip(true);
  }

  // مدخل «ثبّت المكتبة»: عنصر في القائمة على الموبايل + زرار في الهيدر على الديسكتوب
  function mountEntry() {
    if (document.querySelector('.ezz-install-btn')) return;
    css();
    var nav = document.getElementById('nav');
    if (nav) {
      var host = nav.querySelector('ul') || nav;
      var li = document.createElement('li');
      li.className = 'ezz-install-li';
      var b1 = document.createElement('button');
      b1.type = 'button';
      b1.className = 'ezz-install-btn';
      b1.textContent = 'ثبّت المكتبة';
      b1.addEventListener('click', startInstall);
      li.appendChild(b1);
      host.insertBefore(li, host.firstChild);
    }
    var hdr = document.querySelector('.hdr-in') || document.querySelector('header .wrap') || document.querySelector('header');
    if (hdr) {
      var b2 = document.createElement('button');
      b2.type = 'button';
      b2.className = 'ezz-install-btn ezz-install-desktop';
      b2.textContent = 'ثبّت المكتبة';
      b2.addEventListener('click', startInstall);
      hdr.appendChild(b2);
    }
  }

  function dropEntry() {
    var els = document.querySelectorAll('.ezz-install-btn');
    for (var i = 0; i < els.length; i++) remove(els[i].parentNode && els[i].parentNode.className === 'ezz-install-li' ? els[i].parentNode : els[i]);
  }

  // الشريط الرفيع: بيظهر بعد أول شاشة كاملة، وبيحجز مساحته تحت عشان مايغطيش آخر المحتوى
  function showStrip(force) {
    if (strip && strip.parentNode) { strip.style.display = 'flex'; return; }
    css();
    strip = document.createElement('div');
    strip.className = 'ezz-pwa';
    strip.setAttribute('role', 'region');
    strip.setAttribute('aria-label', 'تثبيت تطبيق مكتبة عز');
    strip.innerHTML =
      '<span class="ezz-pwa-txt">' + (isIOS ? 'ثبّت المكتبة على الآيفون' : 'ثبّت المكتبة على جهازك') + '</span>' +
      '<button class="ezz-yes" type="button">' + (isIOS ? 'إزاي؟' : 'ثبّت') + '</button>' +
      '<button class="ezz-no" type="button">مش دلوقتي</button>';
    var yes = strip.querySelector('.ezz-yes');
    var no = strip.querySelector('.ezz-no');
    yes.addEventListener('click', function () {
      if (deferred) { deferred.prompt(); deferred.userChoice.then(function () { deferred = null; remove(strip); }); return; }
      if (isIOS) {
        strip.innerHTML = '<span class="ezz-pwa-txt">زرار المشاركة ← «إضافة إلى الشاشة الرئيسية» ← «إضافة»</span>' +
                          '<button class="ezz-no" type="button">تمام</button>';
        strip.querySelector('.ezz-no').addEventListener('click', function () { remember(KEY_IOS); remove(strip); });
        return;
      }
      strip.innerHTML = '<span class="ezz-pwa-txt">من قائمة المتصفح: «تثبيت التطبيق» أو «إضافة إلى الشاشة الرئيسية»</span>' +
                        '<button class="ezz-no" type="button">تمام</button>';
      strip.querySelector('.ezz-no').addEventListener('click', function () { remove(strip); });
    });
    no.addEventListener('click', function () { remember(KEY_HIDE); remove(strip); });
    strip.style.display = 'none';
    document.body.appendChild(strip);
    // مساحة محجوزة تحت = الشريط مايغطيش آخر المحتوى
    var reserve = function () {
      var shown = strip && strip.parentNode && strip.style.display !== 'none';
      // (١ يناير ٢٠٢٧، main) ارتفاع الشريط بيتنشر للـCSS عشان زرار البوت يقعد
      // فوقه بدل ما يختفي وراه.
      document.documentElement.style.setProperty('--pwa-h', shown ? Math.round(strip.getBoundingClientRect().height) + 'px' : '0px');
      document.body.style.paddingBottom = shown
        ? (strip.getBoundingClientRect().height + 20) + 'px' : '';
    };
    window.addEventListener('resize', reserve);
    strip._reserve = reserve;
    if (force) { strip.style.display = 'flex'; reserve(); return; }
    function check() {
      var y = window.pageYOffset || document.documentElement.scrollTop || 0;
      if (y > (window.innerHeight || 700)) {
        strip.style.display = 'flex';
        reserve();
        window.removeEventListener('scroll', check);
      }
    }
    window.addEventListener('scroll', check, {passive: true});
    check();
  }

  // 2) أندرويد / كروم / إيدج — المتصفح بيقول إن التثبيت متاح
  window.addEventListener('beforeinstallprompt', function (e) {
    e.preventDefault();
    deferred = e;
    mountEntry();
    if (daysAgo(KEY_HIDE) < 14) return;
    showStrip(false);
  });

  window.addEventListener('appinstalled', function () {
    remove(strip); dropEntry();
    try { localStorage.setItem(KEY_HIDE, String(Date.now())); } catch (err) {}
  });

  // 3) آيفون / آيباد — مفيش beforeinstallprompt، فبنوري تعليمات مرة كل ٣٠ يوم
  if (isIOS && isSafari) {
    mountEntry();
    if (daysAgo(KEY_IOS) > 30) {
      window.addEventListener('load', function () { setTimeout(function () { showStrip(false); }, 2500); });
    }
  }
})();
