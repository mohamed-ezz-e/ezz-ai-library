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
      // (٢ يناير ٢٠٢٧، محمد) التثبيت بقى علامة عائمة زي الأول، جنب زرار البوت
      // ومربوط بنفس متغيّرين مكانه (--ezzbot-x/y) — لو البوت اتحرك، التثبيت يتحرك معاه.
      '.ezz-install-fab{position:fixed;z-index:9998;width:48px;height:48px;border-radius:50%;' +
      'border:1px solid rgba(200,164,92,.65);background:#0A1A33;color:#C8A45C;cursor:pointer;' +
      'display:flex;align-items:center;justify-content:center;padding:0;' +
      'box-shadow:0 8px 20px rgba(10,26,51,.42);' +
      'right:calc(var(--ezzbot-x,16px) + 64px);bottom:var(--ezzbot-y,24px)}' +
      '.ezz-install-fab svg{width:22px;height:22px;display:block}' +
      '.ezz-install-fab:focus-visible{outline:3px solid #C8A45C;outline-offset:3px}' +
      '.ezz-pwa-tip{position:fixed;z-index:9998;max-width:260px;padding:10px 12px;border-radius:10px;' +
      'background:#0A1A33;color:#fff;border:1px solid rgba(200,164,92,.55);font-size:13px;line-height:1.6;' +
      'box-shadow:0 10px 24px rgba(10,26,51,.45);right:calc(var(--ezzbot-x,16px) + 64px);' +
      'bottom:calc(var(--ezzbot-y,24px) + 56px)}' +
      '.ezz-pwa-tip b{color:#C8A45C}' +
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

  // (٢ يناير ٢٠٢٧، محمد) علامة التثبيت العائمة: دايرة جنب زرار البوت، ثابتة مع
  // التمرير، وبتفتح فقاعة إرشاد بدل الشريط اللي كان تحت.
  var fab = null;
  var tip = null;
  var ICON = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="currentColor" d="M12 3a1 1 0 0 1 1 1v9.6l3.3-3.3a1 1 0 1 1 1.4 1.4l-5 5a1 1 0 0 1-1.4 0l-5-5a1 1 0 1 1 1.4-1.4L11 13.6V4a1 1 0 0 1 1-1Zm-7 15a1 1 0 0 1 1 1v1h12v-1a1 1 0 1 1 2 0v2a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1v-2a1 1 0 0 1 1-1Z"/></svg>';

  function dropTip() { remove(tip); tip = null; }

  function showTip(html) {
    dropTip();
    tip = document.createElement('div');
    tip.className = 'ezz-pwa-tip';
    tip.setAttribute('role', 'status');
    tip.innerHTML = html;
    document.body.appendChild(tip);
    setTimeout(dropTip, 9000);
  }

  function showStrip(force) {
    if (fab && fab.parentNode) { fab.style.display = 'flex'; return; }
    css();
    fab = document.createElement('button');
    fab.type = 'button';
    fab.className = 'ezz-install-fab';
    fab.setAttribute('aria-label', 'ثبّت المكتبة');
    fab.title = 'ثبّت المكتبة';
    fab.innerHTML = ICON;
    fab.addEventListener('click', function () {
      if (deferred) {
        deferred.prompt();
        deferred.userChoice.then(function () { deferred = null; dropEntry(); remove(fab); });
        return;
      }
      showTip(isIOS
        ? '<b>ثبّت المكتبة على الآيفون</b><br>زرار المشاركة ← «إضافة إلى الشاشة الرئيسية» ← «إضافة»'
        : '<b>ثبّت المكتبة</b><br>من قائمة المتصفح: «تثبيت التطبيق» أو «إضافة إلى الشاشة الرئيسية»');
    });
    document.body.appendChild(fab);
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
