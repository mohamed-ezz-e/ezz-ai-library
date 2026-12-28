/* ============================================================
   ezz-library — shell.js v1
   وظيفتين بس: (١) fmtNum — كل رقم في الموقع يخرج من هنا.
                (٢) الـdrawer + الحالة النشطة + الإغلاق.
   لا يعتمد على أي مكتبة.
   ============================================================ */
(function () {
  'use strict';

  var AR_DIGITS = '٠١٢٣٤٥٦٧٨٩';
  var AR_THOUS = '\u066C';   /* ٬ */
  var AR_PCT = '\u066A';     /* ٪ */
  var LAT_THOUS = ',';

  function numStyle() {
    var v = getComputedStyle(document.documentElement)
      .getPropertyValue('--num-style').trim();
    return v === 'arab' ? 'arab' : 'latn';
  }

  function group(intPart) {
    return intPart.replace(/\B(?=(\d{3})+(?!\d))/g, LAT_THOUS);
  }

  /**
   * fmtNum(1342)            -> "1,342"  أو  "١٬٣٤٢"
   * fmtNum(99, {pct:true})  -> "99%"    أو  "٩٩٪"
   * fmtNum(12.5,{dec:1})    -> "12.5"   أو  "١٢٫٥"
   * opts.style يغلب --num-style
   */
  function fmtNum(n, opts) {
    opts = opts || {};
    var style = opts.style || numStyle();
    if (n === null || n === undefined || n === '') return '';
    var num = typeof n === 'number' ? n : parseFloat(String(n).replace(/[^\d.\-]/g, ''));
    if (!isFinite(num)) return String(n);

    var dec = typeof opts.dec === 'number' ? opts.dec : (num % 1 ? 2 : 0);
    var neg = num < 0;
    num = Math.abs(num);

    var fixed = num.toFixed(dec);
    var parts = fixed.split('.');
    var out = group(parts[0]) + (parts[1] ? '.' + parts[1] : '');
    if (neg) out = '-' + out;
    if (opts.pct) out += '%';

    if (style === 'arab') {
      out = out.replace(/[0-9]/g, function (d) { return AR_DIGITS[+d]; })
               .replace(/,/g, AR_THOUS)
               .replace(/\./g, '\u066B')      /* ٫ */
               .replace(/%/g, AR_PCT);
    }
    return out;
  }

  /* كل عنصر فيه data-num بيتحوّل عند التحميل وبعد أي تغيير في --num-style */
  function applyNums(root) {
    var nodes = (root || document).querySelectorAll('[data-num]');
    for (var i = 0; i < nodes.length; i++) {
      var el = nodes[i];
      if (el.dataset.numDone === '1' && !el.dataset.numDirty) continue;
      var raw = el.getAttribute('data-num-value') || el.getAttribute('data-num');
      var dec = el.getAttribute('data-num-dec');
      var pct = el.getAttribute('data-num-pct') === '1';
      el.textContent = fmtNum(raw, { dec: dec === null ? undefined : +dec, pct: pct });
      el.dataset.numDone = '1';
      delete el.dataset.numDirty;
    }
  }

  function setNumStyle(style) {
    document.documentElement.style.setProperty('--num-style', style === 'arab' ? 'arab' : 'latn');
    var nodes = document.querySelectorAll('[data-num]');
    for (var i = 0; i < nodes.length; i++) nodes[i].dataset.numDirty = '1';
    applyNums(document);
  }

  /* ---------- الـdrawer ---------- */
  function initDrawer() {
    var btn = document.getElementById('shellNavBtn') || document.getElementById('menuBtn');
    var nav = document.getElementById('nav');
    if (!btn || !nav) return;

    var scrim = document.querySelector('.nav-scrim');
    if (!scrim) {
      scrim = document.createElement('div');
      scrim.className = 'nav-scrim';
      document.body.appendChild(scrim);
    }

    function setOpen(open) {
      document.body.classList.toggle('nav-open', open);
      /* «المزيد» في الدرج لازم يبقى مفتوح، وإلا <details> المقفول بيطلع صندوق بارتفاع ٠
         واللينكات بترسم برّه منطقة تمرير الدرج → آخر ٦ لينكات مش بتوصل. */
      var mores = document.querySelectorAll('.nav-more');
      for (var i = 0; i < mores.length; i++) {
        if (open) mores[i].setAttribute('open', ''); else mores[i].removeAttribute('open');
      }
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      if (open) {
        var first = nav.querySelector('a');
        nav.tabIndex = -1;
        nav.focus({ preventScroll: true });
      } else {
        btn.focus({ preventScroll: true });
      }
    }
    function isOpen() { return document.body.classList.contains('nav-open'); }

    btn.addEventListener('click', function () { setOpen(!isOpen()); });
    scrim.addEventListener('click', function () { setOpen(false); });
    nav.addEventListener('click', function (e) {
      if (e.target && e.target.tagName === 'A') setOpen(false);
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && isOpen()) setOpen(false);
    });
    window.addEventListener('resize', function () {
      if (window.innerWidth >= 1200 && isOpen()) setOpen(false);
    });
  }

  /* ---------- الحالة النشطة ---------- */
  function markCurrent() {
    var path = location.pathname.replace(/\/index\.html$/, '/').replace(/\.html$/, '');
    var links = document.querySelectorAll('#nav a[href]');
    for (var i = 0; i < links.length; i++) {
      var href = links[i].getAttribute('href').replace(/\/index\.html$/, '/').replace(/\.html$/, '');
      if (href === '/' || href === '') continue;
      if (path === href || (href !== '/' && path.indexOf(href) === 0)) {
        links[i].setAttribute('aria-current', 'page');
      }
    }
  }

  /* البراند من الصفحة: <body data-brand-title="..." data-brand-sub="...">
     الافتراضي في الهيدر هو «مكتبة عز للذكاء الاصطناعي». كل مكتبة داخلية بتكتب اسمها. */
  function applyBrand() {
    var t = document.body.getAttribute('data-brand-title');
    var s = document.body.getAttribute('data-brand-sub');
    var bt = document.getElementById('brandTitle');
    var bs = document.getElementById('brandSub');
    if (bt && t) {
      var safe = t.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
      bt.innerHTML = safe.replace(/عز/g, '<span class="gold">عز</span>');
    }
    if (bs && s) bs.textContent = s;
  }

  function boot() {
    applyNums(document);
    applyBrand();
    initDrawer();
    markCurrent();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }

  window.fmtNum = fmtNum;
  window.setNumStyle = setNumStyle;
})();
