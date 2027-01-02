/* بوابة عز للتدريب والمنح والفرص التعليمية — opps.js
   قاعدة بيانات ثابتة (JSON) + بحث وفلاتر ومستكشف ومتابعة. بلا مكتبات خارجية. */
(function () {
  'use strict';

  var L = null, O = [], META = null;
  var LANG_KEY = 'ezz_opps_lang';
  var lang = (function(){ try { var v = JSON.parse(localStorage.getItem('ezz_lang') || 'null'); return v === 'en' ? 'en' : 'ar'; } catch (e) { return 'ar'; } })();

  /* ---------- utils ---------- */
  function $(s, c) { return (c || document).querySelector(s); }
  function $$(s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function norm(s) {
    return String(s || '').toLowerCase()
      .replace(/[\u064B-\u0652\u0670\u0640]/g, '')
      .replace(/[أإآٱ]/g, 'ا').replace(/ى/g, 'ي').replace(/ؤ/g, 'و').replace(/ئ/g, 'ي').replace(/ة/g, 'ه')
      .replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
  }
  function toast(msg) {
    var t = $('#toast'); if (!t) return;
    t.textContent = msg; t.classList.add('show');
    clearTimeout(t._h); t._h = setTimeout(function () { t.classList.remove('show'); }, 2400);
  }
  /* bilingual value: accepts {ar,en}, array of {ar,en} or strings */
  function t(v) {
    if (v == null) return '';
    if (typeof v === 'string') return v;
    if (Array.isArray(v)) return v.map(t).filter(Boolean);
    if (typeof v === 'object') {
      var a = v[lang], b = v.ar, c = v.en;
      return a || b || c || '';
    }
    return String(v);
  }
  function list(v) {
    if (v == null) return [];
    if (Array.isArray(v)) return v.map(function (x) { return t(x); }).filter(Boolean);
    var s = t(v); return s ? [s] : [];
  }
  var AR_MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر'];
  function fmtDate(iso) {
    if (!iso) return '';
    var d = new Date(iso);
    if (isNaN(d.getTime())) return String(iso);
    if (lang === 'ar') return d.getDate() + ' ' + AR_MONTHS[d.getMonth()] + ' ' + d.getFullYear();
    return d.toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' });
  }
  function daysLeft(iso) {
    if (!iso) return null;
    var d = new Date(iso); if (isNaN(d.getTime())) return null;
    return Math.ceil((d.getTime() - Date.now()) / 86400000);
  }
  function map(id) { return (L && L._maps && L._maps[id]) || null; }
  function nameOf(kind, id) { var x = map(kind + ':' + id); return x ? t(x) : id; }

  /* ---------- boot ---------- */
  var FILES = ['lookups', 'opps-courses-a', 'opps-courses-b', 'opps-scholarships-a', 'opps-scholarships-b', 'opps-careers', 'opps-week2-scholarships', 'opps-week2-courses', 'opps-jobs', 'opps-jobs-2', 'opps-jobs-3', 'opps-jobs-4', 'opps-jobs-5', 'opps-courses-c', 'opps-courses-d', 'opps-courses-e', 'meta'];

  function fetchJSON(name) {
    return fetch('assets/data/' + name + '.json', { cache: 'no-cache' }).then(function (r) {
      if (!r.ok) throw new Error(name + ' ' + r.status);
      return r.json();
    });
  }

  function boot() {
    try { lang = localStorage.getItem(LANG_KEY) || 'ar'; } catch (e) { lang = 'ar'; }
    var qlang = new URLSearchParams(location.search).get('lang');
    if (qlang === 'en' || qlang === 'ar') { lang = qlang; try { localStorage.setItem(LANG_KEY, lang); } catch (e) {} }
    Promise.all(FILES.map(fetchJSON)).then(function (res) {
      L = res[0]; META = res[res.length - 1];
      L._maps = {};
      ['countries', 'fields', 'levels', 'languages', 'funding_types', 'course_cost_types', 'organizations', 'sources'].forEach(function (k) {
        (L[k] || []).forEach(function (x) { L._maps[k + ':' + x.id] = x; });
      });
      for (var i = 1; i < res.length - 1; i++) { (res[i].opportunities || []).forEach(function (o) { O.push(o); }); }
      O.forEach(function (o) { o._search = norm([t(o.name), t(o.name && o.name.en), t(o.summary), nameOf('organizations', o.org_id), (o.tags || []).join(' '), list(o.specialisations).join(' ')].join(' ')); });
      applyLang();
      paintReviewDate();
      var note = document.getElementById('langNote');
    if (note) note.hidden = lang !== 'en';
    var page = document.body.getAttribute('data-page');
      var init = { home: initHome, courses: initSection, scholarships: initSection, careers: initSection, technical: initSection, search: initSearch, finder: initFinder, tracking: initTracking, alerts: initAlerts, detail: initDetail, admin: function () {} };
      (init[page] || function () {})();
      document.documentElement.setAttribute('data-ready', '1');
    }).catch(function (e) {
      var box = $('#bootErr');
      if (box) { box.hidden = false; box.textContent = 'تعذر تحميل بيانات الفرص (' + e.message + '). افتح الصفحة عبر خادم ويب أو من الموقع المنشور، لا مباشرة من الملف.'; }
    });
  }

  /* ---------- language ---------- */
  function applyLang() {
    document.documentElement.lang = lang;
    document.documentElement.dir = lang === 'ar' ? 'rtl' : 'ltr';
    var btn = $('#langBtn'); if (btn) btn.textContent = lang === 'ar' ? 'EN' : 'ع';
    $$('[data-ar]').forEach(function (el) {
      var v = el.getAttribute('data-' + lang);
      if (v != null) {
        if (el.hasAttribute('data-html')) el.innerHTML = v; else el.textContent = v;
      }
    });
    $$('[data-ar-ph]').forEach(function (el) {
      var v = el.getAttribute('data-' + lang + '-ph'); if (v) el.setAttribute('placeholder', v);
    });
    var page = document.body.getAttribute('data-page');
    if (page === 'home') initHome();
    if (page === 'detail') initDetail();
    if (page === 'finder') initFinder();
    if (page === 'tracking') initTracking();
  }
  function bindLang() {
    var b = $('#langBtn');
    if (b) b.addEventListener('click', function () {
      lang = lang === 'ar' ? 'en' : 'ar';
      try { localStorage.setItem(LANG_KEY, lang); } catch (e) {}
      applyLang();
    });
    var m = $('#menuBtn'), n = $('#nav');
    if (m && n) m.addEventListener('click', function () { n.classList.toggle('open'); m.setAttribute('aria-expanded', n.classList.contains('open') ? 'true' : 'false'); });
  }

  /* ---------- status / badges ---------- */
  var STATUS = {
    open: { ar: 'مفتوح الآن', en: 'Open now', cls: 'open' },
    upcoming: { ar: 'لم يُفتح بعد', en: 'Opens soon', cls: 'upcoming' },
    closed: { ar: 'مغلق', en: 'Closed', cls: 'closed' },
    expired: { ar: 'منتهي', en: 'Expired', cls: 'expired' },
    pending: { ar: 'بانتظار تأكيد رسمي', en: 'Awaiting confirmation', cls: 'pending' }
  };
  var OTYPES = { gov: { ar: 'جهة حكومية', en: 'Government body' }, university: { ar: 'جامعة أو مؤسسة تعليمية', en: 'University' }, intl: { ar: 'منظمة دولية', en: 'International organisation' }, civil: { ar: 'مؤسسة أهلية', en: 'Civil institution' }, private: { ar: 'مؤسسة خاصة', en: 'Private institution' }, platform: { ar: 'منصة تعليمية', en: 'Educational platform' } };
  var MODES = { online: { ar: 'عن بُعد', en: 'Online' }, onsite: { ar: 'حضوري', en: 'On-site' }, hybrid: { ar: 'مختلط', en: 'Blended' } };
  function label(mapv, key) { var x = mapv[key]; return x ? (x[lang] || x.ar) : (key || ''); }

  function statusBadge(o) {
    var s = STATUS[o.status] || STATUS.pending;
    return '<span class="badge ' + s.cls + '">' + esc(s[lang] || s.ar) + '</span>';
  }
  function costBadge(o) {
    if (o.kind !== 'course') return '';
    var c = map('course_cost_types:' + (o.cost && o.cost.type));
    if (!c) return '';
    return '<span class="badge gold">' + esc(t(c)) + '</span>';
  }
  function fundingBadge(o) {
    if (o.kind === 'course' || !o.funding) return '';
    var f = map('funding_types:' + o.funding.type);
    if (!f) return '';
    return '<span class="badge gold">' + esc(t(f)) + '</span>';
  }
  var SECTORS = { gov: { ar: 'حكومي', en: 'Public' }, private: { ar: 'خاص', en: 'Private' }, intl: { ar: 'منظمات دولية', en: 'International org' }, ngo: { ar: 'منظمات أهلية', en: 'NGO' }, university: { ar: 'جامعة', en: 'University' }, platform: { ar: 'منصة', en: 'Platform' } };
  var REGIONS = { egypt: { ar: 'مصر', en: 'Egypt' }, gulf: { ar: 'الخليج', en: 'Gulf' }, europe: { ar: 'أوروبا', en: 'Europe' }, north_america: { ar: 'أمريكا الشمالية', en: 'North America' }, australia: { ar: 'أستراليا', en: 'Australia' }, remote: { ar: 'عن بُعد', en: 'Remote' }, other: { ar: 'أخرى', en: 'Other' } };
  var TRACKS = { professional: { ar: 'وظائف مهنية وإدارية', en: 'Professional & administrative' }, technical_services: { ar: 'وظائف فنية وخدمات', en: 'Technical & service jobs' } };
  function certBadge(o) {
    if (o.kind !== 'course' || !o.certificate || o.certificate.available !== false) return '';
    return '<span class="badge expired">' + (lang === 'ar' ? 'مفيش شهادة' : 'No certificate') + '</span>';
  }
  function trackBadge(o) {
    if (o.kind !== 'job' || !o.track) return '';
    var x = TRACKS[o.track]; if (!x) return '';
    return '<span class="badge soft">' + esc(x[lang] || x.ar) + '</span>';
  }
  function sectorBadge(o) {
    var x = SECTORS[o.sector]; if (!x) return '';
    return '<span class="badge soft">' + esc(x[lang] || x.ar) + '</span>';
  }
  function egyptBadge(o) {
    if (o.kind !== 'job') return '';
    if (o.accepts_egyptians === true) return '<span class="badge open">' + (lang === 'ar' ? 'يقبل متقدمين من مصر' : 'Accepts Egypt applicants') + '</span>';
    if (o.accepts_egyptians === 'remote_open') return '<span class="badge open">' + (lang === 'ar' ? 'عن بُعد من مصر' : 'Remote from Egypt') + '</span>';
    if (o.accepts_egyptians === false) return '<span class="badge expired">' + (lang === 'ar' ? 'محصورة على مواطني الدولة' : 'Nationals only') + '</span>';
    return '';
  }
  function langsBadge(o) {
    var ls = (o.language_ids || []).map(function (id) { var x = map('languages:' + id); return x ? t(x) : id; });
    return ls.length ? '<span class="badge soft">' + esc(ls.join(' / ')) + '</span>' : '';
  }
  function countryNames(o) {
    return (o.country_ids || []).map(function (id) { var x = map('countries:' + id); return x ? t(x) : id; }).join('، ');
  }
  function deadlineText(o) {
    var d = o.dates || {};
    if (!d.deadline) {
      if (d.note) return t(d.note);
      return lang === 'ar' ? 'لا موعد نهائي معلن' : 'No published deadline';
    }
    var n = daysLeft(d.deadline);
    var base = (lang === 'ar' ? 'آخر موعد: ' : 'Deadline: ') + fmtDate(d.deadline);
    if (n != null && n >= 0) base += (lang === 'ar' ? ' — متبقٍ ' + n + ' يومًا' : ' — ' + n + ' days left');
    return base;
  }

  /* ---------- card ---------- */
  function cardHTML(o) {
    var org = map('organizations:' + o.org_id);
    var n = daysLeft(o.dates && o.dates.deadline);
    var soon = n != null && n >= 0 && n <= 21 && o.status === 'open';
    var urgent = o.status === 'open' && n != null && n >= 0 && n <= 3;
    var kindLbl = { job: { ar: 'وظيفة', en: 'Job' }, course: { ar: 'دورة', en: 'Course' }, scholarship: { ar: 'منحة', en: 'Scholarship' }, fellowship: { ar: 'زمالة/بعثة', en: 'Fellowship' }, internship: { ar: 'تدريب مهني', en: 'Internship' } }[o.kind];
    return '<article class="card" data-id="' + esc(o.id) + '">' +
      '<div class="badges">' + (kindLbl ? '<span class="badge soft">' + esc(kindLbl[lang] || kindLbl.ar) + '</span>' : '') + (urgent ? '<span class="badge expired">' + (lang === 'ar' ? 'عاجل' : 'Urgent') + '</span>' : '') + sectorBadge(o) + trackBadge(o) + certBadge(o) + egyptBadge(o) + statusBadge(o) + costBadge(o) + fundingBadge(o) + langsBadge(o) + '</div>' +
      '<h3><a href="opportunity.html?id=' + encodeURIComponent(o.id) + '">' + esc(t(o.name)) + '</a></h3>' +
      '<div class="org">' + esc(org ? t(org) : '') + ' — ' + esc(o.city || countryNames(o)) + '</div>' +
      '<p class="sum">' + esc(t(o.summary)) + '</p>' +
      (o.notes ? '<p class="sum" style="margin-top:.35rem;font-weight:600;color:var(--warn)"><span aria-hidden="true">⚠ </span>' + esc(t(o.notes)) + '</p>' : '') +
      '<div class="foot">' +
        '<span class="deadline' + (soon ? ' soon' : '') + '">' + esc(deadlineText(o)) + '</span>' +
        '<span class="verified">' + (lang === 'ar' ? 'تحقق: ' : 'Checked: ') + esc(fmtDate(o.verified)) + '</span>' +
      '</div>' +
      '<div class="cta">' +
        '<a class="btn btn-navy btn-sm" href="' + esc(o.links.apply) + '" target="_blank" rel="noopener noreferrer">' + (o.status === 'open' || o.status === 'upcoming' ? (lang === 'ar' ? 'التقديم من المصدر الرسمي' : 'Apply at official source') : (lang === 'ar' ? 'المصدر الرسمي' : 'Official source')) + '</a>' +
        (o.links && o.links.platform ? '<a class="btn btn-ghost btn-sm" href="' + esc(o.links.platform) + '" target="_blank" rel="noopener noreferrer">' + (lang === 'ar' ? 'المنصة الرسمية' : 'Official platform') + '</a>' : '') +
        '<a class="btn btn-ghost btn-sm" href="opportunity.html?id=' + encodeURIComponent(o.id) + '">' + (lang === 'ar' ? 'التفاصيل والشروط' : 'Details') + '</a>' +
      '</div>' +
    '</article>';
  }

  function renderCards(container, list, emptyMsg) {
    if (!container) return;
    if (!list.length) {
      container.innerHTML = '<div class="empty">' + esc(emptyMsg || (lang === 'ar' ? 'لا توجد نتائج مطابقة. جرّب توسيع الفلاتر.' : 'No matches. Try widening the filters.')) + '</div>';
      return;
    }
    container.innerHTML = list.map(cardHTML).join('');
  }

  function paintReviewDate() {
    var d = L && L.meta && L.meta.last_full_review;
    if (!d) return;
    var txt = fmtDate(d);
    ['lastReview', 'lastReviewTile'].forEach(function (id) { var el = document.getElementById(id); if (el) el.textContent = txt; });
  }

  /* ---------- home ---------- */
  function initHome() {
    var byId = function (a, b) { return new Date((a.dates && a.dates.deadline) || '2099-01-01') - new Date((b.dates && b.dates.deadline) || '2099-01-01'); };
    var open = O.filter(function (o) { return o.status === 'open'; });
    var set = function (id, list, empty) { renderCards($('#' + id), list, empty); };
    set('home-open-scholarships', open.filter(function (o) { return o.section === 'B'; }).sort(byId).slice(0, 3));
    set('home-free-courses', O.filter(function (o) { return o.kind === 'course' && /free/.test(o.cost && o.cost.type); }).slice(0, 3));
    set('home-urgent', open.filter(function (o) { var n = daysLeft(o.dates && o.dates.deadline); return n != null && n >= 0 && n <= 45; }).sort(byId).slice(0, 3));
    set('home-arabic', O.filter(function (o) { return (o.language_ids || []).indexOf('ar') > -1; }).slice(0, 3));
    set('home-english', O.filter(function (o) { return (o.language_ids || []).indexOf('en') > -1 && (o.language_ids || []).indexOf('ar') === -1; }).slice(0, 3));
    set('home-funded', O.filter(function (o) { return o.funding && o.funding.type === 'fully_funded'; }).slice(0, 3));
    set('home-egypt', O.filter(function (o) { return (o.country_ids || []).indexOf('eg') > -1; }).slice(0, 3));
    set('home-intl', O.filter(function (o) { return (o.country_ids || []).indexOf('eg') === -1; }).slice(0, 3));
    set('home-featured', O.filter(function (o) { return o.featured; }).slice(0, 3));
    var c = META && META.coverage && META.coverage.counts;
    if (c) {
      var el = $('#statTotal'); if (el) el.textContent = c.total;
      el = $('#statOpen'); if (el) el.textContent = c.open;
      el = $('#statCourses'); if (el) el.textContent = c.courses;
      el = $('#statSch'); if (el) el.textContent = c.scholarships;
    }
  }

  /* ---------- filters ---------- */
  function readState(form) {
    var s = { q: '', country: '', field: '', level: '', language: '', funding: '', cost: '', status: '', org: '', mode: '', deadline: '', section: '', kind: '', sector: '', region: '', accepts: '', track: '' };
    if (!form) return s;
    ['q', 'country', 'field', 'level', 'language', 'funding', 'cost', 'status', 'org', 'mode', 'deadline', 'section', 'kind', 'sector', 'region', 'accepts', 'track'].forEach(function (k) {
      var el = form.elements[k]; if (el && el.value) s[k] = el.value;
    });
    return s;
  }
  function filterList(list, s) {
    return list.filter(function (o) {
      if (s.section && o.section !== s.section) return false;
      if (s.kind && o.kind !== s.kind) return false;
      if (s.sector && o.sector !== s.sector) return false;
      if (s.region && o.region !== s.region) return false;
      if (s.accepts === 'yes' && !(o.accepts_egyptians === true || o.accepts_egyptians === 'remote_open')) return false;
      if (s.accepts === 'remote' && o.accepts_egyptians !== 'remote_open') return false;
      if (s.track && (o.track || 'professional') !== s.track) return false;
      if (s.country && (o.country_ids || []).indexOf(s.country) === -1) return false;
      if (s.field && (o.field_ids || []).indexOf(s.field) === -1) return false;
      if (s.level && (o.stage_ids || []).indexOf(s.level) === -1) return false;
      if (s.language && (o.language_ids || []).indexOf(s.language) === -1) return false;
      if (s.funding && (!o.funding || o.funding.type !== s.funding)) return false;
      if (s.cost && (!o.cost || o.cost.type !== s.cost)) return false;
      if (s.status && o.status !== s.status) return false;
      if (s.org && o.org_id !== s.org) return false;
      if (s.mode && o.mode !== s.mode) return false;
      if (s.deadline) {
        var n = daysLeft(o.dates && o.dates.deadline);
        if (n == null || n < 0 || n > Number(s.deadline)) return false;
      }
      if (s.q) {
        var q = norm(s.q);
        var hay = o._search + ' ' + norm(list(o.skills).join(' ') + ' ' + list(o.specialisations).join(' ') + ' ' + list(o.conditions).join(' '));
        if (q.split(' ').some(function (w) { return w && hay.indexOf(w) === -1; })) return false;
      }
      return true;
    });
  }
  function fillSelect(sel, items, allLabel) {
    if (!sel) return;
    var cur = sel.value;
    sel.innerHTML = '<option value="">' + esc(allLabel) + '</option>' + items.map(function (x) {
      return '<option value="' + esc(x.id) + '">' + esc(t(x)) + '</option>';
    }).join('');
    sel.value = cur;
  }

  function initSection() {
    var page = document.body.getAttribute('data-page');
    var section = page === 'courses' ? 'A' : page === 'scholarships' ? 'B' : 'C';
    var form = $('#filters');
    if (form) {
      fillSelect(form.elements.country, L.countries, 'كل الدول');
      fillSelect(form.elements.field, L.fields, 'كل المجالات');
      fillSelect(form.elements.level, L.levels, 'كل المراحل');
      fillSelect(form.elements.language, L.languages, 'كل اللغات');
      fillSelect(form.elements.funding, L.funding_types, 'كل أنواع التمويل');
      fillSelect(form.elements.cost, L.course_cost_types, 'كل أنواع التكلفة');
      fillSelect(form.elements.org, L.organizations, 'كل الجهات');
      form.addEventListener('submit', function (e) { e.preventDefault(); run(); });
      form.addEventListener('change', run);
      form.addEventListener('input', function (e) { if (e.target.type === 'search') run(); });
      var reset = $('#resetFilters');
      if (reset) reset.addEventListener('click', function () { form.reset(); run(); });
    }
    function run() {
      var s = readState(form); s.section = section;
      if (page === 'technical') s.track = 'technical_services';
      var list = filterList(O, s);
      renderCards($('#results'), list);
      var c = $('#resultCount');
      if (c) c.textContent = (lang === 'ar' ? list.length + ' فرصة' : list.length + ' opportunities');
    }
    run();
  }

  /* ---------- central search ---------- */
  function initSearch() {
    var form = $('#filters');
    var qs = new URLSearchParams(location.search);
    if (form) {
      fillSelect(form.elements.country, L.countries, 'كل الدول');
      fillSelect(form.elements.field, L.fields, 'كل المجالات');
      fillSelect(form.elements.level, L.levels, 'كل المراحل');
      fillSelect(form.elements.language, L.languages, 'كل اللغات');
      fillSelect(form.elements.funding, L.funding_types, 'كل أنواع التمويل');
      fillSelect(form.elements.cost, L.course_cost_types, 'كل أنواع التكلفة');
      fillSelect(form.elements.org, L.organizations, 'كل الجهات');
      if (qs.get('q')) form.elements.q.value = qs.get('q');
      if (qs.get('section')) form.elements.section.value = qs.get('section');
      form.addEventListener('submit', function (e) { e.preventDefault(); run(); });
      form.addEventListener('change', run);
      form.addEventListener('input', function (e) { if (e.target.type === 'search') run(); });
      var reset = $('#resetFilters');
      if (reset) reset.addEventListener('click', function () { form.reset(); run(); });
    }
    function run() {
      var s = readState(form);
      var list = filterList(O, s);
      renderCards($('#results'), list);
      var c = $('#resultCount');
      if (c) c.textContent = (lang === 'ar' ? list.length + ' نتيجة' : list.length + ' results');
      var head = $('#searchEcho');
      if (head) head.textContent = s.q ? (lang === 'ar' ? 'نتائج البحث عن: ' + s.q : 'Results for: ' + s.q) : '';
    }
    run();
  }

  /* ---------- smart finder ---------- */
  function initFinder() {
    var form = $('#finder');
    if (!form) return;
    fillSelect(form.elements.country, L.countries, 'لا يهم');
    fillSelect(form.elements.field, L.fields, 'لا يهم');
    fillSelect(form.elements.level, L.levels, 'لا يهم');
    fillSelect(form.elements.language, L.languages, 'لا يهم');
    fillSelect(form.elements.funding, L.funding_types, 'لا يهم');
    var saved = null;
    try { saved = JSON.parse(localStorage.getItem('ezz_finder') || 'null'); } catch (e) {}
    if (saved) Object.keys(saved).forEach(function (k) { if (form.elements[k]) form.elements[k].value = saved[k]; });
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var v = {}; ['country', 'field', 'level', 'language', 'funding', 'mode', 'type', 'qual', 'years'].forEach(function (k) { v[k] = form.elements[k] ? form.elements[k].value : ''; });
      try { localStorage.setItem('ezz_finder', JSON.stringify(v)); } catch (e) {}
      run(v);
    });
    var reset = $('#finderReset');
    if (reset) reset.addEventListener('click', function () { form.reset(); $('#finderResults').innerHTML = ''; });
    if (saved) run(saved);
  }
  function runFinder(v) {
    var out = $('#finderResults'); if (!out) return;
    var scored = O.map(function (o) {
      var reasons = [], missing = [], score = 0;
      if (v.field && (o.field_ids || []).indexOf(v.field) > -1) { score += 3; reasons.push((lang === 'ar' ? 'المجال مطابق: ' : 'Field matches: ') + nameOf('fields', v.field)); }
      else if (v.field) missing.push(lang === 'ar' ? 'المجال المطلوب غير مدرج في هذه الفرصة' : 'Requested field is not listed');
      if (v.country && (o.country_ids || []).indexOf(v.country) > -1) { score += 2; reasons.push((lang === 'ar' ? 'الدولة مطابقة: ' : 'Country matches: ') + nameOf('countries', v.country)); }
      else if (v.country && (o.country_ids || []).indexOf('global') === -1) missing.push(lang === 'ar' ? 'الدولة المطلوبة غير مدرجة' : 'Requested country is not listed');
      if (v.level && (o.stage_ids || []).indexOf(v.level) > -1) { score += 2; reasons.push((lang === 'ar' ? 'المرحلة مطابقة: ' : 'Level matches: ') + nameOf('levels', v.level)); }
      else if (v.level) missing.push(lang === 'ar' ? 'المرحلة الدراسية غير مدرجة' : 'Study level not listed');
      if (v.language && (o.language_ids || []).indexOf(v.language) > -1) { score += 2; reasons.push((lang === 'ar' ? 'اللغة متاحة: ' : 'Language available: ') + nameOf('languages', v.language)); }
      else if (v.language) missing.push(lang === 'ar' ? 'اللغة المطلوبة غير مدرجة' : 'Requested language not listed');
      if (v.funding && o.funding && o.funding.type === v.funding) { score += 2; reasons.push((lang === 'ar' ? 'التمويل مطابق: ' : 'Funding matches: ') + nameOf('funding_types', v.funding)); }
      else if (v.funding) missing.push(lang === 'ar' ? 'نوع التمويل المطلوب غير متاح' : 'Requested funding type not available');
      if (v.mode && o.mode === v.mode) { score += 1; reasons.push(lang === 'ar' ? 'طريقة الدراسة مطابقة' : 'Study mode matches'); }
      if (v.type && o.kind === v.type) { score += 2; reasons.push(lang === 'ar' ? 'نوع الفرصة مطابق' : 'Opportunity type matches'); }
      if (o.status !== 'open' && o.status !== 'upcoming') missing.push(lang === 'ar' ? 'التقديم غير مفتوح حاليًا' : 'Applications not open now');
      if (v.years && o.experience) {
        var need = t(o.experience);
        if (/غير مطلوب|not required/i.test(need)) reasons.push(lang === 'ar' ? 'لا تُشترط خبرة سابقة' : 'No prior experience required');
      }
      return { o: o, score: score, reasons: reasons, missing: missing };
    }).filter(function (x) { return x.score > 0; }).sort(function (a, b) { return b.score - a.score; }).slice(0, 12);

    if (!scored.length) { out.innerHTML = '<div class="empty">' + (lang === 'ar' ? 'لم نجد تطابقًا. جرّب تقليل المعايير.' : 'No matches. Try fewer criteria.') + '</div>'; return; }
    out.innerHTML = scored.map(function (x) {
      return '<article class="card"><div class="badges">' + statusBadge(x.o) + fundingBadge(x.o) + costBadge(x.o) + '</div>' +
        '<h3><a href="opportunity.html?id=' + encodeURIComponent(x.o.id) + '">' + esc(t(x.o.name)) + '</a></h3>' +
        '<div class="org">' + esc(t(map('organizations:' + x.o.org_id) || '')) + '</div>' +
        '<p class="sum">' + esc(t(x.o.summary)) + '</p>' +
        '<div class="notice ok" style="margin:.4rem 0 0"><b>' + (lang === 'ar' ? 'لماذا ظهرت: ' : 'Why it matched: ') + '</b>' + esc(x.reasons.join(' · ') || '—') + '</div>' +
        (x.missing.length ? '<div class="notice warn" style="margin:.4rem 0 0"><b>' + (lang === 'ar' ? 'شروط قد لا تنطبق: ' : 'Conditions possibly unmet: ') + '</b>' + esc(x.missing.join(' · ')) + '</div>' : '') +
        '<div class="cta" style="margin-top:.6rem"><a class="btn btn-ghost btn-sm" href="opportunity.html?id=' + encodeURIComponent(x.o.id) + '">' + (lang === 'ar' ? 'راجع الشروط كاملة' : 'Review full conditions') + '</a></div></article>';
    }).join('');
  }

  /* ---------- tracking ---------- */
  function initTracking() {
    var tb = $('#trackBody'); if (!tb) return;
    var rows = O.slice().sort(function (a, b) {
      var da = (a.dates && a.dates.deadline) || '2099', db = (b.dates && b.dates.deadline) || '2099';
      return new Date(da) - new Date(db);
    });
    tb.innerHTML = rows.map(function (o) {
      var n = daysLeft(o.dates && o.dates.deadline);
      var review = (META.manual_review || []).filter(function (r) { return r.opp_id === o.id; })[0];
      return '<tr>' +
        '<td><a href="opportunity.html?id=' + encodeURIComponent(o.id) + '">' + esc(t(o.name)) + '</a></td>' +
        '<td>' + statusBadge(o) + '</td>' +
        '<td>' + esc((o.dates && o.dates.deadline) ? fmtDate(o.dates.deadline) : '—') + '</td>' +
        '<td>' + (n == null ? '—' : (n < 0 ? (lang === 'ar' ? 'انتهى' : 'passed') : n + (lang === 'ar' ? ' يومًا' : 'd'))) + '</td>' +
        '<td>' + esc(fmtDate(o.verified)) + '</td>' +
        '<td>' + esc(review ? fmtDate(review.next_check) : '—') + '</td>' +
      '</tr>';
    }).join('');
    var ml = $('#manualList');
    if (ml) ml.innerHTML = (META.manual_review || []).map(function (r) {
      var o = O.filter(function (x) { return x.id === r.opp_id; })[0];
      return '<tr><td>' + esc(o ? t(o.name) : r.opp_id) + '</td><td>' + esc(t(r.reason_ar ? { ar: r.reason_ar } : '')) + '</td><td>' + esc(t(r.method_ar ? { ar: r.method_ar } : '')) + '</td><td>' + esc(fmtDate(r.next_check)) + '</td></tr>';
    }).join('');
    var cl = $('#changeList');
    if (cl) cl.innerHTML = (META.change_log || []).map(function (c) {
      var o = O.filter(function (x) { return x.id === c.opp_id; })[0];
      return '<li><b>' + esc(fmtDate(c.date)) + '</b> — ' + esc(o ? t(o.name) : c.opp_id) + ': ' + esc(t(c.note_ar ? { ar: c.note_ar } : '')) + '</li>';
    }).join('');
  }

  /* ---------- detail ---------- */
  function row(label, value) {
    var v = Array.isArray(value) ? value.join(' · ') : value;
    var empty = !v;
    return '<tr><th>' + esc(label) + '</th><td>' + (empty ? '<span class="na">' + (lang === 'ar' ? 'غير معلن على المصدر' : 'Not stated at source') + '</span>' : esc(v)) + '</td></tr>';
  }
  function initDetail() {
    var host = $('#detail'); if (!host) return;
    var id = new URLSearchParams(location.search).get('id');
    var o = O.filter(function (x) { return x.id === id; })[0];
    if (!o) { host.innerHTML = '<div class="empty">' + (lang === 'ar' ? 'لم نجد هذه الفرصة. ربما تغيّر الرابط.' : 'Opportunity not found.') + '</div>'; return; }
    document.title = t(o.name) + ' — بوابة عز';
    var org = map('organizations:' + o.org_id) || {};
    var src = map('sources:' + o.source_id) || {};
    var fields = (o.field_ids || []).map(function (x) { return nameOf('fields', x); }).join('، ');
    var stages = (o.stage_ids || []).map(function (x) { return nameOf('levels', x); }).join('، ');
    var docs = list(o.documents), steps = list(o.steps), conds = list(o.conditions), objectives = list(o.objectives), skills = list(o.skills), audience = list(o.audience), caveats = list(o.caveats);
    var covers = o.funding ? list(o.funding.covers) : [], notCovers = o.funding ? list(o.funding.not_covers) : [];
    var isCourse = o.kind === 'course';

    host.innerHTML =
      '<div class="detail-head">' +
        '<div class="badges">' + statusBadge(o) + costBadge(o) + fundingBadge(o) + langsBadge(o) +
          '<span class="badge src">' + (lang === 'ar' ? 'تصنيف المصدر: ' : 'Source class: ') + esc(o.source_class) + '</span></div>' +
        '<h1>' + esc(t(o.name)) + '</h1>' +
        '<div class="org">' + esc(t(org)) + ' — ' + esc(countryNames(o)) + '</div>' +
        '<p style="margin:.6rem 0 .4rem">' + esc(t(o.summary)) + '</p>' +
        '<div class="row"><a class="btn btn-gold" href="' + esc(o.links.apply) + '" target="_blank" rel="noopener noreferrer">' + (o.status === 'open' || o.status === 'upcoming' ? (lang === 'ar' ? 'التقديم من المصدر الرسمي' : 'Apply at official source') : (lang === 'ar' ? 'المصدر الرسمي — التقديم عبر الجهة' : 'Official source')) + '</a>' +
        '<a class="btn btn-ghost" href="' + esc(o.links.announcement) + '" target="_blank" rel="noopener noreferrer">' + (lang === 'ar' ? 'الإعلان الرسمي' : 'Official announcement') + '</a>' +
        '<span class="muted" style="font-size:.8rem">' + (lang === 'ar' ? 'آخر فحص للرابط: ' : 'Last verified: ') + esc(fmtDate(o.verified)) + '</span></div>' +
      '</div>' +
      '<div class="dgrid"><div>' +
        '<h2 class="sec-title">' + (lang === 'ar' ? 'البيانات الأساسية' : 'Key facts') + '</h2>' +
        '<table class="kv">' +
          row(lang === 'ar' ? 'الاسم الأصلي' : 'Original name', t(o.name && o.name.en)) +
          row(lang === 'ar' ? 'الجهة المنظمة' : 'Organiser', t(org)) +
          row(lang === 'ar' ? 'الدولة' : 'Country', countryNames(o)) +
          row(lang === 'ar' ? 'المدينة / المكان' : 'City', o.city) +
          row(lang === 'ar' ? 'القطاع' : 'Sector', o.sector ? label(SECTORS, o.sector) : null) +
          row(lang === 'ar' ? 'التصنيف' : 'Category', o.kind === 'job' ? (TRACKS[o.track || 'professional'] ? (TRACKS[o.track || 'professional'][lang] || TRACKS[o.track || 'professional'].ar) : null) : null) +
          row(lang === 'ar' ? 'المنطقة' : 'Region', o.region ? label(REGIONS, o.region) : null) +
          row(lang === 'ar' ? 'يقبل متقدمين من مصر؟' : 'Accepts Egypt applicants?', o.kind === 'job' ? (o.accepts_egyptians === true ? 'نعم' : o.accepts_egyptians === 'remote_open' ? 'نعم — عن بُعد' : o.accepts_egyptians === false ? 'لا' : 'غير معلن') : null) +
          row(lang === 'ar' ? 'رعاية تأشيرة' : 'Visa sponsorship', o.kind === 'job' ? (o.visa_sponsorship === 'yes' ? 'نعم' : o.visa_sponsorship === 'no' ? 'لا' : o.visa_sponsorship === 'na' ? 'لا ينطبق (داخل مصر)' : 'غير معلن') : null) +
          row(lang === 'ar' ? 'نوع العمل' : 'Employment type', o.employment_type ? ({full_time:{ar:'دوام كامل',en:'Full-time'},part_time:{ar:'دوام جزئي',en:'Part-time'},contract:{ar:'عقد / عمل حر',en:'Contract'},internship:{ar:'تدريب',en:'Internship'}}[o.employment_type]||{})[lang] : null) +
          row(lang === 'ar' ? 'نوع الجهة' : 'Organiser type', label(OTYPES, o.organizer_type)) +
          row(lang === 'ar' ? 'المجال' : 'Field', fields) +
          row(lang === 'ar' ? 'اللغة' : 'Language', (o.language_ids || []).map(function (x) { return nameOf('languages', x); }).join('، ')) +
          row(lang === 'ar' ? 'المرحلة' : 'Stage', stages) +
          row(lang === 'ar' ? (o.kind === 'job' ? 'طريقة العمل' : 'طريقة الدراسة') : (o.kind === 'job' ? 'Work mode' : 'Mode'), label(MODES, o.mode)) +
          row(lang === 'ar' ? 'المدة' : 'Duration', t(o.duration)) +
          row(lang === 'ar' ? 'عدد الساعات' : 'Hours', o.hours) +
          row(lang === 'ar' ? 'التخصصات المتاحة' : 'Specialisations', t(o.specialisations)) +
        '</table>' +
        '<h2 class="sec-title">' + (lang === 'ar' ? 'الشروط والمتطلبات' : 'Conditions') + '</h2>' +
        '<table class="kv">' +
          row(lang === 'ar' ? 'المؤهل المطلوب' : 'Required qualification', t(o.qualification)) +
          row(lang === 'ar' ? 'الحد الأدنى للتقدير' : 'Minimum grade', t(o.min_grade)) +
          row(lang === 'ar' ? 'شرط العمر' : 'Age condition', t(o.age)) +
          row(lang === 'ar' ? 'شرط الخبرة' : 'Experience', t(o.experience)) +
          row(lang === 'ar' ? 'شروط اللغة' : 'Language conditions', t(o.language_conditions)) +
          row(lang === 'ar' ? 'الجنسيات المؤهلة' : 'Eligible nationalities', t(o.nationalities)) +
          row(lang === 'ar' ? 'شرط العودة للوطن' : 'Return-home condition', t(o.return_condition)) +
        '</table>' +
        (conds.length ? '<h3 style="font-size:.95rem;margin-top:1rem">' + (lang === 'ar' ? 'شروط إضافية' : 'Additional conditions') + '</h3><ul>' + conds.map(function (c) { return '<li>' + esc(c) + '</li>'; }).join('') + '</ul>' : '') +
        (objectives.length ? '<h3 style="font-size:.95rem;margin-top:1rem">' + (lang === 'ar' ? 'الأهداف' : 'Objectives') + '</h3><ul>' + objectives.map(function (c) { return '<li>' + esc(c) + '</li>'; }).join('') + '</ul>' : '') +
        (skills.length ? '<h3 style="font-size:.95rem;margin-top:1rem">' + (lang === 'ar' ? 'المهارات المكتسبة' : 'Skills gained') + '</h3><ul>' + skills.map(function (c) { return '<li>' + esc(c) + '</li>'; }).join('') + '</ul>' : '') +
        (audience.length ? '<h3 style="font-size:.95rem;margin-top:1rem">' + (lang === 'ar' ? 'الفئة المستهدفة' : 'Target audience') + '</h3><p>' + esc(audience.join(' · ')) + '</p>' : '') +
        (docs.length ? '<h3 style="font-size:.95rem;margin-top:1rem">' + (lang === 'ar' ? 'المستندات المطلوبة' : 'Required documents') + '</h3><ul>' + docs.map(function (c) { return '<li>' + esc(c) + '</li>'; }).join('') + '</ul>' : '') +
        (steps.length ? '<h3 style="font-size:.95rem;margin-top:1rem">' + (lang === 'ar' ? 'خطوات التقديم' : 'Application steps') + '</h3><ol>' + steps.map(function (c) { return '<li>' + esc(c) + '</li>'; }).join('') + '</ol>' : '') +
        (o.selection ? '<h3 style="font-size:.95rem;margin-top:1rem">' + (lang === 'ar' ? 'الاختيار والمقابلات' : 'Selection and interviews') + '</h3><p>' + esc(t(o.selection)) + '</p>' : '') +
      '</div><div>' +
        (o.notes ? '<div class="notice warn" style="margin-bottom:1rem"><b>' + (lang === 'ar' ? 'ملاحظة مهمة: ' : 'Important: ') + '</b>' + esc(t(o.notes)) + '</div>' : '') +
        (o.kind === 'job' ? '' : '<div class="panel"><h3>' + (lang === 'ar' ? 'التمويل والتكلفة' : 'Funding and cost') + '</h3>' +
          '<table class="kv">' +
            row(lang === 'ar' ? (isCourse ? 'نوع التكلفة' : 'نوع التمويل') : (isCourse ? 'Cost type' : 'Funding type'), o.funding ? nameOf('funding_types', o.funding.type) : nameOf('course_cost_types', o.cost && o.cost.type)) +
            row(lang === 'ar' ? (isCourse ? 'التكلفة الحقيقية' : 'قيمة التمويل') : (isCourse ? 'Actual cost' : 'Funding value'), o.funding ? t(o.funding.value) : t(o.cost && o.cost.note)) +
            (isCourse ? row(lang === 'ar' ? 'الشهادة' : 'Certificate', o.certificate ? (o.certificate.available ? (lang === 'ar' ? 'متاحة' : 'Available') : (lang === 'ar' ? 'لا تُمنح شهادة' : 'No certificate')) : null) : '') +
            (isCourse ? row(lang === 'ar' ? 'تكلفة الشهادة' : 'Certificate cost', o.certificate && o.certificate.cost != null ? String(o.certificate.cost) : null) : '') +
          '</table>' +
          (covers.length ? '<p style="font-size:.85rem;margin:.6rem 0 .2rem"><b>' + (lang === 'ar' ? 'يغطي:' : 'Covers:') + '</b></p><ul style="font-size:.85rem">' + covers.map(function (c) { return '<li>' + esc(c) + '</li>'; }).join('') + '</ul>' : '') +
          (notCovers.length ? '<p style="font-size:.85rem;margin:.6rem 0 .2rem"><b>' + (lang === 'ar' ? 'لا يغطي:' : 'Does not cover:') + '</b></p><ul style="font-size:.85rem">' + notCovers.map(function (c) { return '<li>' + esc(c) + '</li>'; }).join('') + '</ul>' : '') +
          (o.certificate && o.certificate.note ? '<p style="font-size:.8rem;color:var(--muted)">' + esc(t(o.certificate.note)) + '</p>' : '') +
        '</div>') +
        '<div class="panel" style="margin-top:1rem"><h3>' + (lang === 'ar' ? 'المواعيد والحالة' : 'Dates and status') + '</h3>' +
          '<table class="kv">' +
            row(lang === 'ar' ? 'تاريخ الإعلان' : 'Announced', fmtDate(o.dates && o.dates.announced)) +
            row(lang === 'ar' ? 'فتح التسجيل' : 'Opens', fmtDate(o.dates && o.dates.opens)) +
            row(lang === 'ar' ? 'آخر موعد' : 'Deadline', (o.dates && o.dates.deadline) ? fmtDate(o.dates.deadline) : t(o.dates && o.dates.note)) +
            row(lang === 'ar' ? 'الدورة القادمة' : 'Next round', t(o.dates && o.dates.next_round)) +
            row(lang === 'ar' ? 'حالة التسجيل' : 'Registration status', (STATUS[o.status] || STATUS.pending)[lang]) +
          '</table></div>' +
        '<div class="panel" style="margin-top:1rem"><h3>' + (lang === 'ar' ? 'التوثيق' : 'Verification') + '</h3>' +
          '<ul class="src-list">' +
            '<li><span class="cls">' + esc(o.source_class) + '</span>' + esc(t(src)) + '<br><a href="' + esc(src.url || o.links.announcement) + '" target="_blank" rel="noopener noreferrer">' + esc(src.url || o.links.announcement) + '</a></li>' +
            '<li><b>' + (lang === 'ar' ? 'سجل التحقق:' : 'Verification log:') + '</b><ul class="log">' + (o.evidence || []).map(function (e) { return '<li>' + esc(fmtDate(e.date)) + ' — ' + esc(t(e.fact_ar ? { ar: e.fact_ar } : '')) + '</li>'; }).join('') + '</ul></li>' +
          '</ul>' +
          (caveats.length ? '<div class="notice warn" style="margin-top:.6rem"><b>' + (lang === 'ar' ? 'تحذيرات وحدود:' : 'Caveats:') + '</b><ul style="margin:.3rem 0 0">' + caveats.map(function (c) { return '<li>' + esc(c) + '</li>'; }).join('') + '</ul></div>' : '') +
        '</div>' +
        '<div class="panel" style="margin-top:1rem"><h3>' + (lang === 'ar' ? 'روابط' : 'Links') + '</h3><ul class="src-list">' +
          '<li><a href="' + esc(o.links.announcement) + '" target="_blank" rel="noopener noreferrer">' + (lang === 'ar' ? 'الإعلان الرسمي' : 'Official announcement') + '</a></li>' +
          '<li><a href="' + esc(o.links.apply) + '" target="_blank" rel="noopener noreferrer">' + (lang === 'ar' ? 'التقديم المباشر' : 'Direct application') + '</a></li>' +
          (o.links.university ? '<li><a href="' + esc(o.links.university) + '" target="_blank" rel="noopener noreferrer">' + (lang === 'ar' ? 'صفحة الجامعة/الجهة' : 'University / host page') + '</a></li>' : '') +
          (o.links.platform ? '<li><a href="' + esc(o.links.platform) + '" target="_blank" rel="noopener noreferrer">' + (lang === 'ar' ? 'منصة العمل المصرية — وزارة العمل (التقديم بحساب مواطن مجاني)' : 'Egypt Labour platform (free citizen account required)') + '</a></li>' : '') +
          (o.links.organizer ? '<li><a href="' + esc(o.links.organizer) + '" target="_blank" rel="noopener noreferrer">' + (lang === 'ar' ? 'موقع الجهة المنظمة' : 'Organiser site') + '</a></li>' : '') +
        '</ul></div>' +
      '</div></div>';
  }

  /* ---------- alerts ---------- */
  function initAlerts() {
    var form = $('#alerts'); if (!form) return;
    fillSelect(form.elements.field, L.fields, 'كل المجالات');
    fillSelect(form.elements.level, L.levels, 'كل المراحل');
    fillSelect(form.elements.country, L.countries, 'كل الدول');
    var KEY = 'ezz_opps_alerts';
    function load() { try { return JSON.parse(localStorage.getItem(KEY) || '[]'); } catch (e) { return []; } }
    function save(a) { try { localStorage.setItem(KEY, JSON.stringify(a)); } catch (e) {} }
    function paint() {
      var a = load(), box = $('#alertList');
      if (!box) return;
      box.innerHTML = a.length ? a.map(function (x, i) {
        var matched = filterList(O, { field: x.field, level: x.level, country: x.country, status: 'open' });
        return '<div class="panel" style="margin-bottom:.6rem"><div class="row" style="justify-content:space-between">' +
          '<b>' + esc(x.name || (lang === 'ar' ? 'تنبيه' : 'Alert')) + '</b>' +
          '<button class="btn btn-ghost btn-sm" data-del="' + i + '">' + (lang === 'ar' ? 'حذف' : 'Delete') + '</button></div>' +
          '<div class="muted" style="font-size:.82rem">' + esc([x.field ? nameOf('fields', x.field) : '', x.level ? nameOf('levels', x.level) : '', x.country ? nameOf('countries', x.country) : '', x.within ? ((lang === 'ar' ? 'تنتهي خلال ' : 'ends within ') + x.within + (lang === 'ar' ? ' يومًا' : ' days')) : ''].filter(Boolean).join(' · ')) + '</div>' +
          '<div style="font-size:.85rem;margin-top:.3rem">' + (lang === 'ar' ? 'مطابقات مفتوحة الآن: ' : 'Open matches now: ') + '<b>' + matched.length + '</b></div>' +
        '</div>';
      }).join('') : '<div class="empty">' + (lang === 'ar' ? 'لا توجد تنبيهات محفوظة بعد.' : 'No saved alerts yet.') + '</div>';
      $$('[data-del]', box).forEach(function (b) {
        b.addEventListener('click', function () { var a = load(); a.splice(Number(b.getAttribute('data-del')), 1); save(a); paint(); toast(lang === 'ar' ? 'تم حذف التنبيه' : 'Alert removed'); });
      });
    }
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var a = load();
      a.push({ name: form.elements.name.value || 'تنبيه', field: form.elements.field.value, level: form.elements.level.value, country: form.elements.country.value, within: form.elements.within.value });
      save(a); form.reset(); paint(); toast(lang === 'ar' ? 'تم حفظ التنبيه على هذا الجهاز' : 'Alert saved on this device');
    });
    paint();
  }

  document.addEventListener('DOMContentLoaded', function () { bindLang(); boot(); });
  window.EZZ_OPPS = { all: function () { return O; }, lookups: function () { return L; }, meta: function () { return META; }, reload: boot };
})();
