/* ============================================================================
   hdr3.js — نسخة ٢٩ ديسمبر ٢٠٢٦: تثبيت «مكتبة الأدب» في الشريط
   التغيير سطرين بس، والباقي زي اللايف بالحرف:
     ١) مفتاح ترجمة navLit = 'Literature Library' (الوضع الإنجليزي).
     ٢) في buildNav: أي رابط data-i18n="navLit" يتضاف لقائمة keep
        بدل ما يترحّل جوّه «المزيد».
   مفيش أي رابط تاني خرج من الشريط. الترتيب الناتج، مقيس على اللايف:
     الرئيسية · استكشف المكتبات · البحث الشامل · مسارات التعلم ·
     بوابة الفرص · مكتبة الأدب · المفضلة · المزيد
   ========================================================================== */
/* ===== الشريط العلوي المضغوط (بلوك ١ في خطة 3.0) =====
 بيشتغل على الهيدر الموجود نفسه: مابيحذفش أي رابط من الـHTML (الزوار والمحرّكات
 بيلاقوا كل الروابط زي ما هي)، بس بينقل الروابط الثانوية جوّه «المزيد»،
 وبيضيف «البحث الشامل» و«مسارات التعلم» وزر الوضع الليلي.
 لو الجافاسكريبت متعطّل: القوائم القديمة تفضل ظاهرة كلها زي الأول — مفيش رابط بيضيع. */
