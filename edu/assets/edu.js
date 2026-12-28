/* مكتبة عز التعليمية الذكية — edu.js */
(function () {
  'use strict';
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  var esc = function (s) {
    return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;')
      .replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  };
  var norm = function (s) {
    return String(s || '').toLowerCase()
      .replace(/[\u064B-\u0652\u0670\u0640]/g, '')
      .replace(/[أإآٱ]/g, 'ا').replace(/ى/g, 'ي').replace(/ؤ/g, 'و').replace(/ئ/g, 'ي').replace(/ة/g, 'ه')
      .replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
  };

  /* ---------- language ---------- */
  var LANG_KEY = 'ezz_edu_lang';
  function applyLang(lang) {
    var en = lang === 'en';
    document.documentElement.lang = en ? 'en' : 'ar';
    document.documentElement.dir = en ? 'ltr' : 'rtl';
    $$('[data-en]').forEach(function (el) {
      if (!el.hasAttribute('data-ar')) el.setAttribute('data-ar', el.textContent);
      el.textContent = en ? el.getAttribute('data-en') : el.getAttribute('data-ar');
    });
    var b = $('#langBtn'); if (b) b.textContent = en ? 'ع' : 'EN';
    try { localStorage.setItem(LANG_KEY, lang); } catch (e) {}
  }
  var langBtn = $('#langBtn');
  var saved = 'ar';
  try { saved = localStorage.getItem(LANG_KEY) || 'ar'; } catch (e) {}
  if (saved === 'en') applyLang('en');
  if (langBtn) langBtn.addEventListener('click', function () {
    applyLang(document.documentElement.lang === 'en' ? 'ar' : 'en');
  });

  /* ---------- mobile menu ---------- */
  var mb = $('#menuBtn');
  if (mb) mb.addEventListener('click', function () {
    var open = $('#navA').classList.toggle('open');
    $('#navB').classList.toggle('open');
    mb.setAttribute('aria-expanded', open ? 'true' : 'false');
  });

  /* ---------- free/type filter chips ---------- */
  $$('[data-filter]').forEach(function (bar) {
    var key = bar.getAttribute('data-filter');
    bar.addEventListener('click', function (e) {
      var b = e.target.closest('button[data-v]'); if (!b) return;
      $$('button', bar).forEach(function (x) { x.classList.remove('on'); });
      b.classList.add('on');
      var v = b.getAttribute('data-v');
      $$('#cards .rcard').forEach(function (c) {
        var ok = !v || c.getAttribute('data-' + key) === v;
        c.style.display = ok ? '' : 'none';
      });
    });
  });

  /* ---------- search ---------- */
  var idxEl = $('#idx');
  if (idxEl) {
    var DATA = [];
    try { DATA = JSON.parse(idxEl.textContent); } catch (e) {}
    var params = new URLSearchParams(location.search);
    var el = {
      q: $('#q'), stage: $('#fStage'), grade: $('#fGrade'), cur: $('#fCur'),
      subject: $('#fSubject'), type: $('#fType'), free: $('#fFree'), lang: $('#fLang'), sort: $('#fSort')
    };
    if (params.get('q')) el.q.value = params.get('q');
    ['stage', 'subject', 'type', 'free', 'lang'].forEach(function (k) {
      if (params.get(k) && el[k]) el[k].value = params.get(k);
    });
    if (params.get('school') && el.cur) el.cur.value = params.get('school');
    var stageOf = {};
    $$('#fGrade option').forEach(function (o) {
      var g = o.parentNode.getAttribute('label') || '';
      stageOf[o.value] = g;
    });
    var STAGE_LABEL = {};
    $$('#fStage option').forEach(function (o) { STAGE_LABEL[o.textContent] = o.value; });

    function cardHTML(r) {
      var freeAr = r.f === 'free' ? 'مجاني' : (r.f === 'limited' ? 'مجاني محدود' : 'مدفوع');
      var cls = r.f === 'free' ? 'ok' : (r.f === 'limited' ? 'warn' : 'bad');
      return '<article class="rcard"><div class="rcard-top"><span class="badge ' + cls + '">' + freeAr +
        '</span><span class="badge ghost">' + (r.l === 'ar' ? 'عربي' : 'إنجليزي') + '</span></div>' +
        '<h3><a href="' + esc(r.u) + '" target="_blank" rel="noopener noreferrer">' + esc(r.a) + '</a></h3>' +
        '<p class="rcard-en">' + esc(r.e) + '</p><p class="rcard-desc">' + esc(r.d) + '</p>' +
        (r.n ? '<p class="rcard-note">' + esc(r.n) + '</p>' : '') +
        '<div class="rcard-meta"><span>آخر فحص للرابط: ' + esc((r.v || '')) + '</span></div>' +
        '<a class="btn-open" href="' + esc(r.u) + '" target="_blank" rel="noopener noreferrer">افتح المصدر ↗</a></article>';
    }

    function run() {
      var q = norm(el.q.value);
      var grade = el.grade.value;
      var stage = el.stage.value || (grade ? (STAGE_LABEL[(stageOf[grade] || '').trim()] || '') : '');
      var cur = el.cur.value, subject = el.subject.value, type = el.type.value,
        free = el.free.value, lang = el.lang.value;
      var out = DATA.map(function (r) {
        var score = 0;
        if (q) {
          var hay = norm(r.a + ' ' + r.e + ' ' + r.d + ' ' + (r.n || ''));
          if (hay.indexOf(q) === -1) return null;
          score = norm(r.a).indexOf(q) === 0 ? 3 : (norm(r.a).indexOf(q) > -1 ? 2 : 1);
        }
        if (stage && r.s.indexOf(stage) === -1) return null;
        if (subject && r.b.indexOf(subject) === -1) return null;
        if (cur && r.c.indexOf(cur) === -1) return null;
        if (type && r.t.indexOf(type) === -1) return null;
        if (free && r.f !== free) return null;
        if (lang && r.l !== lang) return null;
        return { r: r, score: score };
      }).filter(Boolean);

      var sort = el.sort.value;
      out.sort(function (a, b) {
        if (sort === 'name') return a.r.a.localeCompare(b.r.a, 'ar');
        if (sort === 'free') return (a.r.f === 'free' ? 0 : 1) - (b.r.f === 'free' ? 0 : 1) || b.score - a.score;
        if (sort === 'stage') return (a.r.s[0] || '').localeCompare(b.r.s[0] || '');
        return b.score - a.score;
      });

      $('#results').innerHTML = out.map(function (x) { return cardHTML(x.r); }).join('');
      $('#count').textContent = out.length ? ('النتائج: ' + out.length + ' مصدرًا') : '';
      $('#noRes').hidden = out.length > 0;
    }

    $('#searchForm').addEventListener('submit', function (e) { e.preventDefault(); run(); });
    $$('.search-filters select').forEach(function (s) { s.addEventListener('change', run); });
    var t; el.q.addEventListener('input', function () { clearTimeout(t); t = setTimeout(run, 200); });
    run();
  }

  /* ---------- admin ---------- */
  var ADMIN_KEY = 'ezz_edu_items_v1';
  var form = $('#adminForm');
  if (form) {
    var read = function () { try { return JSON.parse(localStorage.getItem(ADMIN_KEY) || '[]'); } catch (e) { return []; } };
    var save = function (arr) { try { localStorage.setItem(ADMIN_KEY, JSON.stringify(arr)); } catch (e) {} };
    var msg = $('#afMsg');

    function render() {
      var arr = read();
      var tb = $('#adminTable tbody');
      tb.innerHTML = arr.map(function (it, i) {
        return '<tr><td>' + esc(it.ar) + '</td><td>' + esc(it.stage || '-') + '</td><td>' + esc(it.subject || '-') +
          '</td><td>' + esc(it.type || '-') + '</td><td>' + esc(it.free === 'free' ? 'مجاني' : (it.free === 'limited' ? 'محدود' : 'مدفوع')) +
          '</td><td><a href="' + esc(it.url) + '" target="_blank" rel="noopener noreferrer">فتح</a></td>' +
          '<td><button class="btn-ghost" data-del="' + i + '">حذف</button></td></tr>';
      }).join('');
      $('#listCount').textContent = arr.length ? (arr.length + ' عنصرًا في هذا المتصفح') : 'لا شيء بعد.';
    }

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var f = new FormData(form), o = {};
      f.forEach(function (v, k) { o[k] = String(v).trim(); });
      if (!/^https?:\/\//i.test(o.url)) { msg.textContent = 'الرابط يجب أن يبدأ بـ http أو https.'; msg.style.color = '#9B2C2C'; return; }
      o.added = new Date().toISOString().slice(0, 10);
      var arr = read(); arr.push(o); save(arr); render();
      msg.textContent = 'أُضيف في هذا المتصفح. لنشرها على الموقع صدّرها وسلّمها للمشرف ليراجع الروابط.';
      msg.style.color = '';
      form.reset();
    });

    document.addEventListener('click', function (e) {
      var b = e.target.closest ? e.target.closest('[data-del]') : null;
      if (!b) return;
      var arr = read(); arr.splice(Number(b.getAttribute('data-del')), 1); save(arr); render();
    });

    var exp = $('#expBtn');
    if (exp) exp.addEventListener('click', function () {
      var arr = read();
      if (!arr.length) { msg.textContent = 'لا يوجد ما يُصدَّر.'; return; }
      var blob = new Blob([JSON.stringify({ meta: { exported: new Date().toISOString().slice(0, 10), count: arr.length,
        library: 'مكتبة عز للذكاء الاصطناعي', url: 'https://ezz-library.pages.dev' }, resources: arr }, null, 1)], { type: 'application/json' });
      var a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = 'edu-added-items.json';
      a.click();
      setTimeout(function () { URL.revokeObjectURL(a.href); }, 3000);
      msg.textContent = 'تم التصدير. الملف لا يحتوي أي بيانات شخصية.';
    });

    var imp = $('#impFile');
    if (imp) imp.addEventListener('change', function () {
      var file = imp.files[0]; if (!file) return;
      var fr = new FileReader();
      fr.onload = function () {
        try {
          var j = JSON.parse(fr.result);
          var arr = Array.isArray(j) ? j : (j.resources || []);
          if (!arr.length) throw new Error('empty');
          save(read().concat(arr)); render();
          msg.textContent = 'تم الاستيراد: ' + arr.length + ' عنصرًا.';
        } catch (err) { msg.textContent = 'الملف غير صالح.'; msg.style.color = '#9B2C2C'; }
      };
      fr.readAsText(file);
    });

    var clr = $('#clrBtn');
    if (clr) clr.addEventListener('click', function () {
      if (confirm('حذف كل ما أضفته في هذا المتصفح؟')) { save([]); render(); msg.textContent = 'حُذف.'; }
    });

    render();
  }
})();

