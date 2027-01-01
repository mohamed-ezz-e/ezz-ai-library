/* i18n.js — تبديل اللغة لكل صفحة (٢٨ ديسمبر ٢٠٢٦) */
(function () {
  'use strict';
  var KEY = 'ezz_lang';
  var DICT = {
  skip: 'Skip to content',
  brand: 'Ezz Digital Library with AI',
  heroFree: 'Free of charge · no subscription, no fees',
  brandSub: '',
  nav0: 'Home',
  nav1: 'Libraries',
  nav2: 'Newest',
  navNew: "What's new",
  navIsl: "Islamic Library",
  nav3: 'Favorites',
  nav4: 'About',
  navWhy: 'Why Ezz',
  navCompare: 'Compare',
  navOpps: 'Opportunities',
  navClosing: 'Closing soon',
  navCatalog: 'Full catalog',
  navLaws: 'Laws',
  navEdu: 'Educational library',
  navFav: 'Favorites ',
  navLibs: 'Explore libraries',
  navSearchAll: 'Full search',
  navPaths: 'Learning paths',
  navMore: 'More',
  footTag: 'Knowledge is power.. and AI is your gateway to the future.',
  footSections: 'Library sections',
  footLinks: 'Links',
  search: 'Search',
  newest: 'Newest',
  favorites: 'Favorites',
  about: 'About',
  admin: 'Admin panel',
  rights: 'All rights reserved',
  lastUpdate: 'Links last checked',
  footDesc: 'An Arabic digital library of real, free resources across specialist libraries and sections, with links verified regularly.',
  kicker: 'Arabic digital library · completely free',
  h1: 'Ezz Digital Library with AI',
  tagline: 'Knowledge is available to everyone',
  heroSub: 'Knowledge is power, and AI is your gateway to the future. Real resources and verified links across specialist libraries and gateways, on phone or desktop.',
  searchBtn: 'Search',
  heroSuggest: 'Suggest a resource or report a link',
  heroExplore: 'Explore the libraries',
  heroStart: 'Start your learning journey',
  seeAll: 'See all',
  todayTitle: "Today's newest additions",
  todaySub: 'Everything added to the library, with its date.',
  todayAll: 'All additions',
  ctaSuggest: 'Suggest a resource',
  ctaReport: 'Report a broken link',
  statRes: 'resources across specialist libraries',
  statLibs: 'libraries',
  statSub: 'sub-categories',
  statFree: 'free in the main library',
  secTitle: 'Libraries',
  secSub: 'Specialist libraries, each with its own page and its own verified records.',
  pbPathsT: 'Ready-made paths',
  pbPathsD: 'Three practical step-by-step paths, each step linked to a card already in the catalog.',
  pbPathsM: '3 paths · 6 steps each',
  pbStudT: 'Studies & research library',
  pbStudD: 'Five fields and fifteen gateways: free books, theses, journals and research tools.',
  pbStudM: '5 fields · 15 gateways',
  featTitle: 'Featured tools',
  featSub: 'Stable, tried tools for work, study and production.',
  newTitle: 'Newest additions',
  newSub: 'The latest resources added and link-checked.',
  freeTitle: 'Completely free',
  freeSub: 'No sign-up and no bank card.',
  aiTitle: 'Selected AI tools',
  aiSub: 'Tools we marked as featured after reviewing their link.',
  oppTitle: 'Grants, opportunities and training',
  oppSub: 'Open grants, courses and jobs, each linked to its source and review date.',
  begTitle: 'Beginners and seniors corner',
  begSub: 'An easy start for beginners, and real services for older people who need help.',
  begTitle1: 'If you are a beginner',
  begSub1: 'Start with an ordered path and fully free Arabic content, no sign-up, no card.',
  begTitle2: 'If you help an older person',
  begSub2: 'Government and community services with their source: pensions, care, seniors clubs.',
  resTitle: 'Academic references',
  resSub: 'Open databases, citation and statistics tools.',
  popTitle: 'Most used',
  popSub: 'The tools you open most on this device.',
  ctaTitle: 'Help the library grow',
  ctaSub: 'Send us a useful free tool or a broken link and we will review it.',
  ctaBtn: 'Suggest a resource'
  };
  function stored() { try { var v = localStorage.getItem(KEY); return v ? JSON.parse(v) : null; } catch (e) { return null; } }
  function save(v) { try { localStorage.setItem(KEY, JSON.stringify(v)); } catch (e) {} }
  function apply() {
    var en = stored() === 'en';
    var de = document.documentElement;
    de.lang = en ? 'en' : 'ar';
    de.dir = en ? 'ltr' : 'rtl';
    var els = [].slice.call(document.querySelectorAll('[data-i18n]'));
    els.forEach(function (el) {
      var k = el.getAttribute('data-i18n');
      if (!DICT[k]) return;
      if (!el._ar) el._ar = el.innerHTML;
      var v = en ? DICT[k] : el._ar;
      // بعض القيم فيها وسم (زي h1: مكتبة <span>عز</span>) — textContent كان
      // بيطبع الوسم حرفيًا على الشاشة في الوضع الإنجليزي.
      // عربي: رجّع الـmarkup الأصلي زي ما هو (فيه <span class="en-sub"> الترجمة).
      // إنجليزي: قيمة فيها وسم تتحقن كـHTML، وإلا نص عادي.
      if (!en) el.innerHTML = v;
      else if (/[<&]/.test(v)) el.innerHTML = v;
      else el.textContent = v;
    });
    // اسم واحد مرة واحدة: العنوان الفرعي الإنجليزي مخفي في الوضعين (JS، مش CSS
    // بس — القاعدة كانت بتتغلّب في بعض الصفحات).
    [].slice.call(document.querySelectorAll('.h1en')).forEach(function (e) {
      e.style.display = 'none';
      e.setAttribute('aria-hidden', 'true');
    });
    // شريط «أدوات العرض» بيتبني من a11y.js بنص عربي ثابت — نترجمه هنا.
    // a11y.js بيبني الزر بعد i18n في بعض الصفحات — فبنعيد المحاولة بعد البناء.
    var _a11y = function () {
      [].slice.call(document.querySelectorAll('.a11y-toggle')).forEach(function (e) {
        e.textContent = en ? 'Display tools' : 'أدوات العرض';
      });
      [].slice.call(document.querySelectorAll('.h1en')).forEach(function (e) {
        e.style.display = 'none'; e.setAttribute('aria-hidden', 'true');
      });
    };
    _a11y(); setTimeout(_a11y, 300); setTimeout(_a11y, 1200);
    var btn = document.getElementById('langBtn');
    if (btn) {
      // (١ يناير ٢٠٢٧) كان «ع» لوحده — بيطلع نقطة مش مقروءة على الموبايل.
      // دلوقتي النص بيقول اللغة اللي هتروح لها بالنص الكامل.
      btn.textContent = en ? 'عربي' : 'EN';
      btn.setAttribute('aria-label', en ? 'التبديل إلى العربية' : 'Switch to English');
      btn.setAttribute('title', en ? 'التبديل إلى العربية' : 'Switch to English');
      btn.setAttribute('lang', en ? 'ar' : 'en');
    }
  }
  function wire() {
    var btn = document.getElementById('langBtn');
    if (btn && !btn._i18n) {
      btn._i18n = true;
      btn.addEventListener('click', function () { save(stored() === 'en' ? 'ar' : 'en'); apply(); });
    }
  }
  function init() {
    apply(); wire();
    // صفحات زي /opps بتعيد ضبط lang بعد التحميل (سكربت الصفحة نفسها)، فالتبديل
    // كان بيرجع عربي. بنعيد التطبيق بعد load وبعد لحظة.
    window.addEventListener('load', apply);
    setTimeout(apply, 400);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
  window.__ezzI18n = { apply: apply, wire: wire };
})();
