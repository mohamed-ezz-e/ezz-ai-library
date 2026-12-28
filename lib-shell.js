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
  var hero = document.querySelector('.hero .hero-in');
  var h1 = document.querySelector('.hero h1');
  if (!hero || !h1) return;
  /* PORTAL: صفحة أقسام (بوابة الفرص) — مفيش شبكة كروت، فالبحث بيقرا بيانات
     الفرص نفسها (ملف فهرس واحد) وبيرسم نتائج تحت الخانة. */
  var PORTAL = !grid;
  var LIB = (h1.textContent || '').trim();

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
    fetch('assets/data/search-index.json', { cache: 'force-cache' })
      .then(function (r) { if (!r.ok) throw new Error('bad status'); return r.json(); })
      .then(function (d) { oppData = (d && d.items) || []; oppState = 'ready'; flush(); })
      .catch(function () { oppState = 'failed'; flush(); });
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
      status.textContent = res.length
        ? ('نتائج البحث في الفرص: ' + res.length + (res.length > 10 ? ' — بيظهر أول 10' : ''))
        : ('مفيش نتائج في الفرص عن «' + q + '»');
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

  /* ---------- البوت ---------- */
  var CHIPS = ['إيه أرخص بديل؟', 'حاجة مجانية بالكامل', 'أبدأ منين؟'];
  var btn = document.createElement('button');
  btn.type = 'button';
  btn.className = 'ezzbot-btn';
  btn.setAttribute('aria-label', 'بوت ' + LIB);
  btn.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="8" width="16" height="12" rx="3"/><circle cx="9" cy="14" r="1.4" fill="currentColor" stroke="none"/><circle cx="15" cy="14" r="1.4" fill="currentColor" stroke="none"/><path d="M12 8V4"/><circle cx="12" cy="3" r="1.6"/></svg>';
  btn.hidden = true;

  var panel = document.createElement('section');
  panel.className = 'ezzbot';
  panel.hidden = true;
  panel.setAttribute('role', 'dialog');
  panel.setAttribute('aria-label', 'بوت ' + LIB);
  panel.innerHTML = '<div class="ezzbot-hd"><b>بوت ' + LIB + '</b>' +
    '<button class="ezzbot-x" type="button" aria-label="إغلاق">×</button></div>' +
    '<div class="ezzbot-body" aria-live="polite"></div>' +
    '<div class="ezzbot-chips"></div>' +
    '<form class="ezzbot-form"><input type="text" autocomplete="off" aria-label="سؤالك" placeholder="اسأل عن حاجة في المكتبة دي…">' +
    '<button type="submit">إرسال</button></form>';
  document.body.appendChild(btn);
  document.body.appendChild(panel);

  var body = panel.querySelector('.ezzbot-body');
  var chips = panel.querySelector('.ezzbot-chips');
  var form = panel.querySelector('.ezzbot-form');
  var q = form.querySelector('input');

  function say(text, who) {
    var d = document.createElement('div');
    d.className = 'ezzbot-msg ' + (who || 'bot');
    d.textContent = text;
    body.appendChild(d);
    body.scrollTop = body.scrollHeight;
    return d;
  }
  function sayResults(list, question) {
    if (!list.length) {
      say('مالقيتش حاجة في ' + LIB + ' عن «' + question + '». جرّب كلمة تانية، أو استخدم خانه البحث فوق.');
      return;
    }
    var d = say('لقيت ' + list.length + ' نتيجة في ' + LIB + ':', 'bot');
    list.slice(0, 3).forEach(function (r) {
      var it = r.it;
      var wrap = document.createElement('span');
      wrap.className = 'ezzbot-hit';
      var b = document.createElement('b'); b.textContent = it.name || it.en;
      var sm = document.createElement('small');
      /* الوسوم بقت عربية من الفهرس (gen_opps_index.py)، وأي مفتاح بلا تسمية بيتشال هناك */
      sm.textContent = [((it.org || '').trim()), (it.tags || []).join(' · ')]
        .filter(function (x) { return x && x.trim(); }).join(' · ');
      wrap.appendChild(b); wrap.appendChild(sm);
      if (it.url) {
        var a = document.createElement('a');
        a.href = it.url;
        if (/^https?:/i.test(it.url)) { a.target = '_blank'; a.rel = 'noopener noreferrer'; }
        a.textContent = /^https?:/i.test(it.url) ? 'فتح المصدر ↗' : 'التفاصيل ↗';
        wrap.appendChild(a);
      }
      d.appendChild(wrap);
    });
    body.scrollTop = body.scrollHeight;
  }

  var greeted = false;
  function greet() {
    if (greeted) return;
    greeted = true;
    say('أهلًا بيك في ' + LIB + '. أنا بوت المكتبة دي — بسأل في مصادرها هي بس، ' +
        'وكل إجابة معاها لينك المصدر. اسألني عن أي حاجة محتاجها.');
    CHIPS.forEach(function (c) {
      var b = document.createElement('button');
      b.type = 'button'; b.className = 'ezzbot-chip'; b.textContent = c;
      b.addEventListener('click', function () { ask(c); });
      chips.appendChild(b);
    });
  }
  function ask(text) {
    var v = (text || '').trim();
    if (!v) return;
    say(v, 'me');
    q.value = '';
    whenReady(function () {
      if (PORTAL && oppState === 'failed') {
        say('مش قادر أوصل لبيانات الفرص دلوقتي. جرّب تاني بعد شوية، أو افتح قسم من الأقسام فوق.');
        return;
      }
      var res = search(v);
      setTimeout(function () { sayResults(res || [], v); }, 120);
    });
  }
  form.addEventListener('submit', function (e) { e.preventDefault(); ask(q.value); });

  var lastFocus = null;
  function open() {
    lastFocus = document.activeElement;
    panel.hidden = false; btn.hidden = true;
    greet(); q.focus();
  }
  function close() {
    panel.hidden = true; btn.hidden = false;
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }
  btn.addEventListener('click', open);
  panel.querySelector('.ezzbot-x').addEventListener('click', close);
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && !panel.hidden) close();
  });

  /* ---------- السحب ---------- */
  (function drag() {
    var KEY = 'ezz-bot-pos:' + LIB;
    var dragging = false, moved = false, sx = 0, sy = 0, ox = 0, oy = 0;
    try {
      var saved = JSON.parse(localStorage.getItem(KEY) || 'null');
      if (saved && typeof saved.x === 'number') {
        btn.style.insetInlineEnd = 'auto'; btn.style.left = saved.x + 'px'; btn.style.top = saved.y + 'px';
        btn.style.bottom = 'auto';
      }
    } catch (e) {}
    btn.addEventListener('pointerdown', function (e) {
      dragging = true; moved = false;
      sx = e.clientX; sy = e.clientY;
      var r = btn.getBoundingClientRect(); ox = r.left; oy = r.top;
      btn.setPointerCapture(e.pointerId);
    });
    btn.addEventListener('pointermove', function (e) {
      if (!dragging) return;
      var dx = e.clientX - sx, dy = e.clientY - sy;
      if (Math.abs(dx) + Math.abs(dy) > 4) moved = true;
      var x = Math.min(Math.max(8, ox + dx), window.innerWidth - btn.offsetWidth - 8);
      var y = Math.min(Math.max(8, oy + dy), window.innerHeight - btn.offsetHeight - 8);
      btn.style.insetInlineEnd = 'auto'; btn.style.bottom = 'auto';
      btn.style.left = x + 'px'; btn.style.top = y + 'px';
    });
    btn.addEventListener('pointerup', function (e) {
      if (!dragging) return;
      dragging = false;
      try {
        var r = btn.getBoundingClientRect();
        localStorage.setItem(KEY, JSON.stringify({ x: Math.round(r.left), y: Math.round(r.top) }));
      } catch (err) {}
      if (!moved) return;   /* الضغط العادي بيفتح اللوحة */
    });
    btn.addEventListener('click', function (e) { if (moved) { e.stopPropagation(); moved = false; } }, true);
  })();

  /* ---------- الزر يظهر لما الهيرو يخرج من الشاشة ---------- */
  if ('IntersectionObserver' in window && hero) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (panel.hidden) btn.hidden = en.isIntersecting;
      });
    }, { threshold: 0 });
    io.observe(hero);
  } else {
    btn.hidden = false;
  }
})();