/* ---------- ask-the-library prompt builder ---------- */
(function () {
  var btn = document.getElementById('aiCopy');
  if (!btn) return;
  btn.addEventListener('click', function () {
    var box = document.getElementById('aiHelp');
    var topic = (document.getElementById('aiTopic').value || '').trim();
    var q = (document.getElementById('aiQ').value || '').trim();
    var msg = document.getElementById('aiMsg');
    if (!q && !topic) { msg.textContent = 'اكتب الموضوع أو سؤالك أولًا.'; return; }
    var prompt = 'أنا طالب في ' + box.getAttribute('data-grade') + '، وأدرس ' + box.getAttribute('data-subject') +
      ' (' + box.getAttribute('data-stage') + ')، المنهج: الحكومي العربي، الفصل الدراسي الأول.' +
      (topic ? '\nالدرس/الموضوع: ' + topic + '.' : '') +
      '\n' + (q || 'اشرح لي هذا الدرس ببساطة.') +
      '\n\nالمطلوب: اشرح بالفهم لا بالحفظ، بمثال من الحياة اليومية، واذكر ثلاثة أخطاء شائعة، ثم ثلاثة أسئلة أتحقق بها من فهمي (بدون إجابات).' +
      '\nاكتب بالعربية وبمستوى مناسب لصفّي. وذكّرني أنك مساعد للفهم وليس بديلًا عن المذاكرة أو المعلم.';
    var done = function () { msg.textContent = 'تم النسخ. الصقه في أي أداة ذكاء اصطناعي تستخدمها.'; };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(prompt).then(done, function () { fallback(); });
    } else { fallback(); }
    function fallback() {
      var ta = document.createElement('textarea');
      ta.value = prompt; document.body.appendChild(ta); ta.select();
      try { document.execCommand('copy'); done(); } catch (e) { msg.textContent = 'تعذّر النسخ تلقائيًا؛ انسخ النص يدويًا.'; }
      document.body.removeChild(ta);
    }
  });
})();
