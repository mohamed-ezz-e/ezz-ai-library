
/* --- المشاركة: أزرار العلامات الرسمية (واتساب · تليجرام · إيميل) ---
   النسخة دي مكررة في app.js وcatalog/assets/catalog.js عن قصد: كل رينديرر بيشيل نسخته،
   زي باقي القوالب في المشروع، عشان أي أداة جديدة تاخد الأزرار أوتوماتيك من غير تعديل صفحات. */
var SHARE_BRAND = 'مكتبة عز للذكاء الاصطناعي';
/* ختم المكتبة: بيتكتب جوه أي ملف بيطلع من الموقع (زي ملف المفضلة) — الاسم
   والرابط، عشان الملف لما يتنقل يفضل معروف مصدره. بوابة check_download_stamps
   بتقرا الرابط ده من الملف، فممنوع يتشال. */
var STAMP_URL = 'https://ezz-library.pages.dev';
function shareBlock(name, url) {
  var page; try { page = new URL(url || location.pathname, location.origin).href; } catch (e) { page = location.href; }
  var text = (name ? name + ' — ' : '') + SHARE_BRAND;
  var msg = text + '\n' + page;
  var wa = 'https://wa.me/?text=' + encodeURIComponent(msg);
  var tg = 'https://t.me/share/url?url=' + encodeURIComponent(page) + '&text=' + encodeURIComponent(text);
  var em = 'mailto:?subject=' + encodeURIComponent(text) + '&body=' + encodeURIComponent(msg);
  return '<div class="share">'
    + '<span class="share-h">شارك عبر</span>'
    + '<a class="share-btn wa" href="' + wa + '" target="_blank" rel="noopener noreferrer" aria-label="مشاركة على واتساب" title="واتساب">'
    + '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="currentColor" d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z"/></svg></a>'
    + '<a class="share-btn tg" href="' + tg + '" target="_blank" rel="noopener noreferrer" aria-label="مشاركة على تليجرام" title="تليجرام">'
    + '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="currentColor" d="M11.944 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0a12 12 0 0 0-.056 0zm4.962 7.224c.1-.002.321.023.465.14a.506.506 0 0 1 .171.325c.016.093.036.306.02.472-.18 1.898-.962 6.502-1.36 8.627-.168.9-.499 1.201-.82 1.23-.696.065-1.225-.46-1.9-.902-1.056-.693-1.653-1.124-2.678-1.8-1.185-.78-.417-1.21.258-1.91.177-.184 3.247-2.977 3.307-3.23.007-.032.014-.15-.056-.212s-.174-.041-.249-.024c-.106.024-1.793 1.14-5.061 3.345-.48.33-.913.49-1.302.48-.428-.008-1.252-.241-1.865-.44-.752-.245-1.349-.374-1.297-.789.027-.216.325-.437.893-.663 3.498-1.524 5.83-2.529 6.998-3.014 3.332-1.386 4.025-1.627 4.476-1.635z"/></svg></a>'
    + '<a class="share-btn em" href="' + em + '" aria-label="مشاركة عبر الإيميل" title="إيميل">'
    + '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><rect x="2.5" y="5" width="19" height="14" rx="2.5" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M3.2 6.4 12 13l8.8-6.6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg></a>'
    + '</div>';
}
/* مكتبة عز للذكاء الاصطناعي — app.js */
(function () {
  'use strict';
  var FAV_KEY = 'ezz_favs_v1', USE_KEY = 'ezz_uses_v1', LANG_KEY = 'ezz_lang';

  function $(s, c) { return (c || document).querySelector(s); }
  function $$(s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); }
  function store(k, v) { try { if (v === undefined) { var r = localStorage.getItem(k); return r ? JSON.parse(r) : null; } localStorage.setItem(k, JSON.stringify(v)); } catch (e) { return null; } }
  function norm(s) {
    if (window.EzzAR) return window.EzzAR.normalize(s);
    return String(s || '').toLowerCase()
      .replace(/[\u064B-\u0652\u0670\u0640]/g, '')
      .replace(/[أإآٱ]/g, 'ا').replace(/ى/g, 'ي').replace(/ؤ/g, 'و').replace(/ئ/g, 'ي').replace(/ة/g, 'ه')
      .replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
  }
  function toast(msg) {
    var t = $('#toast'); if (!t) return;
    t.textContent = msg; t.classList.add('show');
    clearTimeout(t._h); t._h = setTimeout(function () { t.classList.remove('show'); }, 2200);
  }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }

  /* ---------- favorites ---------- */
  var favs = store(FAV_KEY) || [];
  function isFav(id) { return favs.indexOf(id) > -1; }
  function syncFavButtons() {
    $$('[data-fav]').forEach(function (b) {
      var on = isFav(b.getAttribute('data-fav'));
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
      b.title = on ? 'إزالة من المفضلة' : 'إضافة للمفضلة';
    });
    var c = $('#favCount'); if (c) c.textContent = favs.length;
  }
  document.addEventListener('click', function (e) {
    var b = e.target.closest ? e.target.closest('[data-fav]') : null;
    if (b) {
      e.preventDefault();
      var id = b.getAttribute('data-fav');
      if (isFav(id)) { favs = favs.filter(function (x) { return x !== id; }); toast('تم الحذف من المفضلة'); }
      else { favs.push(id); toast('تمت الإضافة للمفضلة ★'); }
      store(FAV_KEY, favs); syncFavButtons(); if (window.EzzSync) window.EzzSync.push(favs);
      if (document.body.getAttribute('data-page') === 'favorites') renderFavorites();
      return;
    }
    var open = e.target.closest ? e.target.closest('.js-open') : null;
    if (open) {
      var card = open.closest('[data-id]');
      if (card) {
        var uses = store(USE_KEY) || {};
        var id2 = card.getAttribute('data-id');
        uses[id2] = (uses[id2] || 0) + 1;
        store(USE_KEY, uses);
      }
    }
  });

  /* ---------- language ---------- */
  var I18N = {
    skip: 'Skip to content', brand: 'Ezz Digital Library with AI', brandSub: '', heroFree: 'Free of charge · no subscription, no fees',
    nav0: 'Home', nav1: 'Libraries', nav2: 'Newest', navNew: "What's new", navIsl: "Islamic Library", nav3: 'Favorites', nav4: 'About', navWhy: 'Why Ezz', navCompare: 'Compare', navOpps: 'Opportunities', navCatalog: 'Full catalog', navLaws: 'Laws', navEdu: 'Educational library', navFav: 'Favorites ', navLibs: 'Explore libraries', navSearchAll: 'Full search', navPaths: 'Learning paths', navMore: 'More',
    navLit: "Literature Library",
    footTag: 'Knowledge is power.. and AI is your gateway to the future.',
    footSections: 'Library sections', footLinks: 'Links', search: 'Search', newest: 'Newest',
    favorites: 'Favorites', about: 'About', admin: 'Admin panel', rights: 'All rights reserved',
    lastUpdate: 'Links last checked',
    footDesc: 'An Arabic digital library of real, free resources across specialist libraries and sections, with links verified regularly.',
    kicker: 'Arabic digital library · completely free',
    h1: 'Ezz Digital Library with AI', tagline: 'Knowledge is available to everyone',
    heroSub: 'Knowledge is power, and AI is your gateway to the future. Real resources and verified links across specialist libraries and gateways, on phone or desktop.',
    searchBtn: 'Search', heroSuggest: 'Suggest a resource or report a link',
    heroExplore: 'Explore the libraries', heroStart: 'Start your learning journey',
    seeAll: 'See all', todayTitle: "Today's newest additions",
    todaySub: 'Everything added to the library, with its date.', todayAll: 'All additions',
    ctaSuggest: 'Suggest a resource', ctaReport: 'Report a broken link',
 statRes: 'resources across specialist libraries', statLibs: 'libraries', statSub: 'sub-categories', statFree: 'free in the main library',
    secTitle: 'Libraries', secSub: 'Specialist libraries, each with its own page and its own verified records.',
    pbPathsT: 'Ready-made paths', pbPathsD: 'Three practical step-by-step paths, each step linked to a card already in the catalog.', pbPathsM: '3 paths · 6 steps each',
    pbStudT: 'Studies & research library', pbStudD: 'Five fields and fifteen gateways: free books, theses, journals and research tools.', pbStudM: '5 fields · 15 gateways',
    featTitle: 'Featured tools', featSub: 'Stable, tried tools for work, study and production.',
    newTitle: 'Newest additions', newSub: 'The latest resources added and link-checked.',
    freeTitle: 'Completely free', freeSub: 'No sign-up and no bank card.',
    aiTitle: 'Selected AI tools', aiSub: 'Tools we marked as featured after reviewing their link.',
    oppTitle: 'Grants, opportunities and training', oppSub: 'Open grants, courses and jobs, each linked to its source and review date.',
    begTitle: 'Beginners and seniors corner', begSub: 'An easy start for beginners, and real services for older people who need help.',
    begTitle1: 'If you are a beginner', begSub1: 'Start with an ordered path and fully free Arabic content, no sign-up, no card.',
    begTitle2: 'If you help an older person', begSub2: 'Government and community services with their source: pensions, care, seniors clubs.',
    resTitle: 'Academic references', resSub: 'Open databases, citation and statistics tools.',
    popTitle: 'Most used', popSub: 'The tools you open most on this device.',
    ctaTitle: 'Help the library grow', ctaSub: 'Send us a useful free tool or a broken link and we will review it.',
    ctaBtn: 'Suggest a resource',
    backupTitle: 'Back up your favorites',
    backupHint: 'Export your favorites to a small file and import it on another device or browser. The file holds the saved resource IDs only — no name, no email, no personal data.',
    favExport: 'Export favorites file',
    favImport: 'Import a file'
  };
  var PH = { searchPh: 'Search by tool, book or course…' };
  var lang = store(LANG_KEY) || 'ar';
  function applyLang() {
    var en = lang === 'en';
    document.documentElement.lang = en ? 'en' : 'ar';
    document.documentElement.dir = en ? 'ltr' : 'rtl';
    $$('[data-i18n]').forEach(function (el) {
      var k = el.getAttribute('data-i18n');
      if (!el._ar) el._ar = el.innerHTML;
      var v = en ? I18N[k] : null;
      el.innerHTML = v == null ? el._ar : v;
    });
    $$('[data-i18n-ph]').forEach(function (el) {
      if (!el._ph) el._ph = el.getAttribute('placeholder');
      el.setAttribute('placeholder', en ? (PH[el.getAttribute('data-i18n-ph')] || el._ph) : el._ph);
    });
    $$('.rcard h3').forEach(function (h) {
      var ar = h.getAttribute('data-ar'), e = h.getAttribute('data-en');
      if (!ar) return;
      h.innerHTML = esc(en ? e : ar) + '<small>' + esc(en ? ar : e) + '</small>';
    });
    var btn = $('#langBtn'); if (btn) btn.textContent = en ? 'ع' : 'EN';
  }

  /* ---------- cards ---------- */
  function cardHTML(r) {
    var free = r.f === 'مجاني بالكامل' ? 'free' : 'plan';
    var n = lang === 'en' ? r.e : r.n, sub = lang === 'en' ? r.n : r.e;
    return '<article class="rcard" data-id="' + esc(r.id) + '"' +
      ' data-name="' + esc(norm(r.n + ' ' + r.e + ' ' + r.d)) + '"' +
      ' data-sub="' + esc(r.c) + '" data-free="' + esc(r.f) + '" data-sign="' + (r.su === true ? 1 : r.su === false ? 0 : '') + '"' +
      ' data-lang="' + esc(r.l) + '" data-type="' + esc(r.t) + '"' +
      ' data-host="' + esc(hostOf(r.u)) + '">' +
      '<div class="rcard-top"><h3 data-ar="' + esc(r.n) + '" data-en="' + esc(r.e) + '">' + esc(n) + '<small>' + esc(sub) + '</small></h3></div>' +
      '<p>' + esc(r.d) + '</p>' +
      srcLine(r) +
      '<div class="tags"><span class="tag ' + free + '">' + esc(r.f) + '</span>' +
      /* (٣١ ديسمبر ٢٠٢٦) الشارة من signup_required المسجّل بس: «بدون تسجيل» كانت
         بتظهر على ٤٦١ سجل، ٤٤٤ منهم القيمة عندهم مش معروفة و١٥ بيتناقضوا معاها.
         مفيش بيانات = مفيش شارة، مش وعد للزائر بحاجة مش متأكدين منها. */
      (r.su === true ? '<span class="tag sign">يحتاج تسجيل</span>' : r.su === false ? '<span class="tag">بدون تسجيل</span>' : '') +
      '<span class="tag">' + esc(r.t) + '</span><span class="tag">' + esc(r.l) + '</span>' +
      (r.lic ? '<a class="tag" href="' + esc(r.licu) + '" target="_blank" rel="noopener noreferrer nofollow" title="الترخيص متحقق من مصدره">الترخيص: ' + esc(r.lic) + '</a>' : '') +
      (r.hot ? '<span class="tag hot">مميز</span>' : '') + '</div>' +
      (r.ff ? '<div class="ffacts">' +
        '<b>المجاني فعليًا:</b> ' + esc(r.ff.free || '') +
        (r.ff.quality ? ' · <b>أقصى جودة/مدة:</b> ' + esc(r.ff.quality) : '') +
        ' · <b>علامة مائية:</b> ' + (r.ff.wm === true ? 'موجودة' : r.ff.wm === false ? 'مفيش' : 'مش مذكورة') +
        ' · <b>استخدام تجاري:</b> ' + (r.ff.comm === true ? 'مسموح' : r.ff.comm === false ? 'ممنوع' : 'مش مذكور') +
        (r.ff.src ? ' · <a href="' + esc(r.ff.src) + '" target="_blank" rel="noopener noreferrer nofollow">مصدر البيانات</a>' : '') +
        '</div>' : '') +
      (!r.ff && r.terms ? '<div class="ffacts"><b>الشروط المجانية الحقيقية:</b> ' + esc(r.terms) + '</div>' : '') +
      (r.alt ? '<div class="alt-free">' + (r.alt.kind === 'cert' ? 'البديل المجاني للتعلم والتحضير: ' : 'البديل المجاني: ') + '<a href="' + esc(r.alt.u) + '" target="_blank" rel="noopener noreferrer">' + esc(r.alt.n) + '</a>' + (r.alt.kind === 'cert' ? ' — الشهادة نفسها برسوم' : '') + '</div>' : (r.alt_none ? '<div class="alt-free none">مفيش بديل مجاني مباشر</div>' : '')) +
      (r.dn ? '<div class="dead-note">الرابط الأصلي متوقف — استخدم النسخة المؤرشفة</div>' : '') +
      '<div class="rcard-foot"><a class="btn btn-primary js-open" href="' + esc(r.u) + '" target="_blank" rel="noopener noreferrer">فتح المصدر ↗</a>' +
      (r.arch ? '<a class="btn btn-arch" href="' + esc(r.arch) + '" target="_blank" rel="noopener noreferrer" title="نسخة محفوظة على أرشيف الإنترنت">نسخة مؤرشفة</a>' : '') +
      shareBlock(r.n, r.id ? (location.origin + '/r/' + r.id) : (location.origin + location.pathname)) +
      '<button class="fav" type="button" aria-pressed="' + (isFav(r.id) ? 'true' : 'false') + '" aria-label="إضافة للمفضلة" data-fav="' + esc(r.id) + '">★</button></div></article>';
  }

  /* «المصدر (النطاق)»: النطاق من رابط المورد نفسه. مش «ناشر» — إحنا مش بنعرف الناشر. */
  function hostOf(u) {
    try { return new URL(u, location.href).hostname.replace(/^www\./, ''); } catch (e) { return ''; }
  }

  /* تاريخ عربي-هندي للزائر، وISO في الوسم نفسه للآلة (٣١ ديسمبر ٢٠٢٦). */
  function arDate(iso) {
    if (!iso) return '';
    var d = new Date(String(iso).slice(0, 10) + 'T12:00:00');
    if (isNaN(d.getTime())) return '';
    try {
      return lang === 'en'
        ? d.toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' })
        : d.toLocaleDateString('ar-EG-u-nu-arab', { day: 'numeric', month: 'long', year: 'numeric' });
    } catch (e) { return String(iso).slice(0, 10); }
  }
  /* سطر المصدر وتاريخ آخر فحص — على كل بطاقة، زي صفحة السجل والكتالوج. */
  function srcLine(r) {
    var host = hostOf(r.u);
    var parts = [];
    if (host) parts.push('<span>المصدر: ' + esc(host) + '</span>');
    var LVL = {link_checked: 'رابط متحقق', source_opened: 'مصدر مفتوح', human_reviewed: 'مراجعة بشرية'};
    if (r.rl && LVL[r.rl]) parts.push('<span class="tag tag-level">' + esc(LVL[r.rl]) + '</span>');
    if (r.chk) parts.push('<span>آخر فحص للرابط: <time datetime="' + esc(String(r.chk).slice(0, 10)) + '">' + esc(arDate(r.chk)) + '</time></span>');
    if (r.rev) parts.push('<span>مراجعة بشرية: <time datetime="' + esc(String(r.rev).slice(0, 10)) + '">' + esc(arDate(r.rev)) + '</time></span>');
    if (!parts.length) return '';
    return '<div class="rcard-src">' + parts.join('<span class="sep">·</span>') + '</div>';
  }

  function renderCards(el, list) {
    if (!el) return;
    el.innerHTML = list.map(cardHTML).join('');
    syncFavButtons();
  }

  /* ---------- data ---------- */
  var DB = null;
  function loadDB() {
    if (DB) return Promise.resolve(DB);
    return fetch('resources.json').then(function (r) { return r.json(); }).then(function (d) { DB = d; return d; });
  }
  function secOf(db, id) { return db.sections.filter(function (s) { return s.id === id; })[0]; }

  /* ---------- section page ---------- */
  function initSection(db) {
    var grid = $('#grid'); if (!grid) return;
    window.EzzLibFilterActive = true; /* فلترة القسم هنا بتشيل البحث كمان */
    var sid = document.body.getAttribute('data-section');
    var items = db.resources.filter(function (r) { return r.s === sid; });
    var s = secOf(db, sid);

    var chips = $('#chips');
    if (chips && s) {
      chips.innerHTML = '<button class="chip" data-sub="" aria-pressed="true">كل التصنيفات (' + items.length + ')</button>' +
        s.subs.map(function (x) {
          var n = items.filter(function (r) { return r.c === x.id; }).length;
          return n ? '<button class="chip" data-sub="' + x.id + '" aria-pressed="false">' + esc(x.title) + ' (' + n + ')</button>' : '';
        }).join('');
    }
    renderCards(grid, items);

    /* اللغة في البيانات مكتوبة بأكتر من شكل: عربي / العربية / العربية (ترجمة).
       الفلتر كان بيقارن النص بالحرف، فسجلات عربية كتير ماكانتش بتظهر في فلتر «عربي». */
    function langOf(v) {
      var t = (v || '').trim();
      if (t.indexOf('عرب') === 0) return 'عربي';
      if (t.indexOf('إنجليز') === 0 || t.indexOf('انجليز') === 0) return 'إنجليزي';
      return t || 'متعدد';
    }
    var st = { q: '', sub: '', free: '', sign: '', lang: '', type: '', host: '' };
    function apply() {
      var q = norm(st.q), shown = 0;
      $$('.rcard', grid).forEach(function (c) {
        var ok = true;
        if (q && !(window.EzzAR ? window.EzzAR.match(c.getAttribute('data-name'), st.q)
                                : c.getAttribute('data-name').indexOf(q) > -1)) ok = false;
        if (ok && st.sub && c.getAttribute('data-sub') !== st.sub) ok = false;
        if (ok && st.free && c.getAttribute('data-free') !== st.free) ok = false;
        if (ok && st.sign !== '' && c.getAttribute('data-sign') !== st.sign) ok = false;
        if (ok && st.type && (c.getAttribute('data-type') || '') !== st.type) ok = false;
        if (ok && st.host && (c.getAttribute('data-host') || '') !== st.host) ok = false;
        if (ok && st.lang && langOf(c.getAttribute('data-lang')) !== st.lang) ok = false;
        if (ok && window.EzzLibSearch && window.EzzLibSearch.q && !window.EzzLibSearch.has(c)) ok = false;
        c.hidden = !ok; if (ok) shown++;
      });
      var cl = $('#countLine'); if (cl) cl.textContent = 'عدد الموارد: ' + shown;
      var em = $('#empty'); if (em) em.hidden = shown !== 0;
    }
    /* نوع المورد: القايمة بتتبني من كروت الصفحة نفسها — مفيش لستة مكتوبة بالإيد */
    var ftype = $('#ftype');
    var filtersBox = $('.filters');
    if (!ftype && filtersBox) {
      var counts = {};
      items.forEach(function (r) { var t = (r.t || '').trim(); if (t) counts[t] = (counts[t] || 0) + 1; });
      var names = Object.keys(counts).sort(function (a, b) { return counts[b] - counts[a]; });
      if (names.length > 1) {
        ftype = document.createElement('select');
        ftype.id = 'ftype';
        ftype.setAttribute('aria-label', 'نوع المورد');
        ftype.innerHTML = '<option value="">النوع: الكل</option>' +
          names.map(function (n) {
            return '<option value="' + esc(n) + '">' + esc(n) + ' (' + counts[n] + ')</option>';
          }).join('');
        var resetBtn = $('#freset');
        if (resetBtn && resetBtn.parentNode === filtersBox) filtersBox.insertBefore(ftype, resetBtn);
        else filtersBox.appendChild(ftype);
      }
    }
    if (ftype) ftype.addEventListener('change', function () { st.type = ftype.value; apply(); });

    var fhost = $('#fhost');
    if (!fhost && filtersBox) {
      var hc = {};
      items.forEach(function (r) { var h = hostOf(r.u); if (h) hc[h] = (hc[h] || 0) + 1; });
      var hosts = Object.keys(hc).filter(function (h) { return hc[h] > 1; })
        .sort(function (a, b) { return hc[b] - hc[a]; }).slice(0, 20);
      if (hosts.length) {
        fhost = document.createElement('select');
        fhost.id = 'fhost';
        fhost.setAttribute('aria-label', 'المصدر (النطاق)');
        fhost.innerHTML = '<option value="">المصدر: الكل</option>' +
          hosts.map(function (h) {
            return '<option value="' + esc(h) + '">' + esc(h) + ' (' + hc[h] + ')</option>';
          }).join('');
        var rb = $('#freset');
        if (rb && rb.parentNode === filtersBox) filtersBox.insertBefore(fhost, rb);
        else filtersBox.appendChild(fhost);
      }
    }
    if (fhost) fhost.addEventListener('change', function () { st.host = fhost.value; apply(); });
    var fq = $('#fq'); if (fq) fq.addEventListener('input', function () { st.q = fq.value; apply(); });
    var ff = $('#ffree'); if (ff) ff.addEventListener('change', function () { st.free = ff.value; apply(); });
    var fs = $('#fsign'); if (fs) fs.addEventListener('change', function () { st.sign = fs.value; apply(); });
    var fl = $('#flang'); if (fl) fl.addEventListener('change', function () { st.lang = fl.value; apply(); });
    var fr = $('#freset'); if (fr) fr.addEventListener('click', function () {
      st = { q: '', sub: '', free: '', sign: '', lang: '', type: '', host: '' };
      if (fq) fq.value = ''; if (ff) ff.value = ''; if (fs) fs.value = ''; if (fl) fl.value = '';
      if (ftype) ftype.value = ''; if (fhost) fhost.value = '';
      if (window.EzzLibSearch && window.EzzLibSearch.clear) window.EzzLibSearch.clear();
      $$('#chips .chip').forEach(function (c) { c.setAttribute('aria-pressed', c.getAttribute('data-sub') === '' ? 'true' : 'false'); });
      apply();
    });
    if (chips) chips.addEventListener('click', function (e) {
      var c = e.target.closest('.chip'); if (!c) return;
      st.sub = c.getAttribute('data-sub');
      $$('#chips .chip').forEach(function (x) { x.setAttribute('aria-pressed', x === c ? 'true' : 'false'); });
      apply();
    });
    document.addEventListener('ezzlibq', apply); /* خانة بحث الهيرو بتعيد الفلترة */
    apply();
  }

  /* ---------- unified search: main library + full catalog + opportunities ---------- */
  var EXTRA = null;
  function loadExtras() {
    if (EXTRA) return Promise.resolve(EXTRA);
    var files = ['catalog/data/catalog.json',
      'opps/assets/data/opps-scholarships-a.json', 'opps/assets/data/opps-scholarships-b.json',
      'opps/assets/data/opps-courses-a.json', 'opps/assets/data/opps-courses-b.json',
      'opps/assets/data/opps-careers.json'];
    return Promise.all(files.map(function (f) {
      return fetch(f).then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; });
    })).then(function (res) {
      var opps = [];
      res.slice(1).forEach(function (d) { if (d && d.opportunities) opps = opps.concat(d.opportunities); });
      EXTRA = { catalog: res[0], opps: opps };
      return EXTRA;
    });
  }
  function plain(v) { return v == null ? '' : (typeof v === 'object' ? String(v.ar || v.en || '') : String(v)); }
  function arr(v) { return Array.isArray(v) ? v : []; }
  function nurl(u) {
    return (u || '').toLowerCase().replace(/^https?:\/\//, '').replace(/^www\./, '').split('#')[0].replace(/\/+$/, '');
  }
  function uniCard(it) {
    var tags = (it.tags || []).slice(0, 4).map(function (t) { return '<span class="tag">' + esc(t) + '</span>'; }).join('');
    return '<article class="rcard ucard" data-src="' + esc(it.src) + '">' +
      '<div class="rcard-top"><h3>' + esc(it.name) + (it.sub ? '<small>' + esc(it.sub) + '</small>' : '') + '</h3></div>' +
      '<p>' + esc(it.desc) + '</p>' +
      '<div class="tags"><span class="tag src-' + esc(it.src) + '">' + esc(it.srcLabel) + '</span>' + tags + '</div>' +
      '<div class="rcard-foot"><a class="btn btn-primary" href="' + esc(it.url) + '"' +
      (it.external ? ' target="_blank" rel="noopener noreferrer"' : '') + '>فتح المصدر ↗</a></div></article>';
  }

  function initSearch(db) {
    var form = $('#searchForm'); if (!form) return;
    var q = $('#sq'), sec = $('#ssec'), sub = $('#ssub'), free = $('#sfree'), sign = $('#ssign');
    var cost = $('#scost'), country = $('#scountry'), lang = $('#slang'), kind = $('#skind');
    var grid = $('#grid'), empty = $('#empty'), count = $('#countLine');
    var row = $('#scopeRow'), libBox = $('#libFilters');
    var params = new URLSearchParams(location.search);
    var scope = params.get('scope') || (params.get('s') ? 'library' : 'all');
    if (params.get('q')) q.value = params.get('q');
    if (params.get('s')) sec.value = params.get('s');

    var libByUrl = {}, libByName = {};
    db.resources.forEach(function (r) { libByUrl[nurl(r.u)] = r; libByName[norm(r.n)] = r; });

    var INDEX = null;
    function buildIndex() {
      return loadExtras().then(function (x) {
        var items = [];
        db.resources.forEach(function (r) {
          items.push({ src: 'library', r: r, name: r.n, sub: r.e, desc: r.d, url: r.u, external: true,
            srcLabel: 'المكتبة الرئيسية',
            hay: norm(r.n + ' ' + r.e + ' ' + r.d + ' ' + r.t + ' ' + r.l + ' ' + r.f) });
        });
        var cat = x.catalog;
        (cat && cat.records ? cat.records : []).forEach(function (c) {
          var sameLib = libByUrl[nurl(c.url)] || libByName[norm(plain(c.name))];
          if (sameLib) {
            var it = items.filter(function (i) { return i.r === sameLib; })[0];
            if (it) { it.tags = (it.tags || []).concat(['في الفهرس كذلك']); it.hay += ' ' + norm(plain(c.name) + ' ' + plain(c.desc)); }
            return;
          }
          items.push({ src: 'catalog', name: plain(c.name), sub: plain(c.en), desc: plain(c.desc), url: c.url, external: true,
            srcLabel: 'الفهرس الشامل', cost: plain(c.cost_ar), country: plain(c.country_ar), lang: plain(c.lang_ar),
            tags: [plain(c.type), plain(c.cost_ar), plain(c.country_ar)].filter(Boolean),
            hay: norm(plain(c.name) + ' ' + plain(c.en) + ' ' + plain(c.desc) + ' ' + plain(c.type) + ' ' + plain(c.cost_ar) + ' ' + plain(c.country_ar) + ' ' + plain(c.lang_ar) + ' ' + c.id) });
        });
        x.opps.forEach(function (o) {
          var kindAr = { scholarship: 'منحة', course: 'دورة', career: 'وظيفة' }[o.kind] || plain(o.kind);
          items.push({ src: 'opps', name: plain(o.name), sub: kindAr, desc: plain(o.summary), url: 'opps/opportunity.html?id=' + encodeURIComponent(o.id),
            external: false, srcLabel: 'بوابة الفرص', kind: kindAr,
            tags: [kindAr].concat(arr(o.specialisations).slice(0, 2).map(plain)).filter(Boolean),
            hay: norm(plain(o.name) + ' ' + plain(o.summary) + ' ' + kindAr + ' ' + arr(o.specialisations).map(plain).join(' ')) });
        });
        INDEX = items;
        var lib = items.filter(function (i) { return i.src === 'library'; }).length;
        var catOnly = items.filter(function (i) { return i.src === 'catalog'; }).length;
        var opp = items.filter(function (i) { return i.src === 'opps'; }).length;
        var catInIndex = items.filter(function (i) { return i.src === 'catalog' || (i.src === 'library' && i.tags && i.tags.indexOf('في الفهرس كذلك') > -1); }).length;
        if ($('#cntAll')) $('#cntAll').textContent = lib + catOnly + opp;
        if ($('#cntLib')) $('#cntLib').textContent = lib;
        if ($('#cntCat')) $('#cntCat').textContent = catInIndex;
        if ($('#cntOpp')) $('#cntOpp').textContent = opp;
        fillCatFilters(cat);
        fillOppFilters(items);
        return items;
      });
    }
    function fillSel(el, values) {
      if (!el || el.getAttribute('data-filled')) return;
      var seen = {};
      values.forEach(function (v) { if (v && !seen[v]) { seen[v] = 1; el.insertAdjacentHTML('beforeend', '<option value="' + esc(v) + '">' + esc(v) + '</option>'); } });
      el.setAttribute('data-filled', '1');
    }
    function fillCatFilters(cat) {
      var recs = (cat && cat.records) ? cat.records : [];
      fillSel(cost, recs.map(function (c) { return plain(c.cost_ar); }).sort());
      fillSel(country, recs.map(function (c) { return plain(c.country_ar); }).sort());
      fillSel(lang, recs.map(function (c) { return plain(c.lang_ar); }).sort());
    }
    function fillOppFilters(items) {
      fillSel(kind, items.filter(function (i) { return i.src === 'opps'; }).map(function (i) { return i.kind; }));
    }
    function fillSubs() {
      var s = secOf(db, sec.value);
      sub.innerHTML = '<option value="">كل التصنيفات</option>' + (s ? s.subs.map(function (x) { return '<option value="' + x.id + '">' + esc(x.title) + '</option>'; }).join('') : '');
    }
    function setScope(next) {
      scope = next;
      if (row) $$('.scope', row).forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-scope') === scope ? 'true' : 'false'); });
      if (libBox) libBox.hidden = scope !== 'library';
      $$('.filters-cat').forEach(function (e) { e.hidden = scope !== 'catalog'; });
      $$('.filters-opp').forEach(function (e) { e.hidden = scope !== 'opps'; });
    }
    function run() {
      if (!INDEX) return;
      var qq = norm(q.value), out = [];
      INDEX.forEach(function (it) {
        if (scope === 'library' && it.src !== 'library') return;
        if (scope === 'catalog' && it.src !== 'catalog' && !(it.src === 'library' && it.tags && it.tags.indexOf('في الفهرس كذلك') > -1)) return;
        if (scope === 'opps' && it.src !== 'opps') return;
        if (scope === 'library') {
          var r = it.r;
          if (sec.value && r.s !== sec.value) return;
          if (sub.value && r.c !== sub.value) return;
          if (free.value && r.f !== free.value) return;
          // (٣١ ديسمبر) كان بيقرا الحقل القديم r — و٤٦١ سجل قيمتهم مش معروفة
          // فكانوا بيرجعوا في فلتر «بدون تسجيل». دلوقتي su بس، والمجهول ما يظهرش.
          if (sign.value !== '' && String(r.su === true ? 1 : r.su === false ? 0 : '') !== sign.value) return;
        }
        if (scope === 'catalog') {
          if (cost.value && it.cost !== cost.value) return;
          if (country.value && it.country !== country.value) return;
          if (lang.value && it.lang !== lang.value) return;
        }
        if (scope === 'opps' && kind.value && it.kind !== kind.value) return;
        var score = 0;
        if (qq) {
          if (window.EzzAR) {
            score = window.EzzAR.score(it.name + ' ' + (it.sub || ''), it.hay, q.value);
          } else {
            var nn = norm(it.name + ' ' + (it.sub || ''));
            if (nn.indexOf(qq) === 0) score = 5;
            else if (nn.indexOf(qq) > -1) score = 4;
            else if (it.hay.indexOf(qq) > -1) score = 2;
          }
          if (!score) return;
        } else { score = it.src === 'library' ? 2 : 1; }
        out.push({ it: it, s: score });
      });
      /* (٣١ ديسمبر ٢٠٢٦) AND الصارم بيرجّع صفر على الجمل الطبيعية. لو صفر،
         بنعمل تمريرة تانية بترتيب تغطية (EzzAR.rank) وبنعرض أقرب ٥ + «قصدك؟». */
      var fallback = false, suggest = [];
      if (qq && !out.length && window.EzzAR && window.EzzAR.rank) {
        INDEX.forEach(function (it) {
          if (scope === 'library' && it.src !== 'library') return;
          if (scope === 'catalog' && it.src !== 'catalog' && !(it.src === 'library' && it.tags && it.tags.indexOf('في الفهرس كذلك') > -1)) return;
          if (scope === 'opps' && it.src !== 'opps') return;
          var r = window.EzzAR.rank(it.name + ' ' + (it.sub || ''), it.hay, q.value);
          if (r > 0) out.push({ it: it, s: r });
        });
        out.sort(function (a, b) { return b.s - a.s; });
        /* نفس المصدر ممكن يظهر مرتين (المكتبة + الفهرس) — منعرضه مرة واحدة */
        var seenKey = {}, dedup = [];
        out.forEach(function (x) {
          var k = (x.it.name || '').replace(/\s+/g, ' ').trim() + '|' + (x.it.url || '');
          if (seenKey[k]) return;
          seenKey[k] = 1; dedup.push(x);
        });
        out = dedup;
        if (out.length) {
          fallback = true;
          var seen = {};
          out.slice(0, 40).forEach(function (x) {
            window.EzzAR.matchedWords(x.it.hay, q.value).forEach(function (w) {
              if (w && !seen[w]) { seen[w] = 1; suggest.push(w); }
            });
          });
          suggest = suggest.slice(0, 4);
          out = out.slice(0, 5);
        }
      }
      out.sort(function (a, b) { return b.s - a.s || a.it.name.localeCompare(b.it.name, 'ar'); });
      var limit = 60, list = out.slice(0, limit);
      grid.innerHTML = list.map(function (x) { return x.it.src === 'library' ? cardHTML(x.it.r) : uniCard(x.it); }).join('');
      syncFavButtons();
      var filtered = qq || (scope === 'library' && (sec.value || sub.value || free.value || sign.value !== '')) ||
        (scope === 'catalog' && (cost.value || country.value || lang.value)) || (scope === 'opps' && kind.value);
      if (fallback) {
        count.textContent = 'مفيش نتيجة فيها كل كلمات الجملة — دي أقرب ' + out.length +
          ' نتيجة' + (suggest.length ? ' · قصدك: ' + suggest.join(' · ') : '');
      } else {
        count.textContent = filtered
          ? 'نتائج البحث: ' + out.length + (out.length > limit ? ' (نعرض أول ' + limit + ')' : '')
          : 'كل المصادر في النطاق: ' + out.length;
      }
      empty.hidden = out.length !== 0;
    }
    if (row) row.addEventListener('click', function (e) {
      var b = e.target.closest('.scope'); if (!b) return;
      setScope(b.getAttribute('data-scope')); run();
    });
    sec.addEventListener('change', function () { fillSubs(); run(); });
    sub.addEventListener('change', run);
    free.addEventListener('change', run);
    sign.addEventListener('change', run);
    [cost, country, lang, kind].forEach(function (el) { if (el) el.addEventListener('change', run); });
    q.addEventListener('input', function () { clearTimeout(q._h); q._h = setTimeout(run, 120); });
    form.addEventListener('submit', function (e) { e.preventDefault(); run(); });
    fillSubs(); setScope(scope);
    buildIndex().then(run);
  }

  /* ---------- favorites page ---------- */
  function renderFavorites() {
    var grid = $('#grid'); if (!grid) return;
    loadDB().then(function (db) {
      var list = db.resources.filter(function (r) { return isFav(r.id); });
      renderCards(grid, list);
      var c = $('#countLine'); if (c) c.textContent = 'عدد المفضلة: ' + list.length;
      var e = $('#empty'); if (e) e.hidden = list.length !== 0;
    });
  }

  /* ---------- تصدير/استيراد المفضلة (٣١ ديسمبر ٢٠٢٦) ----------
     المفضلة محفوظة في localStorage على المتصفح ده بس، فمسح بيانات المتصفح كان
     بيضيّعها. الملف بيحمل أرقام الموارد المفضلة بس (زي اللي في localStorage)،
     والاستيراد بيتحقق من كل رقم في المكتبة الحالية قبل ما يضيفه. */
  var FAV_FILE_KIND = 'ezz-favorites', FAV_FILE_V = 1;
  function favState(msg) { var el = $('#backupState'); if (el) el.textContent = msg || ''; }
  /* عربي سليم للعدد: ١ مورد واحد · ٢ موردين · ٣ موارد · ١١ موردًا */
  function favCount(n) {
    if (n === 1) return 'مورد واحد';
    if (n === 2) return 'موردين';
    if (n >= 3 && n <= 10) return n + ' موارد';
    return n + ' موردًا';
  }
  function favExport() {
    if (!favs.length) {
      favState('المفضلة فاضية — اضغط النجمة ★ بجوار أي مورد الأول.');
      toast('مفيش مفضلة تتصدّر');
      return;
    }
    var payload = {
      app: 'ezz-library', kind: FAV_FILE_KIND, version: FAV_FILE_V,
      exported: new Date().toISOString().slice(0, 10),
      publisher: SHARE_BRAND, source: STAMP_URL,
      count: favs.length, ids: favs.slice()
    };
    var blob = new Blob([JSON.stringify(payload, null, 1)], { type: 'application/json' });
    var url = URL.createObjectURL(blob);
    var a = document.createElement('a');
    a.href = url;
    a.download = 'ezz-favorites-' + payload.exported + '.json';
    document.body.appendChild(a); a.click();
    setTimeout(function () { URL.revokeObjectURL(url); if (a.parentNode) a.parentNode.removeChild(a); }, 1500);
    favState('تم تصدير ' + favCount(favs.length) + ' في ملف ' + a.download);
  }
  function favImportText(text) {
    var data;
    try { data = JSON.parse(text); } catch (e) {
      favState('الملف مش مقروء — تأكد إنه ملف المفضلة اللي صدّرته المكتبة.');
      return;
    }
    var ids = Array.isArray(data) ? data : (data && Array.isArray(data.ids) ? data.ids : null);
    if (!ids) { favState('الملف مالوش قائمة مفضلة جواه.'); return; }
    ids = ids.filter(function (x) { return typeof x === 'string' && x.length > 0 && x.length < 64; });
    if (!ids.length) { favState('الملف فاضي — مفيش أرقام موارد جواه.'); return; }
    loadDB().then(function (db) {
      var known = {};
      db.resources.forEach(function (r) { known[r.id] = 1; });
      var added = 0, dup = 0, unknown = 0;
      ids.forEach(function (id) {
        if (!known[id]) { unknown++; return; }
        if (isFav(id)) { dup++; return; }
        favs.push(id); added++;
      });
      if (added) {
        store(FAV_KEY, favs); syncFavButtons();
        if (window.EzzSync) window.EzzSync.push(favs);
        renderFavorites();
      }
      var msg = added ? ('تم استيراد ' + favCount(added) + ' — إجمالي المفضلة ' + favs.length)
                      : 'مفيش جديد في الملف';
      if (dup) msg += ' · ' + dup + ' موجود في المفضلة أصلًا';
      if (unknown) msg += ' · ' + unknown + ' رقم مش في المكتبة';
      favState(msg);
      toast(added ? 'تم استيراد ' + favCount(added) + ' للمفضلة ★' : msg);
    }).catch(function () {
      favState('تعذر تحميل بيانات المكتبة — جرّب الاستيراد تاني بعد ما الصفحة تخلص تحميل.');
    });
  }
  function initFavBackup() {
    var ex = $('#favExport'), im = $('#favImportBtn'), fi = $('#favImportFile');
    if (!ex || !im || !fi) return;
    ex.addEventListener('click', favExport);
    im.addEventListener('click', function () { fi.click(); });
    fi.addEventListener('change', function () {
      var f = fi.files && fi.files[0];
      if (!f) return;
      var fr = new FileReader();
      fr.onload = function () { favImportText(String(fr.result)); fi.value = ''; };
      fr.onerror = function () { favState('تعذر قراءة الملف.'); fi.value = ''; };
      fr.readAsText(f);
    });
  }

  /* ---------- latest page ---------- */
  function initLatest(db) {
    var grid = $('#grid'); if (!grid) return;
    // (٣٠ ديسمبر ٢٠٢٦) slice().reverse() كانت بتعكس ترتيب الملف مش ترتيب التاريخ،
    // فسجل قديم زي ART-37 طلع في المقدمة. الترتيب بقى بتاريخ الإضافة تنازليًا،
    // وبعديه ترتيب الملف (الأحدث آخر الملف) للسجلات اللي بلا تاريخ إضافة.
    var list = db.resources.slice();
    list.forEach(function (r, i) { r._i = i; });
    list.sort(function (a, b) {
      var da = a.added || '', db2 = b.added || '';
      if (da && db2 && da !== db2) return da < db2 ? 1 : -1;
      if (da && !db2) return -1;
      if (!da && db2) return 1;
      return b._i - a._i;
    });
    renderCards(grid, list.slice(0, 60));
    var c = $('#countLine'); if (c) c.textContent = 'نعرض أحدث ' + Math.min(60, list.length) + ' من إجمالي ' + list.length + ' موردًا';
  }

  /* ---------- today's additions (data/changelog.json) ---------- */
  function renderToday() {
    var el = $('#home-today'); if (!el) return;
    fetch('data/changelog.json', { cache: 'no-cache' }).then(function (r) { return r.ok ? r.json() : null; })
      .then(function (d) {
        if (!d || !d.days || !d.days.length) { el.innerHTML = ''; return; }
        var day = d.days[0];
        var sub = $('#todaySub');
        if (sub && lang !== 'en') {
          var dt = new Date(day.date + 'T12:00:00');
          var label = dt.toLocaleDateString('ar-EG-u-nu-arab', { day: 'numeric', month: 'long' });
          sub.textContent = label + ' — ' + day.count + ' موردًا جديدًا' +
            (d.days[1] ? ' · وأمس ' + d.days[1].count : '');
        }
        // (٣١ ديسمبر) ٤ كروت بس + «كل الإضافات» في رأس القسم: ١٢ كارت كانوا بياخدوا
        // ٢٥٦٣px لوحدهم، والزائر ما كانش يوصل «المجموعات» قبل الشاشة الرابعة.
        el.innerHTML = day.items.slice(0, 4).map(function (it) {
          return '<article class="rcard" data-id="' + esc(it.id) + '">' +
            '<div class="rcard-top"><h3 data-ar="' + esc(it.name) + '" data-en="' + esc(it.en || it.name) + '">' +
            esc(it.name) + '<small>' + esc(it.en || '') + '</small></h3></div>' +
            '<div class="tags"><span class="tag free">' + esc(it.cost || 'مجاني') + '</span>' +
            (it.sub ? '<span class="tag">' + esc(it.sub) + '</span>' : '') + '</div>' +
            '<div class="rcard-foot"><a class="btn btn-primary" href="' + esc(it.url) + '" target="_blank" rel="noopener noreferrer">فتح المصدر ↗</a></div>' +
            '</article>';
        }).join('');
      }).catch(function () { });
  }

  /* ---------- home: grants & opportunities (real records only) ---------- */
  var OPP_FILES = ['opps/assets/data/opps-scholarships-a.json', 'opps/assets/data/opps-scholarships-b.json',
    'opps/assets/data/opps-courses-a.json', 'opps/assets/data/opps-courses-b.json',
    'opps/assets/data/opps-courses-c.json', 'opps/assets/data/opps-courses-d.json',
    'opps/assets/data/opps-careers.json', 'opps/assets/data/opps-jobs.json',
    'opps/assets/data/opps-jobs-2.json', 'opps/assets/data/opps-jobs-3.json',
    'opps/assets/data/opps-jobs-4.json', 'opps/assets/data/opps-week2-courses.json',
    'opps/assets/data/opps-week2-scholarships.json'];
  var OPP_KIND = { scholarship: 'منحة', course: 'دورة', internship: 'تدريب', fellowship: 'زمالة', job: 'وظيفة' };
  function initHomeOpps() {
    var grid = $('#home-opps');
    if (!grid) return;
    Promise.all(OPP_FILES.map(function (f) {
      return fetch(f).then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; });
    })).then(function (res) {
      var ops = [];
      res.forEach(function (d) { if (d && d.opportunities) ops = ops.concat(d.opportunities); });
      var today = new Date().toISOString().slice(0, 10);
      var open = ops.filter(function (o) {
        if (o.status !== 'open') return false;
        var dl = o.dates && o.dates.deadline;
        return !dl || dl >= today;
      });
      /* one card per kind, so the block shows grants + training + courses + jobs,
         not four of the same; inside a kind: featured first, then nearest deadline */
      var KIND_ORDER = ['scholarship', 'fellowship', 'internship', 'course', 'job'];
      var picked = [];
      KIND_ORDER.forEach(function (k) {
        var group = open.filter(function (o) { return o.kind === k; });
        group.sort(function (x, y) {
          if (!!y.featured !== !!x.featured) return y.featured ? 1 : -1;
          var dx = (x.dates && x.dates.deadline) || '9999', dy = (y.dates && y.dates.deadline) || '9999';
          if (dx !== dy) return dx < dy ? -1 : 1;
          return String(x.verified || '') < String(y.verified || '') ? -1 : 1;
        });
        if (group.length) picked.push(group[0]);
      });
      grid.innerHTML = picked.slice(0, 4).map(function (o) {
        var nm = plain(o.name), fu = plain(o.funder) || plain(o.host);
        var dl = o.dates && o.dates.deadline ? String(o.dates.deadline).slice(0, 10) : '';
        return '<article class="rcard">' +
          '<div class="rcard-top"><h3>' + esc(nm) + (fu ? '<small>' + esc(fu) + '</small>' : '') + '</h3></div>' +
          '<div class="tags"><span class="tag">' + esc(OPP_KIND[o.kind] || o.kind) + '</span>' +
          (dl ? '<span class="tag free">آخر موعد: ' + esc(dl) + '</span>' : '') + '</div>' +
          '<div class="rcard-foot"><a class="btn btn-primary" href="opps/opportunity.html?id=' +
          encodeURIComponent(o.id) + '">التفاصيل ↗</a></div></article>';
      }).join('');
    }).catch(function () { });
  }

  /* ---------- home: beginner corner + seniors (real records only) ---------- */
  var LIFE_FILE = 'data/life_services.json';
  function initHomeStart(db) {
    var beg = $('#home-beginner'), sen = $('#home-seniors');
    if (beg) {
      var AR = { 'عربي': 1, 'العربية': 1, 'العربية (ترجمة)': 1 };
      var arabicFree = db.resources.filter(function (r) {
        return AR[r.l] && r.f === 'مجاني بالكامل' && r.su === false;
      }).length;
      var cards = [
        { t: 'مسار «ابدأ مع الذكاء الاصطناعي»', s: 'أربع خطوات مرتبة على موارد موجودة في المكتبة', u: 'paths.html', b: 'مسار' },
        { t: 'مكتبة التعليم والتدريب', s: 'دورات ومساقات مجانية للمبتدئين', u: 'education.html', b: 'مكتبة' },
        { t: arabicFree + ' موردًا عربيًا مجانيًا بالكامل', s: 'محسوب من سجلات المكتبة — شرح عربي وبدون تسجيل وبدون بطاقة', u: 'search.html', b: 'عدد محسوب' }
      ];
      beg.innerHTML = cards.map(function (c) {
        return '<article class="rcard"><div class="rcard-top"><h3>' + esc(c.t) + '<small>' + esc(c.s) + '</small></h3></div>' +
          '<div class="tags"><span class="tag">' + esc(c.b) + '</span></div>' +
          '<div class="rcard-foot"><a class="btn btn-primary" href="' + esc(c.u) + '">افتح ↗</a></div></article>';
      }).join('');
    }
    if (!sen) return;
    fetch(LIFE_FILE).then(function (r) { return r.ok ? r.json() : null; }).then(function (d) {
      var list = (d && d.services) || [];
      var want = ['ذوو الهمم وكبار السن', 'المعاشات والتأمينات الاجتماعية'];
      var pick = list.filter(function (s) { return want.indexOf(s.cat) >= 0; });
      /* services that actually name seniors or pensions first; the rest of the
         category (disability services) only fills the remaining slots */
      function senScore(s) {
        var n = String(s.name || '');
        if (/مسن|معاش|تأمين اجتماعي/.test(n)) return 0;
        if (s.cat === 'المعاشات والتأمينات الاجتماعية') return 1;
        return 2;
      }
      pick.sort(function (a, b) { return senScore(a) - senScore(b); });
      sen.innerHTML = pick.slice(0, 4).map(function (s) {
        var u = s.u || 'life/guide.html';
        return '<article class="rcard"><div class="rcard-top"><h3>' + esc(s.name || '') + '<small>' + esc(s.entity || '') + '</small></h3></div>' +
          '<div class="tags"><span class="tag">' + esc(s.cat || '') + '</span></div>' +
          '<div class="rcard-foot"><a class="btn btn-primary" href="' + esc(u) + '" target="_blank" rel="noopener noreferrer">فتح المصدر ↗</a></div></article>';
      }).join('');
    }).catch(function () { });
  }

  /* ---------- home ---------- */
  function initHome(db) {
    renderToday();
    initHomeOpps();
    initHomeStart(db);
    var hot = db.resources.filter(function (r) { return r.hot; });
    renderCards($('#home-latest'), db.resources.slice().reverse().slice(0, 4));
    // (٣١ ديسمبر، main) قسم «مجاني بالكامل» بيتشال أوتوماتيك لو السجلات
    // المسنودة (su === false) أقل من ٣ — قسم بكارت واحد أو اتنين أسوأ من
    // مفيش قسم، ويرجع لوحده أول ما الداتا تتعبأ.
    var freeBox = $('#home-free');
    var freeList = db.resources.filter(function (r) { return r.f === 'مجاني بالكامل' && r.su === false; });
    if (freeBox) {
      var freeSec = freeBox.closest('section');
      if (freeList.length < 3) {
        if (freeSec) freeSec.hidden = true;
        freeBox.innerHTML = '';
      } else {
        if (freeSec) freeSec.hidden = false;
        renderCards(freeBox, freeList.slice(0, 6));
      }
    }
    renderCards($('#home-ai'), hot.filter(function (r) { return r.s === 'ai'; }).slice(0, 8));
    renderCards($('#home-research'), db.resources.filter(function (r) { return r.s === 'research'; }).slice(0, 4));

    var uses = store(USE_KEY) || {};
    var pop = hot.slice(8, 16).concat(hot.slice(0, 8));
    pop.sort(function (a, b) { return (uses[b.id] || 0) - (uses[a.id] || 0); });
    renderCards($('#popularGrid'), pop.slice(0, 4));

    var bySec = {};
    db.resources.forEach(function (r) { bySec[r.s] = (bySec[r.s] || 0) + 1; });
    db.sections.forEach(function (s) {
      var n = bySec[s.id] || 0;   /* counted from the records, never from a stored total */
      var el = document.querySelector('[data-count="' + s.id + '"]');
      if (el) el.textContent = n + ' موردًا · ' + s.subs.length + ' تصنيفًا';
      var en = document.querySelector('[data-count-en="' + s.id + '"]');
      if (en) en.textContent = n + ' resources · ' + s.subs.length + ' categories';
    });
    var tot = $('#totalCount'); if (tot) tot.textContent = db.resources.length;
    ['#suggestLink', '#suggestLinkFoot'].forEach(function (sel) {
      var s = $(sel);
      if (s) { s.href = 'report.html'; s.removeAttribute('target'); s.removeAttribute('rel'); }
    });
  }

  /* ---------- optional cloud sync (Google sign-in) ---------- */
  document.addEventListener('ezz:remote-favs', function (e) {
    var remote = (e.detail && e.detail.ids) || [];
    var merged = favs.slice();
    remote.forEach(function (id) { if (merged.indexOf(id) === -1) merged.push(id); });
    favs = merged; store(FAV_KEY, favs); syncFavButtons();
    if (window.EzzSync) window.EzzSync.push(favs);
    if (document.body.getAttribute('data-page') === 'favorites') renderFavorites();
  });

  /* ---------- boot ---------- */
  document.addEventListener('DOMContentLoaded', function () {
    var mb = $('#menuBtn'), nav = $('#nav');
    if (mb && nav) mb.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      mb.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    var lb = $('#langBtn');
    if (lb) lb.addEventListener('click', function () {
      lang = lang === 'en' ? 'ar' : 'en'; store(LANG_KEY, lang); applyLang();
    });
    applyLang(); syncFavButtons();

    var page = document.body.getAttribute('data-page');
    if (page === 'favorites') { renderFavorites(); initFavBackup(); return; }
    if (page === 'admin') return;
    loadDB().then(function (db) {
      if (page === 'home') initHome(db);
      if (page === 'section') initSection(db);
      if (page === 'search') initSearch(db);
      if (page === 'latest') initLatest(db);
    }).catch(function () {
      var g = $('#grid');
      if (g) g.innerHTML = '<div class="empty">تعذر تحميل بيانات المكتبة. حدّث الصفحة أو افتح الموقع من الإنترنت.</div>';
    });
  });
})();

