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
      '.ezz-install-card{position:fixed;z-index:9998;width:min(250px,calc(100vw - 32px));' +
      'left:var(--ezz-install-x,16px);bottom:var(--ezz-install-y,104px);' +
      'background:#0A1A33;color:#fff;border:1px solid rgba(200,164,92,.65);border-radius:14px;' +
      'padding:12px 12px 10px;box-shadow:0 10px 26px rgba(10,26,51,.45);cursor:grab;' +
      'touch-action:none;-webkit-user-select:none;user-select:none;' +
      'font-family:inherit;font-size:14px;line-height:1.6;text-align:center}' +
      '.ezz-install-card.ezz-dragging{cursor:grabbing}' +
      '.ezz-install-txt{display:block;font-weight:800;color:#fff;margin:0 0 10px}' +
      '.ezz-install-acts{display:flex;gap:8px}' +
      '.ezz-install-acts button{flex:1 1 0;min-height:44px;border-radius:9px;border:0;font:inherit;' +
      'font-weight:800;cursor:pointer;padding:0 8px}' +
      '.ezz-install-yes{background:#C8A45C;color:#0A1A33}' +
      '.ezz-install-no{background:transparent;color:#C8A45C;border:1px solid rgba(200,164,92,.55)}' +
      '.ezz-pwa-tip{position:fixed;z-index:9998;max-width:260px;padding:10px 12px;border-radius:10px;' +
      'background:#0A1A33;color:#fff;border:1px solid rgba(200,164,92,.55);font-size:13px;line-height:1.6;' +
      'box-shadow:0 10px 24px rgba(10,26,51,.45);left:var(--ezz-install-x,16px);' +
      'bottom:calc(var(--ezz-install-y,104px) + 132px)}' +
      '.ezz-pwa-tip b{color:#C8A45C}' +
      '.ezz-install-btn{font:inherit;font-weight:700;cursor:pointer;background:#C8A45C;color:#0A1A33;' +
      'border:0;border-radius:10px;padding:8px 14px;min-height:44px;display:inline-flex;align-items:center;gap:6px}' +
      '.ezz-install-li{display:none}' +
      '.ezz-install-desktop{display:none;margin-inline-start:8px}' +
      '@media(max-width:900px){.ezz-install-li{display:block}}' +
      '@media(min-width:901px){.ezz-install-desktop{display:inline-flex}}' +
      // (٢ يناير ٢٠٢٧، محمد) الكارت العايم كان بيغطي المحتوى (بنود ٢ و٣ و٤ في
      // /sections وكارت إنستجرام في /about). على الموبايل بقى شريط رفيع في آخر
      // الشاشة، وbody بيحجز مساحته فمفيش نص يتحط تحته.
      '@media(max-width:600px){' +
      '.ezz-install-card{left:0!important;right:0!important;bottom:0!important;' +
      'width:100%!important;max-width:100%;border-radius:14px 14px 0 0;' +
      'padding:8px 12px 10px;cursor:default;touch-action:auto}' +
      '.ezz-install-txt{margin:0 0 6px;font-size:13px}' +
      '.ezz-install-acts button{min-height:44px}' +
      'body.ezz-install-open{padding-bottom:104px}' +
      '}';
    document.head.appendChild(s);
  }

  function remove(el) {
    if (el && el.parentNode) el.parentNode.removeChild(el);
    if (!document.querySelector('.ezz-install-card')) document.body.classList.remove('ezz-install-open');
  }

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

  // (٢ يناير ٢٠٢٧، محمد) علامة التثبيت العائمة بقت كارت: نص واضح وزرارين،
  // بيتسحب زي زرار البوت، ومكانه بيتحفظ.
  var fab = null;
  var tip = null;
  var INSTALL_KEY = 'ezz-install-pos';
  var rootEl = document.documentElement;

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

  function clampInstall(x, b) {
    var w = fab ? fab.getBoundingClientRect().width : 250;
    var h = fab ? fab.getBoundingClientRect().height : 110;
    var maxX = Math.max(8, window.innerWidth - w - 8);
    var maxB = Math.max(8, window.innerHeight - h - 8);
    return { x: Math.min(Math.max(8, x), maxX), b: Math.min(Math.max(8, b), maxB) };
  }

  function applyInstall(p) {
    rootEl.style.setProperty('--ezz-install-x', p.x + 'px');
    rootEl.style.setProperty('--ezz-install-y', p.b + 'px');
  }

  function savedInstall() {
    try { var v = JSON.parse(localStorage.getItem(INSTALL_KEY) || 'null'); return v && typeof v.x === 'number' ? v : null; }
    catch (e) { return null; }
  }

  function wireInstallDrag() {
    var sx = 0, sy = 0, ox = 0, ob = 0, on = false, moved = false;
    fab.addEventListener('pointerdown', function (e) {
      if (window.matchMedia('(max-width:600px)').matches) return; // الشريط بعرض الشاشة — مش بيتسحب
      if (e.target && e.target.closest && e.target.closest('button')) return;
      if (e.button !== undefined && e.button !== 0) return;
      var cs = getComputedStyle(fab);
      ox = parseFloat(cs.left) || 0;
      ob = parseFloat(cs.bottom) || 0;
      sx = e.clientX; sy = e.clientY; on = true; moved = false;
      fab.classList.add('ezz-dragging');
      if (fab.setPointerCapture) { try { fab.setPointerCapture(e.pointerId); } catch (err) {} }
    });
    fab.addEventListener('pointermove', function (e) {
      if (!on) return;
      var dx = e.clientX - sx, dy = e.clientY - sy;
      if (!moved && Math.abs(dx) + Math.abs(dy) < 6) return;
      moved = true;
      applyInstall(clampInstall(ox + dx, ob - dy));
    });
    function end() {
      if (!on) return;
      on = false;
      fab.classList.remove('ezz-dragging');
      if (!moved) return;
      var cs = getComputedStyle(fab);
      var p = clampInstall(parseFloat(cs.left) || 0, parseFloat(cs.bottom) || 0);
      applyInstall(p);
      try { localStorage.setItem(INSTALL_KEY, JSON.stringify(p)); } catch (err) {}
    }
    fab.addEventListener('pointerup', end);
    fab.addEventListener('pointercancel', end);
    window.addEventListener('resize', function () {
      var p = savedInstall();
      if (p) applyInstall(clampInstall(p.x, p.b));
    });
    var p0 = savedInstall();
    if (p0) applyInstall(clampInstall(p0.x, p0.b));
  }

  function showStrip(force) {
    if (fab && fab.parentNode) { fab.style.display = 'block'; return; }
    css();
    fab = document.createElement('div');
    fab.className = 'ezz-install-card';
    fab.setAttribute('role', 'region');
    fab.setAttribute('aria-label', 'تثبيت المكتبة');
    fab.innerHTML =
      '<span class="ezz-install-txt">تثبيت المكتبة للموبايل أو الكمبيوتر</span>' +
      '<div class="ezz-install-acts">' +
      '<button class="ezz-install-yes" type="button">موافق</button>' +
      '<button class="ezz-install-no" type="button">ليس الآن</button>' +
      '</div>';
    fab.querySelector('.ezz-install-yes').addEventListener('click', function () {
      if (deferred) {
        deferred.prompt();
        deferred.userChoice.then(function () { deferred = null; dropEntry(); remove(fab); });
        return;
      }
      showTip(isIOS
        ? '<b>تثبيت المكتبة على الآيفون</b><br>زرار المشاركة ← «إضافة إلى الشاشة الرئيسية» ← «إضافة»'
        : '<b>تثبيت المكتبة</b><br>من قائمة المتصفح: «تثبيت التطبيق» أو «إضافة إلى الشاشة الرئيسية»');
    });
    fab.querySelector('.ezz-install-no').addEventListener('click', function () {
      remember(KEY_HIDE);
      remove(fab);
      fab = null;
    });
    document.body.appendChild(fab);
    document.body.classList.add('ezz-install-open');
    // (٢ يناير ٢٠٢٧، محمد) على الموبايل الشريط بيظهر لما الزائر يوصل لآخر الصفحة
    // — عندها بس بيبقى تحته فراغ محجوز، فما بيغطيش أي نص وهو بيقرأ.
    if (window.matchMedia('(max-width:600px)').matches) {
      var nearEnd = function () {
        return window.pageYOffset + window.innerHeight >= document.documentElement.scrollHeight - 260;
      };
      var sync = function () {
        if (!fab) return;
        var on = nearEnd();
        fab.style.display = on ? 'block' : 'none';
        document.body.classList.toggle('ezz-install-open', on);
      };
      sync();
      window.addEventListener('scroll', sync, { passive: true });
      window.addEventListener('resize', sync);
    }
    wireInstallDrag();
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
