/* lib-shell.js — بحث المكتبة الداخلية + بوت المساعد (محرك محلي، صفر استدعاء خارجي).
   كل حاجة بتتبني من كروت الصفحة نفسها: البحث بيفلتر كروت مكتبته بس، والبوت بيجاوب
   من نفس الكروت — مستحيل يخترع معلومة مش في المكتبة. */
(function () {
  'use strict';
  // حارس تحميل مزدوج: لو السكربت اتحمّل مرتين (نسخة بـ?v= ونسخة بدونها) كان
  // بيحقن مربع بحث في كل مرة → مربعين متطابقين فوق بعض (٢٨ ديسمبر).
  if (window.__ezzLibShell) return;
  window.__ezzLibShell = true;
  var page = document.body;
  if (!page.hasAttribute('data-lib-shell')) return;

  var grid = document.querySelector('.grid-cards');
  /* صفحات زي `/laws/` مالهاش شبكة كروت: النصوص في `<ul class="idx">` كروابط.
     البحث فيها لازم يفلتر اللي الزائر شايفه، مش يروح على فهرس تاني. */
  var idxList = document.querySelector('ul.idx');
  var hero = document.querySelector('.hero .hero-in');
  var h1 = document.querySelector('.hero h1');
  if (!hero || !h1) return;
  /* PORTAL: صفحة أقسام (بوابة الفرص) — مفيش شبكة كروت، فالبحث بيقرا بيانات
     الفرص نفسها (ملف فهرس واحد) وبيرسم نتائج تحت الخانة. */
  var PORTAL = !grid && !idxList;
  var LIB = (h1.textContent || '').trim();

  /* ---------- وضع المكتبة المقيّدة (data-lib-scope) ----------
     صفحات مفيهاش شبكة كروت (القانونية/الإسلامية/الخدمات/الكتب) فمفيش كروت
     تتفلتر. بدل ما البحث يروح للفهرس العام ويرجّع موارد قسم تاني، بنقرا فهرس
     واحد ونفلتره بالقسم. القسم من data-lib-scope، مش نص مكتوب في الصفحة. */
  var SCOPE = (page.getAttribute('data-lib-scope') || '').trim();
  var SCOPE_FILE = {
    law: '/data/sa-index.json', book: '/data/sa-index.json', life: '/data/sa-index.json',
    islamic: '/data/islamic-index.json', lit: '/data/lit-index.json'
  };

  function scopedPool(data) {
    if (SCOPE === 'islamic') {
      return (data.items || []).map(function (i) {
        // التصنيف جزء من نص البحث: «الصلاة» لازم تلاقي مصادر قسم الصلاة،
        // مش بس اللي اسمها فيه الكلمة.
        return { name: i.n || '', en: i.e || '', desc: i.d || '',
                 tags: (i.tags || []).concat(i.cat ? [i.cat] : []),
                 url: i.u || '#', org: i.cat || '' };
      });
    }
    if (SCOPE === 'life') {
      return (data.services || []).map(function (s) {
        return { name: s.n || '', en: '', desc: s.cat || '', tags: [], url: s.u || '#', org: s.ent || '' };
      });
    }
    return (data.resources || []).filter(function (r) { return r.s === SCOPE; })
      .map(function (r) {
        return { name: r.n || '', en: r.e || '', desc: r.d || '', tags: r.tags || [],
                 url: r.u || '#', org: r.c || '' };
      });
  }

  /* ---------- تطبيع عربي ---------- */
  var DIAC = /[\u064B-\u0652\u0670\u0640]/g;
  function norm(s) {
    return (s || '')
      .replace(DIAC, '')
      .replace(/[أإآٱ]/g, 'ا').replace(/ى/g, 'ي').replace(/ة/g, 'ه')
      .replace(/ؤ/g, 'و').replace(/ئ/g, 'ي')
      .replace(/[^\u0600-\u06FF0-9a-zA-Z ]+/g, ' ')
      .replace(/\s+/g, ' ').trim().toLowerCase();
  }
  var STOP = ('من في على عن الى إلى ما ماذا هل هو هي هم مع او أو ثم كل بعض اي أي كيف اين أين ' +
              'لي ليه لماذا فيه فيها اللي الذي التي ده دي هذا هذه عند عندي عايز عاوز ابحث ابحث عن').split(/\s+/);
  function tokens(s) {
    return norm(s).split(' ').filter(function (t) { return t && t.length > 1 && STOP.indexOf(t) < 0; });
  }

  /* ---------- فهرس من الكروت ---------- */
  var items = null;
  function index() {
    if (items) return items;
    items = [];
    if (!grid) {
      var lis = idxList ? idxList.querySelectorAll('li') : [];
      for (var k = 0; k < lis.length; k++) {
        var li = lis[k];
        var a0 = li.querySelector('a[href]');
        var cnt = li.querySelector('.cnt');
        var bdg = li.querySelector('.badge');
        var nm = a0 ? (a0.textContent || '').trim() : (li.textContent || '').trim();
        var ds = [cnt ? cnt.textContent : '', bdg ? bdg.textContent : ''].join(' ').trim();
        items.push({
          el: li, name: nm, en: '', desc: ds, tags: [],
          url: a0 ? a0.getAttribute('href') : '',
          nName: norm(nm), nEn: '', nDesc: norm(ds), nTags: ''
        });
      }
      return items;
    }
    var cards = grid.querySelectorAll('.rcard');
    for (var i = 0; i < cards.length; i++) {
      var c = cards[i];
      var h3 = c.querySelector('h3');
      var en = h3 ? (h3.querySelector('small') || {}).textContent || '' : '';
      var name = h3 ? (h3.textContent || '').replace(en, '').trim() : '';
      var p = c.querySelector('p');
      var tags = [];
      var tEls = c.querySelectorAll('.tags .tag');
      for (var j = 0; j < tEls.length; j++) tags.push((tEls[j].textContent || '').trim());
      var a = c.querySelector('a[href]');
      items.push({
        el: c, name: name, en: en, desc: p ? (p.textContent || '').trim() : '',
        tags: tags, url: a ? a.getAttribute('href') : '',
        nName: norm(name), nEn: norm(en), nDesc: norm(p ? p.textContent : ''),
        nTags: norm(tags.join(' '))
      });
    }
    return items;
  }

  function score(it, ts) {
    var s = 0;
    for (var i = 0; i < ts.length; i++) {
      var t = ts[i];
      if (it.nName.indexOf(t) === 0) s += 6;
      else if (it.nName.indexOf(t) >= 0) s += 4;
      if (it.nEn.indexOf(t) >= 0) s += 3;
      if (it.nTags.indexOf(t) >= 0) s += 2;
      if (it.nDesc.indexOf(t) >= 0) s += 1;
    }
    return s;
  }
  function search(q) {
    var ts = tokens(q);
    if (!ts.length) return null;
    if (PORTAL) return portalSearch(ts);
    return index().map(function (it) { return { it: it, s: score(it, ts) }; })
      .filter(function (x) { return x.s > 0; })
      .sort(function (a, b) { return b.s - a.s; });
  }

  /* ---------- وضع البوابة: بيانات الفرص + كروت الأقسام ---------- */
  var oppState = 'idle';           // idle | loading | ready | failed
  var oppItems = null;
  var waiting = [];

  function sections() {
    var out = [];
    var els = document.querySelectorAll('.scard');
    for (var i = 0; i < els.length; i++) {
      var a = els[i];
      var h3 = a.querySelector('h3'), p = a.querySelector('p');
      var nm = h3 ? (h3.textContent || '').trim() : '';
      var ds = p ? (p.textContent || '').trim() : '';
      out.push({ name: nm, en: '', desc: ds, tags: [], org: '', url: a.getAttribute('href') || '',
                 nName: norm(nm), nEn: '', nDesc: norm(ds), nTags: '' });
    }
    return out;
  }

  function oppPool() {
    if (oppItems) return oppItems;
    oppItems = (oppData || []).map(function (o) {
      /* نتيجة من فهرس مقيّد (scope): الحقول عربية عادية مش حقول الفرص المختصرة. */
      if (o && o.name !== undefined) {
        return { name: o.name, en: o.en || '', desc: o.desc || '', tags: o.tags || [],
                 org: o.org || '', url: o.url || '#',
                 nName: norm(o.name + ' ' + (o.org || '')), nEn: norm(o.en || ''),
                 nDesc: norm(o.desc || ''), nTags: norm((o.tags || []).join(' ')) };
      }
      var url = 'opportunity.html?id=' + encodeURIComponent(o.id || '');
      return { name: o.n || o.ne || '', en: o.ne || '', desc: o.s || '',
               tags: o.t || [], org: o.o || '', url: url,
               nName: norm((o.n || '') + ' ' + (o.o || '')), nEn: norm(o.ne || ''),
               nDesc: norm(o.s || ''), nTags: norm((o.t || []).join(' ')) };
    });
    return oppItems;
  }

  var oppData = null;
  function loadOpps() {
    if (oppState === 'loading' || oppState === 'ready' || oppState === 'failed') return;
    oppState = 'loading';
    if (SCOPE && SCOPE_FILE[SCOPE]) {
      fetch(SCOPE_FILE[SCOPE], { cache: 'force-cache' })
        .then(function (r) { if (!r.ok) throw new Error('bad status'); return r.json(); })
        .then(function (d) { oppData = scopedPool(d); oppState = 'ready'; flush(); })
        .catch(function () { oppState = 'failed'; hideDeadSearch(); flush(); });
      return;
    }
    fetch('assets/data/search-index.json', { cache: 'force-cache' })
      .then(function (r) { if (!r.ok) throw new Error('bad status'); return r.json(); })
      .then(function (d) { oppData = (d && d.items) || []; oppState = 'ready'; flush(); })
      .catch(function () { oppState = 'failed'; hideDeadSearch(); flush(); });
  }
  function hideDeadSearch() {
    // (٣١ ديسمبر) صفحة زي `/laws/` فيها خانة البحث بس مفيش شبكة كروت ولا فهرس
    // فرص، فالبحث مابيلاقي حاجة ويعمل ولا حاجة — والزائر بيكتب ومايحصلش حاجة.
    // خانة بحث بتوعد ومابتعملش حاجة = عيب. بنخفيها بدل ما نسيبها ميتة.
    try {
      var box = document.querySelector('.libsearch');
      if (box) { box.hidden = true; box.style.display = 'none'; }
    } catch (e) {}
  }
  function flush() {
    var w = waiting; waiting = [];
    w.forEach(function (fn) { try { fn(); } catch (e) {} });
  }
  function whenReady(fn) {
    if (!PORTAL || oppState === 'ready' || oppState === 'failed') return fn();
    waiting.push(fn); loadOpps();
  }

  function portalSearch(ts) {
    var out = [];
    if (oppState === 'ready') {
      out = oppPool().map(function (it) { return { it: it, s: score(it, ts) }; })
        .filter(function (x) { return x.s > 0; });
    }
    if (SCOPE) return out.sort(function (a, b) { return b.s - a.s; });
    if (!out.length) {
      out = sections().map(function (it) { return { it: it, s: score(it, ts) }; })
        .filter(function (x) { return x.s > 0; });
    }
    out.sort(function (a, b) { return b.s - a.s; });
    return out;
  }

  /* ---------- خانه البحث ---------- */
  var box = document.createElement('div');
  box.className = 'libsearch';
  /* على الموبايل الضيق الاسم الطويل بيتقطع في نص الكلمة، فبنقصّر النص */
  function phText() {
    return (window.innerWidth <= 480) ? 'ابحث فى المكتبة…' : ('ابحث داخل ' + LIB + '…');
  }
  box.innerHTML = '<form class="searchbox" role="search">' +
    '<input type="search" autocomplete="off" aria-label="ابحث داخل ' + LIB + '" ' +
    'placeholder="' + phText() + '">' +
    '<button type="submit">ابحث</button></form>' +
    '<p class="libsearch-status" hidden></p>';
  var suggest = hero.querySelector('.hero-suggest');
  if (suggest) hero.insertBefore(box, suggest); else hero.appendChild(box);

  var input = box.querySelector('input');
  var phTmr = null;
  window.addEventListener('resize', function () {
    clearTimeout(phTmr);
    phTmr = setTimeout(function () { input.placeholder = phText(); }, 150);
  });
  var status = box.querySelector('.libsearch-status');
  var results = null;
  if (PORTAL) {
    results = document.createElement('div');
    results.className = 'libresults';
    results.hidden = true;
    box.appendChild(results);
  }

  /* البحث بقى مصدر واحد: بنحسب المطابقات هنا، وapp.js بيطبّقها مع الفلاتر
     عشان سطر «عدد الموارد» يفضل صح. لو app.js مش موجود (زى opps) بنفلتر هنا. */
  var matchSet = null;
  var LS = {
    q: '',
    has: function (el) { return !matchSet ? true : matchSet.indexOf(el) > -1; },
    clear: function () { input.value = ''; set(''); }
  };
  window.EzzLibSearch = LS;

  var cardsAll = null;
  function allCards() {
    // (٣١ ديسمبر) صفحات زي `/laws/` فيها حقل بحث المكتبة بس مفيش شبكة كروت
    // `.rcard`، فـ`grid` بيبقى null و`allCards()` بترمي TypeError عند أول
    // حرف — البحث بيسكت والزائر فاكر إنه بيبحث. لو مفيش شبكة، مفيش كروت.
    if (!grid) {
      if (!cardsAll) cardsAll = idxList ? Array.prototype.slice.call(idxList.querySelectorAll('li')) : [];
      return cardsAll;
    }
    if (!cardsAll) cardsAll = Array.prototype.slice.call(grid.querySelectorAll('.rcard'));
    return cardsAll;
  }
  function selfFilter() {
    var shown = 0;
    allCards().forEach(function (c) {
      var ok = !matchSet ? true : matchSet.indexOf(c) > -1;
      c.hidden = !ok; if (ok) shown++;
    });
    var cl = document.getElementById('countLine');
    if (cl) cl.textContent = 'عدد الموارد: ' + shown;
    var em = document.getElementById('empty');
    if (em) em.hidden = shown !== 0;
  }

  function renderPortal(res, q) {
    results.innerHTML = '';
    res.slice(0, 10).forEach(function (r) {
      var it = r.it;
      var a = document.createElement('a');
      a.className = 'libresult';
      a.href = it.url || '#';
      var b = document.createElement('b');
      b.textContent = it.name || it.en || '';
      a.appendChild(b);
      if (it.org) {
        var o = document.createElement('span');
        o.className = 'libresult-org'; o.textContent = it.org;
        a.appendChild(o);
      }
      if (it.desc) {
        var s = document.createElement('span');
        s.className = 'libresult-sum'; s.textContent = it.desc;
        a.appendChild(s);
      }
      if (it.tags && it.tags.length) {
        var tg = document.createElement('span');
        tg.className = 'libresult-tags'; tg.textContent = it.tags.slice(0, 4).join(' · ');
        a.appendChild(tg);
      }
      results.appendChild(a);
    });
    results.hidden = res.length === 0;
    status.hidden = false;
    if (oppState === 'failed') {
      status.textContent = 'بحث الأقسام بس — بيانات الفرص مش متاحة دلوقتي' +
        (res.length ? '' : ' · مفيش نتائج عن «' + q + '»');
    } else {
      var where = SCOPE ? ('داخل ' + LIB) : 'في الفرص';
      status.textContent = res.length
        ? ('نتائج البحث ' + where + ': ' + res.length + (res.length > 10 ? ' — بيظهر أول 10' : ''))
        : ('مفيش نتائج ' + where + ' عن «' + q + '»');
    }
  }

  function set(q) {
    var res = search(q);
    LS.q = (q || '').trim();
    matchSet = null;
    if (PORTAL) {
      if (res === null) { results.innerHTML = ''; results.hidden = true; status.hidden = true; status.textContent = ''; return; }
      renderPortal(res, q);
      return;
    }
    if (res === null) {
      status.hidden = true; status.textContent = '';
    } else {
      matchSet = res.map(function (r) { return r.it.el; });
      status.hidden = false;
      status.textContent = res.length
        ? ('نتائج البحث داخل ' + LIB + ': ' + res.length)
        : ('مفيش نتائج داخل ' + LIB + ' عن «' + q + '»');
    }
    if (window.EzzLibFilterActive) document.dispatchEvent(new Event('ezzlibq'));
    else selfFilter();
  }

  var tmr = null;
  input.addEventListener('input', function () {
    clearTimeout(tmr);
    var v = input.value;
    tmr = setTimeout(function () {
      if (PORTAL && v.trim()) whenReady(function () { set(v); });
      else set(v);
    }, 120);
  });
  box.querySelector('form').addEventListener('submit', function (e) {
    e.preventDefault(); clearTimeout(tmr); set(input.value);
    var first = allCards().filter(function (c) { return !c.hidden; })[0];
    if (first && input.value.trim()) first.scrollIntoView({ block: 'center', behavior: 'smooth' });
  });
})();