/* visit counter: total + per-day + per-page + report CTA clicks.
   no cookies, no visitor IDs, no personal data (added 15 Dec 2026; per-page and CTA keys added 23 Dec 2026).
   Add ?nocount=1 to any URL to skip counting - use it for our own checks and QA so the numbers stay honest. */
(function(){try{
  if(window.__ezzCount)return;
  window.__ezzCount=1;
  if(!window.fetch)return;
  if(/(?:^|[?&])nocount=1(?:&|$)/.test(location.search))return;
  // فحوصاتنا الآلية (Lighthouse / axe / متصفح بيشتغل من غير واجهة) مش زوار.
  if(navigator.webdriver)return;
  /* مفتاحين منفصلين: h- إنسان و b- بوت (قرار main ٢٩ ديسمبر). المفتاح بيتحدد
     من user agent قبل الضربة، فمفيش رقم ملخبط بيخلط الاتنين. مفيش كوكيز ولا
     معرّف زائر ولا بيانات بتطلع بره اللي كان بيطلع أصلاً. */
  var BOT_RE=/bot|crawl|spider|slurp|headless|phantom|puppeteer|playwright|lighthouse|pingdom|gtmetrix|curl|wget|python-requests|facebookexternalhit|whatsapp|telegrambot|preview|uptime|monitor|scrap/i;
  var PREFIX=(BOT_RE.test(navigator.userAgent||"")||navigator.webdriver)?"b-":"h-";
  var b="https://abacus.jasoncameron.dev/hit/ezz-ai-library/",d=new Date(),p=function(n){return(n<10?"0":"")+n},
      k="d"+d.getFullYear()+"-"+p(d.getMonth()+1)+"-"+p(d.getDate()),
      hit=function(x){try{fetch(b+x,{cache:"no-store"});}catch(e){}};
  /* إعداد الفلتر: التحميل مايتحسبش غير لو الصفحة ظاهرة والزائر قعد DWELL_MS على الأقل.
     السبب: الفحوصات بمتصفح حقيقي وإعادة التحميل السريعة كانت بتتحسب «تحميل صفحة» وهي مش زيارة. */
  var DWELL_MS=3000;
  var countNow=function(){
    if(document.visibilityState!=="visible")return;
    hit(PREFIX+"total");hit(PREFIX+k);
    var slug=location.pathname.replace(/^.*\/ezz-ai-library\//,"").replace(/index\.html$/,"")
               .replace(/\.html$/,"").replace(/[^A-Za-z0-9]+/g,"-").replace(/^-+|-+$/g,"").toLowerCase()||"home";
    hit(PREFIX+"p-"+slug);
  };
  setTimeout(countNow,DWELL_MS);
  document.addEventListener("click",function(ev){
    var t=ev.target;
    while(t&&t!==document){
      if(t.tagName==="A"){
        var h=(t.getAttribute("href")||"").split("?")[0].split("#")[0];
        if(/(^|\/)report(\.html)?$/.test(h)){hit(PREFIX+"c-report");return;}
      }
      t=t.parentNode;
    }
  },true);
}catch(e){}})();

/* PWA: تسجيل الـservice worker عشان الصفحات اللي اتزارت تفتح أوفلاين */
if (typeof navigator !== "undefined" && "serviceWorker" in navigator && location.protocol === "https:") {
  window.addEventListener("load", function () {
    navigator.serviceWorker.register("/sw.js").catch(function () {});
  });
}
