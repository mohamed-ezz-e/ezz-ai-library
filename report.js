/* إرسال بلاغ رابط متوقف أو اقتراح مورد — مكتبة عز
   - مفيش تسجيل ظاهر: الصفحة بتعمل دخول مجهول صامت (نفس هوية المفضلة) قبل الإرسال.
   - الإضافة بس: مفيش تعديل ولا حذف، فكل بلاغ قديم بيفضل محفوظ.
   - الحد: ٣ بلاغات و٣ اقتراحات لكل هوية متصفح، وبين كل واحدة والتانية ١٠ دقايق على الأقل.
     الحد ده مفروض في قواعد Firestore نفسها، مش في الصفحة.
   - مفيش أي بيانات شخصية: النوع والرابط والملاحظة ووقت الإرسال بس. */
(function () {
  'use strict';

  var cfg = window.EZZ_FIREBASE || {};
  var SDK = 'https://www.gstatic.com/firebasejs/10.12.2/';
  var WAIT_MS = 10 * 60 * 1000;
  var MAX_PER_TYPE = 3;
  var enabled = !!(cfg.apiKey && cfg.projectId && cfg.appId);

  var form = document.getElementById('reportForm');
  if (!form) return;

  var stateEl = document.getElementById('reportState');
  var btn = document.getElementById('reportBtn');
  var urlEl = document.getElementById('reportUrl');
  var noteEl = document.getElementById('reportNote');
  var mailEl = document.getElementById('reportEmail');
  var repliesBox = document.getElementById('repliesBox');
  var repliesList = document.getElementById('repliesList');
  var ready = null;

  function say(msg) { if (stateEl) stateEl.textContent = msg; }

  function getClient() {
    if (!enabled) return Promise.reject(new Error('off'));
    if (ready) return ready;
    ready = (async function () {
      var appMod = await import(SDK + 'firebase-app.js');
      var authMod = await import(SDK + 'firebase-auth.js');
      var fsMod = await import(SDK + 'firebase-firestore.js');
      var app = appMod.initializeApp(cfg);
      var auth = authMod.getAuth(app);
      var db = fsMod.getFirestore(app);
      if (!auth.currentUser) {
        try { await authMod.signInAnonymously(auth); } catch (e) { /* هنقول للمستخدم */ }
      }
      return { auth: auth, fs: fsMod, db: db };
    })();
    return ready;
  }

  function normalizeUrl(raw) {
    var v = String(raw || '').trim();
    if (!v) return null;
    if (!/^https?:\/\//i.test(v)) v = 'https://' + v;
    try {
      var u = new URL(v);
      if (u.protocol !== 'http:' && u.protocol !== 'https:') return null;
      if (!u.hostname || u.hostname.indexOf('.') === -1) return null;
      if (u.href.length > 500) return null;
      return u.href;
    } catch (e) {
      return null;
    }
  }

  function minsLeft(ms) {
    var m = Math.ceil(ms / 60000);
    return m <= 1 ? 'دقيقة تقريبًا' : m + ' دقايق';
  }

  // ?type=suggest / ?type=broken يختار نوع البلاغ من اللينك اللي جاي من الرئيسية
  (function preselect() {
    try {
      var t = new URLSearchParams(location.search).get('type');
      if (!t) return;
      var el = document.querySelector('input[name="type"][value="' + t.replace(/[^a-z]/g, '') + '"]');
      if (el) { el.checked = true; el.dispatchEvent(new Event('change', { bubbles: true })); }
    } catch (e) { /* متصفح قديم — الفورم بيفضل على الافتراضي */ }
  })();

  async function nextSlot(c, type) {
    var uid = c.auth.currentUser.uid;
    var ids = [];
    for (var i = 1; i <= MAX_PER_TYPE; i++) ids.push(uid + '_' + type + '_' + i);
    var snaps = await Promise.all(ids.map(function (id) {
      return c.fs.getDoc(c.fs.doc(c.db, 'reports', id));
    }));
    for (var j = 0; j < snaps.length; j++) {
      if (!snaps[j].exists()) {
        return { index: j + 1, prev: j > 0 ? snaps[j - 1] : null };
      }
    }
    return { full: true };
  }

  /* ---------- replies to this visitor's own reports ---------- */
  function replyText(r) {
    if (r == null) return '';
    if (typeof r === 'string') return r;
    return String(r.text || r.body || r.message || r.note || '');
  }
  function replyDate(r) {
    if (r == null || typeof r === 'string') return null;
    var v = r.at || r.date || r.createdAt || r.repliedAt || r.ts;
    if (!v) return null;
    try {
      if (typeof v.toDate === 'function') return v.toDate();
      var d = new Date(v);
      return isNaN(d.getTime()) ? null : d;
    } catch (e) { return null; }
  }
  function fmtDate(d) {
    if (!d) return '';
    try {
      return new Intl.DateTimeFormat('ar-EG', { year: 'numeric', month: 'long', day: 'numeric' }).format(d);
    } catch (e) { return ''; }
  }
  function paintReplies(rows) {
    if (!repliesBox || !repliesList || !rows.length) return;
    repliesList.innerHTML = rows.map(function (x) {
      var when = fmtDate(x.date);
      return '<li><p>' + esc(x.text) + '</p>' + (when ? '<time>' + esc(when) + '</time>' : '') + '</li>';
    }).join('');
    repliesBox.hidden = false;
  }
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (ch) {
      return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[ch];
    });
  }
  async function loadReplies() {
    if (!enabled || !repliesBox) return;
    try {
      var c = await getClient();
      if (!c.auth.currentUser) return;
      var uid = c.auth.currentUser.uid;
      var ids = [];
      ['broken', 'suggestion'].forEach(function (t) {
        for (var i = 1; i <= MAX_PER_TYPE; i++) ids.push(uid + '_' + t + '_' + i);
      });
      var snaps = await Promise.all(ids.map(function (id) {
        return c.fs.getDoc(c.fs.doc(c.db, 'reports', id)).catch(function () { return null; });
      }));
      var rows = [];
      snaps.forEach(function (s) {
        if (!s || !s.exists()) return;
        var data = s.data() || {};
        var list = data.replies;
        if (!list) return;
        if (!Array.isArray(list)) list = [list];
        list.forEach(function (r) {
          var text = replyText(r).trim();
          if (!text) return;
          rows.push({ text: text, date: replyDate(r) });
        });
      });
      rows.sort(function (a, b) { return (b.date ? b.date.getTime() : 0) - (a.date ? a.date.getTime() : 0); });
      paintReplies(rows);
    } catch (e) { /* keep the panel hidden */ }
  }
  loadReplies();

  form.addEventListener('submit', async function (e) {
    e.preventDefault();
    // المسار الرسمي: POST على /api/report — بيتخزن على السيرفر وبيوصل إشعار
    // تيليجرام. mailto اتشال لأنه كان بيفتح بريد الزائر (صفر بلاغات من ٢٧ ديسمبر).
    var t = (form.querySelector('input[name="type"]:checked') || {}).value || 'broken';
    var u0 = normalizeUrl(urlEl ? urlEl.value : '') || '';
    var n0 = String((noteEl && noteEl.value) || '').trim().slice(0, 500);
    var mail0 = String((mailEl && mailEl.value) || '').trim().slice(0, 120);
    var hp = form.querySelector('input[name="company"]');
    if (!u0 && !n0) { say('اكتب الرابط أو الملاحظة — واحد منهم على الأقل.'); return; }
    if (btn) { btn.disabled = true; btn.textContent = 'جارٍ الإرسال…'; }
    say('');
    var okSent = false;
    try {
      var res = await fetch('/api/report', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          type: t === 'suggestion' ? 'suggestion' : 'broken',
          url: u0, note: n0, contact: mail0,
          page: location.pathname, company: hp ? hp.value : ''
        })
      });
      if (res.ok) {
        okSent = true;
        form.reset();
        say('تم الإرسال — البلاغ وصلنا واتسجل. شكرًا.');
      } else {
        var why = '';
        try { why = (await res.json()).error || ''; } catch (e) {}
        if (why === 'rate_limited') {
          say('وصلتنا بلاغات كتير من الجهاز ده في وقت قصير. جرّب بعد ساعة.');
        } else if (why === 'not_configured' || why === 'delivery_failed') {
          /* المسار المباشر لسه مش مضبوط على السيرفر. مش بنقول «تم» ولا بنسيب
             الزائر في نص الطريق: بنفتح بريده برسالة جاهزة ونقول له الحقيقة. */
          var subj2 = encodeURIComponent(t === 'suggestion' ? 'اقتراح مورد — مكتبة عز' : 'بلاغ رابط متوقف — مكتبة عز');
          var body2 = encodeURIComponent((u0 ? 'الرابط: ' + u0 + '\n' : '') + (n0 ? 'ملاحظات: ' + n0 : ''));
          say('الإرسال المباشر مش جاهز دلوقتي — فتحنا بريدك برسالة جاهزة، ابعت الرسالة وهنستقبلها.');
          window.location.href = 'mailto:ezz.ailibrary@gmail.com?subject=' + subj2 + '&body=' + body2;
        } else {
          say('الإرسال ما نجحش دلوقتي. البلاغ ما وصلش — جرّب تاني بعد شوية.');
        }
      }
    } catch (err) {
      say('الإرسال ما نجحش (الشبكة). البلاغ ما وصلش — جرّب تاني.');
    } finally {
      if (btn) { btn.disabled = false; btn.textContent = 'إرسال'; }
    }
    if (okSent) return;

    var type = (form.querySelector('input[name="type"]:checked') || {}).value || 'broken';
    if (type !== 'broken' && type !== 'suggestion') type = 'broken';

    var url = normalizeUrl(urlEl ? urlEl.value : '');
    if (!url) { say('اكتب رابطًا صحيحًا يبدأ بـ https://'); if (urlEl) urlEl.focus(); return; }

    var note = String((noteEl && noteEl.value) || '').trim().slice(0, 500);

    if (btn) { btn.disabled = true; btn.textContent = 'جارٍ الإرسال…'; }
    say('');
    try {
      var c = await getClient();
      if (!c.auth.currentUser) {
        say('مقدرناش نجهّز الإرسال من المتصفح ده. جرّب متصفح تاني أو اقفل مانع التتبّع.');
        return;
      }

      var slot = await nextSlot(c, type);
      if (slot.full) {
        say('وصلت للحد الأقصى (' + MAX_PER_TYPE + ') من النوع ده من المتصفح ده. ابعتها من «اقترح موردًا» في المكتبة.');
        return;
      }
      if (slot.prev) {
        var prevData = slot.prev.data() || {};
        var prevMs = prevData.createdAt && prevData.createdAt.toMillis ? prevData.createdAt.toMillis() : 0;
        var left = prevMs + WAIT_MS - Date.now();
        if (left > 0) {
          say('قبلنا رسالتك السابقة قريب. تقدر تبعت تاني بعد ' + minsLeft(left) + '.');
          return;
        }
      }

      var uid = c.auth.currentUser.uid;
      var payload = { type: type, url: url, note: note, createdAt: c.fs.serverTimestamp() };
      var mail = String((mailEl && mailEl.value) || '').trim().slice(0, 120);
      if (mail && /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(mail)) payload.email = mail;
      await c.fs.setDoc(c.fs.doc(c.db, 'reports', uid + '_' + type + '_' + slot.index), payload);
      form.reset();
      say('تم الإرسال. شكرًا — هنراجعه ونحدّث المكتبة.');
    } catch (err) {
      say('الإرسال ما نجحش. جرّب تاني بعد شوية.');
    } finally {
      if (btn) { btn.disabled = false; btn.textContent = 'إرسال'; }
    }
  });
})();
