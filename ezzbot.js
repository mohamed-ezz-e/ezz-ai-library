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
  // (٢ يناير ٢٠٢٧، main) الأزرار كانت بتبعت نصها كسؤال حرفي، فالبوت يدوّر على
  // «حاجة مجانية بالكامل» في الفهرس ومايلاقيش حاجة — أول حاجة بيشوفها الزائر
  // وكانت بتفشل. دلوقتي كل زرار شايل **نية** بتتنفّذ كفلتر حقيقي على الفهرس.
  var CHIPS = [
    { t: 'حاجة مجانية بالكامل', q: '__free__' },
    { t: 'أبدأ منين؟', q: '__start__' },
    { t: 'إيه أرخص بديل؟', q: '__cheap__' }
  ];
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
  /* (١ يناير ٢٠٢٧) صورة البوت الرسمية بدل أيقونة الروبوت المرسومة. */
  btn.innerHTML = '<img src="/img/bot-avatar-192.png" alt="" width="56" height="56" decoding="async">';

  /* (٢ يناير ٢٠٢٧، محمد) الزر يتحرّك بالسحب لأي مكان، ويفضل ثابت مع التمرير،
     ومكانه يتحفظ. مكانه ومكان زرار التثبيت من نفس المتغيّرين (--ezzbot-x/y)
     عشان يفضلوا جنب بعض لو اتحرك. */
  var POS_KEY = 'ezzbot-pos';
  var root = document.documentElement;
  function btnSize() { var r = btn.getBoundingClientRect(); return { w: r.width || 56, h: r.height || 56 }; }
  /* x = المسافة من الشمال، b = المسافة من تحت (نفس اللي في CSS) */
  function clampPos(x, bottom) {
    var s = btnSize();
    var maxX = Math.max(8, window.innerWidth - s.w - 8);
    var maxB = Math.max(8, window.innerHeight - s.h - 8);
    return { r: Math.min(Math.max(8, x), maxX), b: Math.min(Math.max(8, bottom), maxB) };
  }
  function applyPos(p) {
    root.style.setProperty('--ezzbot-x', p.r + 'px');
    root.style.setProperty('--ezzbot-y', p.b + 'px');
    /* زرار التثبيت يفضل جنب البوت: على شماله، ولو البوت قرب من حرف الشمال
       يتحوّل على يمينه بدل ما يطلع بره الشاشة. */
    var fabX = p.r + 64;
    if (fabX + 48 > window.innerWidth - 8) fabX = Math.max(8, p.r - 48 - 8);
    root.style.setProperty('--ezzbot-fab-x', fabX + 'px');
  }
  function savedPos() {
    try { var v = JSON.parse(localStorage.getItem(POS_KEY) || 'null'); return v && typeof v.r === 'number' ? v : null; }
    catch (e) { return null; }
  }
  function wireDrag() {
    var startX = 0, startY = 0, origR = 0, origB = 0, dragging = false, moved = false;
    btn.addEventListener('pointerdown', function (e) {
      if (e.button !== undefined && e.button !== 0) return;
      var cs = getComputedStyle(btn);
      origR = parseFloat(cs.left) || 0;
      origB = parseFloat(cs.bottom) || 0;
      startX = e.clientX; startY = e.clientY; dragging = true; moved = false;
      if (btn.setPointerCapture) { try { btn.setPointerCapture(e.pointerId); } catch (err) {} }
    });
    btn.addEventListener('pointermove', function (e) {
      if (!dragging) return;
      var dx = e.clientX - startX, dy = e.clientY - startY;
      if (!moved && Math.abs(dx) + Math.abs(dy) < 6) return;
      moved = true;
      applyPos(clampPos(origR + dx, origB - dy));
    });
    function endDrag() {
      if (!dragging) return;
      dragging = false;
      if (!moved) return;
      var cs = getComputedStyle(btn);
      var p = clampPos(parseFloat(cs.left) || 0, parseFloat(cs.bottom) || 0);
      applyPos(p);
      try { localStorage.setItem(POS_KEY, JSON.stringify(p)); } catch (err) {}
    }
    btn.addEventListener('pointerup', endDrag);
    btn.addEventListener('pointercancel', endDrag);
    // سحب مش كليك: لو الزر اتحرك، الفتح مايحصلش
    btn.addEventListener('click', function (e) {
      if (moved) { e.stopImmediatePropagation(); e.preventDefault(); moved = false; }
    }, true);
    window.addEventListener('resize', function () {
      var p = savedPos();
      if (p) applyPos(clampPos(p.r, p.b));
    });
    var p0 = savedPos();
    if (p0) applyPos(clampPos(p0.r, p0.b));
  }

  var panel = document.createElement('section');
  panel.className = 'ezzbot';
  panel.hidden = true;
  panel.setAttribute('role', 'dialog');
  panel.setAttribute('aria-label', 'بوت ' + NAME);
  panel.innerHTML = '<div class="ezzbot-hd"><img class="ezzbot-av" src="/img/bot-avatar-192.png" alt="" width="28" height="28" decoding="async"><b>بوت ' + NAME + '</b>' +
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
      // f = لابل الخطة المجانية على السجل («خطة مجانية» / «مجاني بحدود» …).
      // الفلتر بيقيس الحقل ده مش بيدوّر على كلمة «مجاني» في النص.
      var free = /مجان/.test(String(r.f || '')) || /مجان/.test(String(r.d || ''));
      out.push({ n: r.n, o: r.e || r.c || '', u: '/r/' + r.id, free: free,
                 hay: norm([r.n, r.e, r.s, r.c, r.t].join(' ')) });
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

  // (٢ يناير ٢٠٢٧) كلمات الاستفهام والحشو بتتشال قبل المطابقة، و«ال/لل/بال»
  // من أول الكلمة. قبل كده «إيه أفضل مصدر للحديث» كان بيتطابق على «ايه»
  // ويرجّع أدوات AI بدل مصادر الحديث.
  var STOP = {};
  ('ايه إيه افضل أفضل مصدر مصادر عايز عاوز اريد أريد ممكن احسن أحسن اهم أهم اشهر أشهر '
   + 'ماذا لماذا متى امتى إمتى مين فين كيف ليه ليش هل ما عن في من على الى إلى هو هي '
   + 'التي الذي مع او أو ثم قد لا كل ايش وش شيء حاجة').split(/\s+/).forEach(function(w){ if(w) STOP[w]=1; });
  function stripAl(w) {
    var t = String(w).replace(/^(?:وال|بال|كال|فال|لل|ال)/, '');
    return t.length >= 3 ? t : w;
  }
  function contentWords(text) {
    return norm(text).split(/\s+/).filter(function(w){ return w.length > 1 && !STOP[w]; }).map(stripAl);
  }
  function search(text) {
    var words = contentWords(text);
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
      b.type = 'button'; b.className = 'ezzbot-chip'; b.textContent = c.t;
      b.addEventListener('click', function () { ask(c.q, c.t); });
      chips.appendChild(b);
    });
  }

  function addHit(d, r) {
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
  }

  var INTENTS = {
    '__free__': { label: 'حاجة مجانية بالكامل', intro: 'دي موارد مجانية فعليًا في المكتبة دي:' },
    '__cheap__': { label: 'إيه أرخص بديل؟', intro: 'أرخص حاجة عندنا هي المجاني نفسه — دي موارد مجانية:' },
    '__start__': { label: 'أبدأ منين؟', intro: 'ابدأ من دول — موارد مناسبة للبداية:' }
  };

  function byIntent(key) {
    var all = rows();
    if (key === '__start__') {
      // «أبدأ منين» = موارد بلا تسجيل الأول، وبعدها أي مورد من القسم
      var easy = all.filter(function (r) { return r.free; });
      return (easy.length ? easy : all).slice(0, 5);
    }
    return all.filter(function (r) { return r.free; }).slice(0, 5);
  }

  function nearest(text) {
    // أقرب بديل: نشيل آخر كلمة ونجرّب تاني، ولو لسه مفيش نعرض موارد القسم نفسه
    var words = contentWords(text);
    while (words.length > 1) {
      words.pop();
      var hit = rows().filter(function (r) {
        return words.every(function (w) { return r.hay.indexOf(w) > -1; });
      }).slice(0, 3);
      if (hit.length) return { kind: 'partial', rows: hit, used: words.join(' ') };
    }
    // (٢ يناير ٢٠٢٧) مفيش «أقرب حاجة» ولا «أول عناصر القسم»: إجابة غلط بثقة
    // أسوأ من «مش موجود». لو مفيش تطابق حقيقي، بنقولها صريح.
    return { kind: 'none', rows: [] };
  }

  function ask(text, label) {
    var v = (text || '').trim();
    if (!v) return;
    say(label || v, 'me');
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
      if (Object.prototype.hasOwnProperty.call(INTENTS, v)) {
        var hits = byIntent(v);
        if (!hits.length) {
          say('مفيش موارد مجانية مسجّلة في ' + NAME + ' لحد دلوقتي. الفهرس بيتحدّث، ولو عايز أقرب حاجة موجودة اكتب اسم مورد أو كلمة زي «كورس» أو «أداة».');
          return;
        }
        var di = say(INTENTS[v].intro, 'bot');
        hits.forEach(function (r) { addHit(di, r); });
        return;
      }
      var res = search(query);
      if (!res.length && cmd) {
        say('مفيش نتيجة لـ«/' + cmd + '». أنا ببحث بالكلام العادي — جرّب: «' + (CHIPS[0]) + '» أو اكتب اسم المورد.');
        return;
      }
      if (!res.length) {
        var near = nearest(v);
        if (near.kind === 'partial' && near.rows.length) {
          var d0 = say('مالقيتش حاجة بالظبط عن «' + v + '».', 'bot');
          d0.appendChild(document.createTextNode('أقرب حاجة لـ«' + near.used + '»:'));
          near.rows.forEach(function (r) { addHit(d0, r); });
        } else {
          say('مش موجود في ' + NAME + '. جرّب كلمة زي «حديث» أو «تفسير» أو اسم المورد نفسه.', 'bot');
        }
        return;
      }
      var d = say('لقيت ' + res.length + ' نتيجة:', 'bot');
      res.forEach(function (r) { addHit(d, r); });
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
    wireDrag();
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

  // (١ يناير ٢٠٢٧، main) الزر ما يختفيش أبدًا: كان بيختفي وهو فوق أزرار الـCTA
  // وفوق شريط التثبيت على الموبايل — والبوت أهم من إنه يغطي زر. المكان بيتظبط
  // بالـCSS (فوق شريط التثبيت)، والزر يفضل ظاهر.
  function guardCta() {}

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function(){mount();guardCta();});
  else { mount(); guardCta(); }
})();