(function () {
 var SEARCH_HREF = '/search-advanced.html';
 var PATHS_HREF = '/paths.html';
 // قاموس الهيدر كامل: صفحات كتير بتحمّل hdr3.js من غير app.js، فكانت روابط
 // النافبار تفضل عربي في الوضع الإنجليزي (اتكشف في مصفوفة الفحص ٢٨ ديسمبر).
 var EN = {
 nav0: 'Home', nav1: 'Libraries', nav2: 'Newest', navNew: "What's new",
 navIsl: 'Islamic Library', nav3: 'Favorites', nav4: 'About', navWhy: 'Why Ezz',
 navCompare: 'Compare', navOpps: 'Opportunities', navCatalog: 'Full catalog',
 navLaws: 'Laws', navEdu: 'Educational library', navFav: 'Favorites',
 navLibs: 'Explore libraries', navLit: 'Literature Library', navSearchAll: 'Full search',
 navPaths: 'Learning paths', navMore: 'More', skip: 'Skip to content'
 };

 function isEn() { return document.documentElement.lang === 'en'; }
 function txt(ar, key) { return isEn() && EN[key] ? EN[key] : ar; }

 function mkLink(href, label, key) {
 var a = document.createElement('a');
 a.href = href;
 a.textContent = label;
 if (key) a.setAttribute('data-i18n', key);
 return a;
 }

 function translateNav(root) {
 if (!isEn()) return;
 var els = [].slice.call(root.querySelectorAll('[data-i18n]'));
 var skip = document.querySelector('.skip[data-i18n]');
 if (skip) els.push(skip);
 els.forEach(function (a) {
 var k = a.getAttribute('data-i18n');
 if (EN[k]) a.textContent = EN[k];
 });
 }

 function currentPath() { return location.pathname.replace(/\/+$/, '') || '/'; }

 function buildNav(nav) {
 var links = [].slice.call(nav.children).filter(function (n) { return n.tagName === 'A'; });
 if (links.length < 4) return; // قائمة قصيرة أصلًا مش محتاجة طى

 var isRoot = !!nav.querySelector('[data-i18n]');
 var byKey = {};
 links.forEach(function (a) { var k = a.getAttribute('data-i18n'); if (k) byKey[k] = a; });

 var keep = [], rest = [], fav = null;
 if (isRoot) {
 if (byKey.nav0) keep.push(byKey.nav0);
 if (byKey.nav1) {
 byKey.nav1.textContent = txt('استكشف المكتبات', 'navLibs');
 byKey.nav1.setAttribute('data-i18n', 'navLibs');
 keep.push(byKey.nav1);
 }
 if (byKey.navFav) fav = byKey.navFav;
 links.forEach(function (a) {
 if (keep.indexOf(a) > -1 || a === fav) return;
 if (a.getAttribute('data-i18n') === 'navOpps') { keep.push(a); return; }
 if (a.getAttribute('data-i18n') === 'navLit') { keep.push(a); return; }
 rest.push(a);
 });
 } else {
 keep = links.slice(0, 3);
 links.forEach(function (a) {
 if (keep.indexOf(a) > -1) return;
 if (a.className && /\bnav-fav\b/.test(a.className)) { fav = a; return; }
 rest.push(a);
 });
 }

 var searchA = mkLink(SEARCH_HREF, txt('البحث الشامل', 'navSearchAll'), 'navSearchAll');
 var pathsA = mkLink(PATHS_HREF, txt('مسارات التعلم', 'navPaths'), 'navPaths');
 if (currentPath() === '/search-advanced.html') searchA.setAttribute('aria-current', 'page');
 if (currentPath() === '/paths.html') pathsA.setAttribute('aria-current', 'page');

 // ترتيب: الأساسية · البحث الشامل · مسارات التعلم · المفضلة · المزيد
 var order = [];
 if (isRoot) {
 keep.forEach(function (a) {
 order.push(a);
 if (a.getAttribute('data-i18n') === 'navLibs') { order.push(searchA, pathsA); }
 });
 if (order.indexOf(searchA) === -1) order.push(searchA, pathsA);
 } else {
 order = keep.concat([searchA, pathsA]);
 }
 if (fav) order.push(fav);

 var frag = document.createDocumentFragment();
 order.forEach(function (a) { frag.appendChild(a); });

 if (rest.length) {
 var more = document.createElement('div');
 more.className = 'nav-more';
 var btn = document.createElement('button');
 btn.type = 'button';
 btn.className = 'nav-more-btn';
 btn.setAttribute('aria-expanded', 'false');
 btn.setAttribute('aria-haspopup', 'true');
 btn.innerHTML = ' ' + txt('المزيد', 'navMore') + ' ▾ ';
 var panel = document.createElement('div');
 panel.className = 'nav-more-panel';
 panel.setAttribute('role', 'group');
 panel.setAttribute('aria-label', txt('روابط إضافية', 'navMore'));
 rest.forEach(function (a) {
 a.removeAttribute('style');
 panel.appendChild(a);
 });
 more.appendChild(btn);
 more.appendChild(panel);
 frag.appendChild(more);

 var close = function () { more.setAttribute('data-open', '0'); btn.setAttribute('aria-expanded', 'false'); };
 var open = function () { more.setAttribute('data-open', '1'); btn.setAttribute('aria-expanded', 'true'); };
 btn.addEventListener('click', function (e) {
 e.preventDefault();
 if (more.getAttribute('data-open') === '1') { close(); } else { open(); }
 });
 document.addEventListener('click', function (e) { if (!more.contains(e.target)) close(); });
 document.addEventListener('keydown', function (e) { if (e.key === 'Escape') { close(); btn.blur(); } });
 panel.addEventListener('click', function (e) { if (e.target.tagName === 'A') close(); });
 }

 // التحديد (aria-current) على الصفحة الحالية بس — مش موروث من شريط الصفحة القديم
 var norm = function (p) {
 return (p || '/').replace(/\/index\.html$/, '/').replace(/\.html$/, '').replace(/\/+$/, '') || '/';
 };
 var here = norm(location.pathname);
 order.forEach(function (a) {
 var href = a.getAttribute('href') || '';
 if (href.indexOf('#') > -1) { a.removeAttribute('aria-current'); return; }
 var path;
 try { path = new URL(a.href, location.href).pathname; } catch (e) { return; }
 if (norm(path) === here) { a.setAttribute('aria-current', 'page'); }
 else { a.removeAttribute('aria-current'); }
 });

 nav.textContent = '';
 nav.appendChild(frag);
 nav.setAttribute('data-hdr3', '1');
 }

 function buildThemeBtn(hdr) {
 var acts = hdr.querySelector('.hdr-actions');
 if (!acts || acts.querySelector('.theme-btn')) return;
 var b = document.createElement('button');
 b.type = 'button';
 b.className = 'theme-btn';
 b.setAttribute('aria-label', 'الوضع الليلي');
 b.setAttribute('title', 'الوضع الليلي');
 b.setAttribute('aria-pressed', document.documentElement.getAttribute('data-theme') === 'dark' ? 'true' : 'false');
 b.innerHTML = ' ◐ ';
 b.addEventListener('click', function () {
 var panelBtn = document.querySelector('[data-act="theme"]');
 if (panelBtn) {
 panelBtn.click(); // بيستخدم نفس منطق أدوات العرض والتخزين
 } else {
 var dark = document.documentElement.getAttribute('data-theme') === 'dark';
 if (dark) { document.documentElement.removeAttribute('data-theme'); }
 else { document.documentElement.setAttribute('data-theme', 'dark'); }
 try {
 var s = JSON.parse(localStorage.getItem('ezz.a11y') || '{}') || {};
 s.theme = dark ? '' : 'dark';
 localStorage.setItem('ezz.a11y', JSON.stringify(s));
 } catch (e) { /* التخزين ممنوع — بنكمل */ }
 }
 b.setAttribute('aria-pressed', document.documentElement.getAttribute('data-theme') === 'dark' ? 'true' : 'false');
 });
 acts.insertBefore(b, acts.firstChild);
 }

 /* (٢ يناير ٢٠٢٧، main) صفحات الكتالوج مكانش فيها زرار قائمة خالص: الـnav
    كان ظاهر مفتوح على الموبايل ومفيش طريقة تقفله. الزرار بيتصنع هنا لو مش
    موجود، وبيفتح/يقفل .nav بنفس سلوك باقي الصفحات (aria-expanded + .open). */
 function ensureMenuBtn(hdr, nav) {
 if (!nav || hdr.querySelector('.menu-btn')) return;
 var b = document.createElement('button');
 b.className = 'icon-btn menu-btn';
 b.type = 'button';
 b.setAttribute('aria-label', 'القائمة');
 b.setAttribute('aria-expanded', 'false');
 b.setAttribute('aria-controls', 'nav');
 b.textContent = '\u2630';
 b.addEventListener('click', function () {
 var open = nav.classList.toggle('open');
 b.setAttribute('aria-expanded', open ? 'true' : 'false');
 });
 var acts = hdr.querySelector('.hdr-actions') || hdr.querySelector('.hdr-in');
 if (acts) acts.insertBefore(b, acts.firstChild);
 }

 function run() {
 var hdr = document.querySelector('header.hdr');
 if (!hdr) return;
 var nav = hdr.querySelector('nav.nav');
 ensureMenuBtn(hdr, nav);
 if (nav && !nav.getAttribute('data-hdr3')) buildNav(nav);
 translateNav(hdr);
 buildThemeBtn(hdr);
 hideOnScroll(hdr);
 }

 /* (١ يناير ٢٠٢٧، main) على الموبايل: الشريط يختفي مع النزول ويرجع مع الطلوع.
    السبب: مربع البحث (أول حاجة الزائر بيعملها) كان بيعدّي تحت الشريط الثابت
    فيبان مقطوع من فوق. نفس منطق شريط أدوات العرض في a11y.js. */
 function hideOnScroll(hdr) {
   if (window.innerWidth > 480) return;
   var lastY = window.pageYOffset || 0, ticking = false;
   window.addEventListener('scroll', function () {
     if (ticking) return; ticking = true;
     requestAnimationFrame(function () {
       var y = window.pageYOffset || 0, d = y - lastY;
       var openPanel = hdr.querySelector('.nav-more[data-open="1"]');
       if (openPanel || y < 90) hdr.removeAttribute('data-hide');
       else if (d > 6) hdr.setAttribute('data-hide', '1');
       else if (d < -6) hdr.removeAttribute('data-hide');
       lastY = y; ticking = false;
     });
   }, { passive: true });
 }

 if (document.readyState === 'loading') { document.addEventListener('DOMContentLoaded', run); }
 else { run(); }
})();
