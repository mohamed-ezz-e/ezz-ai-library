/* ezzbot.js — بوت المكتبة، مستقل تمامًا عن lib-shell (٢٨ ديسمبر ٢٠٢٦)
   كان جوه lib-shell.js، والملف ده مربوط في صفحة واحدة (/opps) — فالبوت كان
   «موجود في الكود وغايب في الواقع». هنا بقى ملف لوحده على كل صفحة، وبنجيب
   الفهرس (data/sa-index.json) لأول مرة بس لما المستخدم يفتح البوت. */
(function () {
  'use strict';
  if (window.__ezzBot) return;
  window.__ezzBot = true;

  var script = document.currentScript;
  var base = '/';
  if (script && script.src) {
    try {
      var u = new URL(script.src);
      if (u.origin === location.origin) base = u.pathname.replace(/[^/]*$/, '');
    } catch (e) {}
  }
  var INDEX_URL = base.replace(/\/$/, '') + '/data/sa-index.json';

  // (٢٩ ديسمبر) الاسم والفهرس بيتبعوا المكتبة اللي الزائر واقف فيها، مش اسم واحد
  // لكل الموقع. البوت على /laws بيرد بموارد القانون، وعلى /ai بموارد الذكاء الاصطناعي.
  var LIBS = [
    ['/laws', 'المكتبة القانونية', ['law']],
    ['/law', 'المكتبة القانونية', ['law']],
    ['/islamic', 'المكتبة الإسلامية', ['islamic']],
    ['/books', 'مكتبة الكتب', ['book']],
    ['/opps', 'بوابة الفرص', ['opps']],
    ['/catalog/paths/masters', 'مسارات الدراسات العليا', ['grad']],
    ['/catalog/paths', 'مسارات التعلّم', ['edu', 'grad']],
    ['/edu', 'مكتبة التعليم', ['edu']],
    ['/ai', 'مكتبة الذكاء الاصطناعي', ['ai']],
    ['/dev', 'مكتبة البرمجة', ['dev']],
    ['/lit', 'مكتبة الأدب', ['lit']],
    ['/numbers', 'صفحة الأرقام', null],
    ['/about', 'صفحة عن المكتبة', null]
  ];
  var LIB = null;
  (function () {
    var path = location.pathname.replace(/index\.html$/, '');
    for (var i = 0; i < LIBS.length; i++) {
      if (path === LIBS[i][0] || path.indexOf(LIBS[i][0] + '/') === 0) { LIB = LIBS[i]; break; }
    }
  })();
  var NAME = LIB ? LIB[1] : 'مكتبة عز';
  var SCOPE = LIB && LIB[2] ? LIB[2] : null;
  var CHIPS = ['حاجة مجانية بالكامل', 'أبدأ منين؟', 'إيه أرخص بديل؟'];
  var idx = null, loading = false;

  function norm(s) {
    return (s || '').toString()
      .replace(/[\u064B-\u0652\u0670\u0640]/g, '')
      .replace(/[أإآٱ]/g, 'ا').replace(/ى/g, 'ي').replace(/ة/g, 'ه')
      .replace(/[٠-٩]/g, function (d) { return String(d.charCodeAt(0) - 0x0660); })
      .toLowerCase();
  }

  var btn = document.createElement('button');
  btn.type = 'button';
  btn.className = 'ezzbot-btn';
  btn.setAttribute('aria-label', 'بوت ' + NAME);
  btn.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="8" width="16" height="12" rx="3"/><circle cx="9" cy="14" r="1.4" fill="currentColor" stroke="none"/><circle cx="15" cy="14" r="1.4" fill="currentColor" stroke="none"/><path d="M12 8V4"/><circle cx="12" cy="3" r="1.6"/></svg>';

  var panel = document.createElement('section');
  panel.className = 'ezzbot';
  panel.hidden = true;
  panel.setAttribute('role', 'dialog');
  panel.setAttribute('aria-label', 'بوت ' + NAME);
  panel.innerHTML = '<div class="ezzbot-hd"><b>بوت ' + NAME + '</b>' +
    '<button class="ezzbot-x" type="button" aria-label="إغلاق">×</button></div>' +
    '<div class="ezzbot-body" aria-live="polite"></div>' +
    '<div class="ezzbot-chips"></div>' +
    '<form class="ezzbot-form"><input type="text" autocomplete="off" aria-label="سؤالك" placeholder="اسأل عن أي حاجة في المكتبة…">' +
    '<button type="submit">إرسال</button></form>';

  var body, chips, form, q, greeted = false;

  function say(text, who) {
    var d = document.createElement('div');
    d.className = 'ezzbot-msg ' + (who || 'bot');
    d.textContent = text;
    body.appendChild(d);
    body.scrollTop = body.scrollHeight;
    return d;
  }

  function load(cb) {
    if (idx) { cb(); return; }
    if (loading) { setTimeout(function () { load(cb); }, 150); return; }
    loading = true;
    fetch(INDEX_URL, { cache: 'force-cache' })
      .then(function (r) { return r.json(); })
      .then(function (d) { idx = d; loading = false; cb(); })
      .catch(function () { loading = false; cb(new Error('fail')); });
  }

  var rowsCache = null;
  function rows() {
    if (rowsCache) return rowsCache;
    var out = [];
    if (!idx) return out;
    (idx.resources || []).forEach(function (r) {
      // البوت على مكتبة معيّنة بيرد من مواردها بس
      if (SCOPE && SCOPE.indexOf(String(r.s || '').toLowerCase()) === -1) return;
      out.push({ n: r.n, o: r.e || r.c || '', u: '/r/' + r.id, hay: norm([r.n, r.e, r.s, r.c, r.t].join(' ')) });
    });
    (idx.services || []).forEach(function (s) {
      out.push({ n: s.n, o: s.sub || s.cat || '', u: s.u || '', hay: norm([s.n, s.sub, s.cat].join(' ')) });
    });
    (idx.opps || []).forEach(function (o) {
      out.push({ n: o.n, o: o.o || '', u: o.u || '', hay: norm([o.n, o.o, o.s].join(' ')) });
    });
    rowsCache = out;
    return out;
  }

  function search(text) {
    var words = norm(text).split(/\s+/).filter(Boolean);
    if (!words.length) return [];
    return rows().filter(function (r) {
      return words.every(function (w) { return r.hay.indexOf(w) > -1; });
    }).slice(0, 3);
  }

  function greet() {
    if (greeted) return;
    greeted = true;
    say('أهلًا بيك في ' + NAME + (SCOPE ? '. اسألني عن أي مورد في المكتبة دي، وكل إجابة معاها لينك.' : '. اسألني عن أي مورد أو خدمة في المكتبة، وكل إجابة معاها لينك.'));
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
    load(function (err) {
      if (err) { say('مش قادر أحمّل فهرس المكتبة دلوقتي. جرّب تاني بعد شوية.'); return; }
      // (١ يناير ٢٠٢٧، main) الزائر بيكتب أوامر بالسلاش زي /ai — البوت مفيهوش
      // معالجة أوامر، فكان بيدوّر على «/ai» نفسه ويرد «مالقيتش حاجة» على واجهة
      // شغالة. دلوقتي السلاش بيتشال، والباقي بيتدوّر بيه في القسم الصح، والرد
      // عند الفشل بيوجّه للكلام العادي بدل ما يقفل الباب.
      var cmd = v.charAt(0) === '/' ? v.slice(1).trim().toLowerCase() : '';
      var query = v;
      if (cmd) {
        var alias = {ai:'ai', dev:'dev', edu:'edu', law:'law', laws:'law', books:'book',
                     book:'book', opps:'opps', free:'مجاني', search:cmd.slice(7).trim() || 'مكتبة',
                     catalog:'', index:'', help:''};
        var target = Object.prototype.hasOwnProperty.call(alias, cmd) ? alias[cmd] : cmd;
        if (cmd === 'help') {
          say('أنا ببحث في فهرس المكتبة بالكلام العادي — اكتب «تصميم» أو «منحة» أو «كورس مجاني». مفيش أوامر محتاجة حفظ.');
          return;
        }
        query = target || cmd;
      }
      var res = search(query);
      if (!res.length && cmd) {
        say('مفيش نتيجة لـ«/' + cmd + '». أنا ببحث بالكلام العادي — جرّب: «' + (CHIPS[0]) + '» أو اكتب اسم المورد.');
        return;
      }
      if (!res.length) { say('مالقيتش حاجة عن «' + v + '». جرّب كلمة تانية.'); return; }
      var d = say('لقيت ' + res.length + ' نتيجة:', 'bot');
      res.forEach(function (r) {
        var wrap = document.createElement('span');
        wrap.className = 'ezzbot-hit';
        var b = document.createElement('b'); b.textContent = r.n;
        var sm = document.createElement('small'); sm.textContent = r.o || '';
        wrap.appendChild(b); wrap.appendChild(sm);
        if (r.u) {
          var a = document.createElement('a');
          a.href = r.u;
          if (/^https?:/i.test(r.u)) { a.target = '_blank'; a.rel = 'noopener noreferrer'; }
          a.textContent = /^https?:/i.test(r.u) ? 'فتح المصدر ↗' : 'التفاصيل ↗';
          wrap.appendChild(a);
        }
        d.appendChild(wrap);
      });
    });
  }

  function wire() {
    body = panel.querySelector('.ezzbot-body');
    chips = panel.querySelector('.ezzbot-chips');
    form = panel.querySelector('.ezzbot-form');
    q = form.querySelector('input');
    form.addEventListener('submit', function (e) { e.preventDefault(); ask(q.value); });
    panel.querySelector('.ezzbot-x').addEventListener('click', close);
    btn.addEventListener('click', open);
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && !panel.hidden) close();
    });
  }

  var lastFocus = null;
  function open() {
    lastFocus = document.activeElement;
    panel.hidden = false;
    greet();
    load(function () {});
    setTimeout(function () { q.focus(); }, 30);
  }
  function close() {
    panel.hidden = true;
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }

  function mount() {
    document.body.appendChild(btn);
    document.body.appendChild(panel);
    wire();
  }

  // على الموبايل: اخفِ الزر وهو فوق أزرار الـCTA — كان بيغطي «ابدأ رحلتك المعرفية».
  function guardCta() {
    var btn = document.querySelector('.ezzbot-btn'), cta = document.querySelector('.hero-cta');
    if (!btn || !cta || !('IntersectionObserver' in window)) return;
    new IntersectionObserver(function (es) {
      btn.classList.toggle('is-hidden', es[0].isIntersecting && window.innerWidth <= 480);
    }, {rootMargin: '0px 0px -10px 0px'}).observe(cta);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function(){mount();guardCta();});
  else { mount(); guardCta(); }
})();
