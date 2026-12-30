/* بحث متقدم — محرك واحد على الموارد (781) والفرص (60) والخدمات (51).
   التطبيع العربي من search-ar.js: ألف/ياء/تاء مربوطة/تشكيل/أرقام/«ال» + تحمّل خطأ إملائي واحد. */
(function () {
  'use strict';
  var AR = window.EzzAR;
  var DATA = null, LAB = {};
  var ST = { tab: 'res', q: '', sort: 'rel', f: {} };
  var PQ = { words: [], phrases: [], neg: [] };
  var TABS = [['res', 'موارد'], ['opp', 'فرص'], ['srv', 'خدمات']];
  var FACETS = {
    res: [['s', 'المكتبة'], ['c', 'التصنيف الفرعي'], ['t', 'النوع'], ['f', 'المجانية'], ['l', 'اللغة'], ['hot', 'مميز'], ['ar', 'نسخة مؤرشفة']],
    opp: [['kind', 'النوع'], ['state', 'الموعد'], ['status', 'الحالة'], ['country', 'الدولة'], ['mode', 'طريقة العمل'], ['field', 'المجال'], ['lang', 'لغة الدراسة']],
    srv: [['sub', 'القسم'], ['cat', 'التصنيف'], ['aud', 'الجمهور']]
  };
  var SRC = { res: 'resources', opp: 'opps', srv: 'services' };
  // قاموس مرادفات عربي (٢٩ ديسمبر). كل مدخل: الكلمة اللي الزائر بيكتبها -> كل الصيغ
  // اللي بتعنيلها في المكتبة. القاعدة: أي صيغة تطابق = الكلمة اتطابقت.
  var SYN = {
    'ماجستير': ['ماجستير', 'ماستر', 'ماجيستير', 'دراسات عليا', 'postgraduate', 'master'],
    'منحة': ['منحة', 'منح', 'بعثة', 'بعثات', 'تمويل', 'scholarship', 'scholarships'],
    'بديل': ['بديل', 'بدائل', 'عوض', 'alternative', 'alternatives'],
    'كورس': ['كورس', 'كورسات', 'دورة', 'دورات', 'تدريب', 'course', 'courses'],
    'فيديو': ['فيديو', 'مونتاج', 'تحرير', 'video'],
    'صورة': ['صورة', 'صور', 'تصميم', 'image', 'images'],
    'وظيفة': ['وظيفة', 'وظائف', 'شغل', 'توظيف', 'job', 'jobs'],
    'قانون': ['قانون', 'قوانين', 'تشريع', 'لائحة', 'law', 'laws']
  };
  var $ = function (id) { return document.getElementById(id); };
  function val(v) { return Array.isArray(v) ? v.map(String) : (v === undefined || v === null || v === '' ? [] : [String(v)]); }
  function lbl(k, v) { return (LAB[k] && LAB[k][v]) || v; }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]; }); }

  function prep() {
    var L = DATA.meta.labels;
    LAB = { s: L.secs, sub: L.subs, field: L.fields, country: L.countries, lang: L.languages,
            kind: L.kinds, status: L.statuses, mode: L.modes, c: {}, t: {}, f: {}, l: {}, aud: {}, cat: {} };
    DATA.resources.forEach(function (r) {
      r._hay = [r.n, r.e, r.s, r.c, r.t, r.f, r.l, r.d || '', (r.tags || []).join(' '), lbl('s', r.s)].join(' ');
      r._norm = AR.normalize(r._hay);
    });
    DATA.opps.forEach(function (r) {
      r._hay = [r.n, r.o, r.s, lbl('kind', r.kind), lbl('country', r.country), lbl('mode', r.mode),
                (r.field || []).map(function (f) { return lbl('field', f); }).join(' ')].join(' ');
      r._norm = AR.normalize(r._hay);
    });
    DATA.services.forEach(function (r) {
      r._hay = [r.n, r.ent, r.cat, lbl('sub', r.sub), (r.aud || []).join(' ')].join(' ');
      r._norm = AR.normalize(r._hay);
    });
  }

  function parseQ(q) {
    PQ = { words: [], phrases: [], neg: [] };
    var re = /"([^"]*)"|(\S+)/g, m;
    while ((m = re.exec(q || ''))) {
      if (m[1]) { var p = AR.normalize(m[1]); if (p) PQ.phrases.push(p); }
      else {
        var t = m[2];
        if (t.charAt(0) === '-' && t.length > 1) { var n = AR.normalize(t.slice(1)); if (n) PQ.neg.push(n); }
        else PQ.words.push(t);
      }
    }
  }
  // (٢٩ ديسمبر) ترتيب بالأهمية: الكلمة الأندر وزنها أعلى («فوتوشوب» أهم من «بديل»).
  var IDF = {}, DF = {}, IDF_N = 0;
  function computeIDF() {
    IDF = {}; DF = {};
    var all = DATA.resources.concat(DATA.opps, DATA.services);
    IDF_N = all.length || 1;
    PQ.words.forEach(function (w) {
      var forms = SYN[w] || [w], df = 0;
      all.forEach(function (r) {
        var h = r._norm || '', k, ok = false;
        for (k = 0; k < forms.length; k++) {
          if (AR.match(r._hay, forms[k])) { ok = true; break; }
        }
        if (ok) df++;
      });
      IDF[w] = Math.log((IDF_N + 1) / (df + 1)) + 1;
      DF[w] = df;
    });
    // شرط الكلمة الأندر (٢٩ ديسمبر): في استعلام من كلمتين أو أكتر، السجل لازم يحتوي
    // أقل الكلمات شيوعًا. لو مفيش ولا سجل بيحتويها، الشرط بيتشال وبنرجع للمطابقة بأي
    // كلمة + اللافتة — ممنوع الشرط يخلّي نتيجة موجودة تبقى صفر.
    PQ.rarest = null;
    PQ.rarestAny = false;
    if (PQ.words.length > 1) {
      var best = null, bd = 1e9;
      PQ.words.forEach(function (w) { if (DF[w] < bd) { bd = DF[w]; best = w; } });
      PQ.rarest = best;
      PQ.rarestAny = bd > 0;
    }
  }
  function hasForm(r, w) {
    var forms = SYN[w] || [w], k;
    for (k = 0; k < forms.length; k++) if (AR.match(r._hay, forms[k])) return true;
    return false;
  }
  function idfScore(r) {
    var t = 0;
    PQ.words.forEach(function (w) {
      var forms = SYN[w] || [w], k;
      for (k = 0; k < forms.length; k++) {
        if (AR.match(r._hay, forms[k])) { t += IDF[w] || 0; break; }
      }
    });
    return t;
  }

  function passQ(r) {
    var i;
    for (i = 0; i < PQ.phrases.length; i++) if (r._norm.indexOf(PQ.phrases[i]) < 0) return false;
    for (i = 0; i < PQ.neg.length; i++) if (r._norm.indexOf(PQ.neg[i]) > -1) return false;
    // (٢٩ ديسمبر) كان بيطالب بكل الكلمات في نفس السجل، فـ«بديل الفوتوشوب» بيرجع صفر
    // حتى لو فيه سجل بيقول «بديل». الصح: أي كلمة تكفي، والترتيب بعدد الكلمات المطابقة.
    if (PQ.words.length) {
      var hit = 0, exact = 0, w, k, forms, ok;
      for (w = 0; w < PQ.words.length; w++) {
        forms = SYN[PQ.words[w]] || [PQ.words[w]];
        ok = false;
        for (k = 0; k < forms.length; k++) {
          // الصيغة اللاتينية بتطابق كلمة كاملة: «master» ما تطابقش «Toastmasters»
          if (/^[a-z0-9 ]+$/.test(forms[k])) {
            if (new RegExp('(^|[^a-z0-9])' + forms[k].replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '([^a-z0-9]|$)').test(r._norm)) { ok = true; break; }
          } else if (AR.match(r._hay, forms[k])) { ok = true; break; }
        }
        if (ok) hit++;
        // الكلمة الأصلية (مش المرادف) بتاخد أولوية في الترتيب: اللي اسمه فيه
        // «ماجستير» بيسبق اللي اسمه «ماستر» بس.
        if (AR.match(r._hay, PQ.words[w])) exact++;
      }
      if (!hit) return false;
      if (PQ.rarest && PQ.rarestAny && !hasForm(r, PQ.rarest)) return false;
      r._hits = hit;
      r._exact = exact;
    }
    return true;
  }
  function passFacets(r, skip) {
    var fs = FACETS[ST.tab];
    for (var i = 0; i < fs.length; i++) {
      var k = fs[i][0];
      if (k === skip) continue;
      var sel = ST.f[k];
      if (!sel || !sel.length) continue;
      var vs = val(r[k]);
      if (!vs.some(function (v) { return sel.indexOf(v) > -1; })) return false;
    }
    return true;
  }
  function score(r) {
    if (!PQ.words.length) return r.hot === '1' ? 2 : 1;
    // الأولوية لعدد الكلمات المطابقة، وبعدها جودة المطابقة (الاسم قبل الوصف)
    // (١) عدد الكلمات المطابقة (٢) أهمية الكلمة الأندر (٣) الكلمة الأصلية قبل المرادف
    return (r._hits || 0) * 1e6 + idfScore(r) * 1e3 + (r._exact || 0) * 1e2 + AR.score(r.n || '', r._hay, PQ.words.join(' '));
  }
  function rows() { return DATA[SRC[ST.tab]]; }
  function filtered(skip) { return rows().filter(function (r) { return passQ(r) && passFacets(r, skip); }); }

  function sortRows(list) {
    var c = ST.sort;
    return list.sort(function (a, b) {
      if (c === 'rel') { var d = score(b) - score(a); if (d) return d; }
      if (c === 'name') return String(a.n).localeCompare(String(b.n), 'ar');
      if (c === 'new') return String(b.v || b.dl || '').localeCompare(String(a.v || a.dl || ''));
      if (c === 'lib') { var x = String(lbl('s', a.s) || '').localeCompare(String(lbl('s', b.s) || ''), 'ar'); if (x) return x; }
      return 0;
    });
  }

  function chip(k, v) {
    return '<button type="button" class="sa-chip" data-k="' + esc(k) + '" data-v="' + esc(v) + '">' +
      esc(lbl(k, v)) + ' <span aria-hidden="true">×</span></button>';
  }
  function renderChips() {
    var out = [];
    Object.keys(ST.f).forEach(function (k) { (ST.f[k] || []).forEach(function (v) { out.push(chip(k, v)); }); });
    if (ST.q) out.push('<button type="button" class="sa-chip" data-k="q" data-v="' + esc(ST.q) + '">«' + esc(ST.q) + '» <span aria-hidden="true">×</span></button>');
    $('saChips').innerHTML = out.join('');
  }
  function renderFacets() {
    var fs = FACETS[ST.tab], html = '';
    fs.forEach(function (f) {
      var k = f[0], base = filtered(k);
      var counts = {};
      base.forEach(function (r) { val(r[k]).forEach(function (v) { counts[v] = (counts[v] || 0) + 1; }); });
      var sel = ST.f[k] || [];
      var keys = Object.keys(counts).filter(function (v) { return counts[v] > 0 || sel.indexOf(v) > -1; });
      keys.sort(function (a, b) { return counts[b] - counts[a]; });
      if (!keys.length) return;
      html += '<details class="sa-facet"' + (sel.length || !html ? ' open' : '') + '><summary>' + esc(f[1]) +
        (sel.length ? ' <b>(' + sel.length + ')</b>' : '') + '</summary><div class="sa-opts">';
      keys.forEach(function (v) {
        var on = sel.indexOf(v) > -1;
        html += '<label class="sa-opt' + (on ? ' on' : '') + '"><input type="checkbox" data-k="' + esc(k) + '" value="' + esc(v) + '"' + (on ? ' checked' : '') + '> ' +
          esc(lbl(k, v)) + ' <i>' + counts[v] + '</i></label>';
      });
      html += '</div></details>';
    });
    $('saFacets').innerHTML = html || '<p class="sa-none">مفيش فلاتر للنتائج الحالية.</p>';
  }

  function cardRes(r) {
    return '<article class="sa-card"><h3><a href="' + esc(r.u || '#') + '" target="_blank" rel="noopener">' + esc(r.n) + '</a></h3>' +
      (r.e ? '<p class="sa-en">' + esc(r.e) + '</p>' : '') +
      '<p class="sa-meta">' + esc(lbl('s', r.s)) + ' · ' + esc(r.t || '') + (r.f ? ' · ' + esc(r.f) : '') +
      (r.l ? ' · ' + esc(r.l) : '') + (r.v ? ' · آخر فحص للرابط ' + esc(r.v) : '') + '</p></article>';
  }
  function cardOpp(r) {
    var st = { 'متاح': 'ok', 'قرب يقفل': 'soon', 'مفتوح دائم': 'open', 'غير محدد': 'unk', 'انتهى': 'over' }[r.state] || 'unk';
    return '<article class="sa-card"><h3><a href="' + esc(r.u || '#') + '" target="_blank" rel="noopener">' + esc(r.n) + '</a></h3>' +
      '<p class="sa-meta">' + esc(lbl('kind', r.kind)) + ' · ' + esc(lbl('country', r.country) || '') +
      (r.mode ? ' · ' + esc(lbl('mode', r.mode)) : '') + '</p>' +
      '<p class="sa-meta"><span class="sa-dl ' + st + '">' + esc(r.state) + '</span>' + (r.dl ? ' · آخر موعد ' + esc(r.dl) : '') + '</p></article>';
  }
  function cardSrv(r) {
    return '<article class="sa-card"><h3><a href="' + esc(r.u || '#') + '" target="_blank" rel="noopener">' + esc(r.n) + '</a></h3>' +
      '<p class="sa-meta">' + esc(lbl('sub', r.sub)) + (r.ent ? ' · ' + esc(r.ent) : '') + '</p></article>';
  }

  function render() {
    parseQ(ST.q);
    computeIDF();
    // (٣٠ ديسمبر ٢٠٢٦) نفس الوجهة كانت بتظهر مرتين (منحة تركيا وزمالة كاوست
    // كل واحد ظهر مرتين في «تأمين صحي»): السجلات مختلفة في الاسم ونفس الرابط.
    // الترتيب بيحصل الأول، وبعدين بنشيل أي تكرار لنفس الـURL — فيفضل الأعلى ترتيبًا.
    var seenU = {};
    var list = sortRows(filtered()).filter(function (r) {
      var k = (r.u || '').replace(/\/+$/, '').toLowerCase();
      if (!k) return true;
      if (seenU[k]) return false;
      seenU[k] = 1;
      return true;
    });
    var html = list.slice(0, 60).map(function (r) {
      return ST.tab === 'res' ? cardRes(r) : ST.tab === 'opp' ? cardOpp(r) : cardSrv(r);
    }).join('');
    if (!list.length) {
      var relax = rows().filter(function (r) { return passFacets(r); }).slice(0, 3);
      html = '<div class="sa-empty"><p><strong>مفيش نتائج.</strong> جرّب كلمة أقصر، أو شيل فلتر من الشمال.</p>' +
        (relax.length ? '<p class="sa-sug">أقرب حاجة في نفس القسم:</p>' + relax.map(function (r) {
          return '<p class="sa-sugitem">• ' + esc(r.n) + '</p>';
        }).join('') : '') + '</div>';
    } else if (list.length > 60) {
      html += '<p class="sa-more">بيبان أول 60 من ' + list.length + ' — ضيّق البحث أو استخدم فلتر.</p>';
    }
    if (PQ.words.length > 1 && list.length) {
      var full = list.some(function (r) { return (r._hits || 0) === PQ.words.length; });
      if (!full) {
        html = '<p class="sa-more">مفيش نتيجة مطابقة لكل الكلمات — دي أقرب النتائج.</p>' + html;
      }
    }
    $('saResults').innerHTML = html;
    var _c = (DATA.meta && DATA.meta.counts) || {};
    if ($('saHeroRes') && _c.resources != null) $('saHeroRes').textContent = _c.resources;
    if ($('saHeroOpp') && _c.opps != null) $('saHeroOpp').textContent = _c.opps;
    if ($('saHeroSrv') && _c.services != null) $('saHeroSrv').textContent = _c.services;
    $('saCount').textContent = list.length + ' نتيجة';
    TABS.forEach(function (t) {
      var n = DATA[SRC[t[0]]].filter(passQ).length;
      var b = $('saCnt-' + t[0]); if (b) b.textContent = n;
      var el = document.querySelector('.sa-tab[data-tab="' + t[0] + '"]');
      if (el) el.setAttribute('aria-selected', t[0] === ST.tab ? 'true' : 'false');
    });
    renderChips(); renderFacets(); syncURL();
  }

  function syncURL() {
    var p = new URLSearchParams();
    if (ST.tab !== 'res') p.set('tab', ST.tab);
    if (ST.q) p.set('q', ST.q);
    if (ST.sort !== 'rel') p.set('sort', ST.sort);
    Object.keys(ST.f).forEach(function (k) { if (ST.f[k] && ST.f[k].length) p.set('f_' + k, ST.f[k].join(',')); });
    var qs = p.toString();
    try { history.replaceState(null, '', qs ? '?' + qs : location.pathname); } catch (e) {}
  }
  function readURL() {
    var p = new URLSearchParams(location.search);
    ST.tab = p.get('tab') || 'res';
    if (!SRC[ST.tab]) ST.tab = 'res';
    ST.q = p.get('q') || '';
    ST.sort = p.get('sort') || 'rel';
    p.forEach(function (v, k) { if (k.indexOf('f_') === 0) ST.f[k.slice(2)] = v.split(',').filter(Boolean); });
    $('saQ').value = ST.q; $('saSort').value = ST.sort;
  }
  function clearAll() { ST.q = ''; ST.f = {}; $('saQ').value = ''; render(); }

  function bind() {
    $('saQ').addEventListener('input', function () { ST.q = this.value; render(); });
    $('saSort').addEventListener('change', function () { ST.sort = this.value; render(); });
    document.addEventListener('click', function (e) {
      var t = e.target.closest ? e.target.closest('.sa-chip,.sa-tab,[data-k]') : null;
      if (!t) return;
      if (t.classList.contains('sa-tab')) { ST.tab = t.getAttribute('data-tab'); ST.f = {}; render(); return; }
      if (t.classList.contains('sa-chip')) {
        var k = t.getAttribute('data-k'), v = t.getAttribute('data-v');
        if (k === 'q') { ST.q = ''; $('saQ').value = ''; }
        else ST.f[k] = (ST.f[k] || []).filter(function (x) { return x !== v; });
        render(); return;
      }
      if (t.tagName === 'INPUT' && t.type === 'checkbox') {
        var kk = t.getAttribute('data-k'), vv = t.value;
        ST.f[kk] = ST.f[kk] || [];
        if (t.checked) { if (ST.f[kk].indexOf(vv) < 0) ST.f[kk].push(vv); }
        else ST.f[kk] = ST.f[kk].filter(function (x) { return x !== vv; });
        render();
      }
    });
    document.addEventListener('change', function (e) {
      var t = e.target;
      if (!t || t.type !== 'checkbox' || !t.getAttribute('data-k')) return;
      var kk = t.getAttribute('data-k'), vv = t.value;
      ST.f[kk] = ST.f[kk] || [];
      if (t.checked) { if (ST.f[kk].indexOf(vv) < 0) ST.f[kk].push(vv); }
      else ST.f[kk] = ST.f[kk].filter(function (x) { return x !== vv; });
      render();
    });
    $('saClear').addEventListener('click', clearAll);
    document.addEventListener('keydown', function (e) {
      if (e.key === '/' && document.activeElement !== $('saQ')) { e.preventDefault(); $('saQ').focus(); }
    });
  }

  fetch('data/sa-index.json', { cache: 'no-cache' })
    .then(function (r) { return r.json(); })
    .then(function (d) { DATA = d; prep(); readURL(); bind(); render(); })
    .catch(function () {
      $('saResults').innerHTML = '<p class="sa-none">تعذّر تحميل الفهرس. حدّث الصفحة.</p>';
    });
})();
