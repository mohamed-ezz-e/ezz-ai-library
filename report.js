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

  form.addEventListener('submit', async function (e) {
    e.preventDefault();
    if (!enabled) { say('الإرسال مش متاح دلوقتي. جرّب تاني بعد شوية.'); return; }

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
      await c.fs.setDoc(c.fs.doc(c.db, 'reports', uid + '_' + type + '_' + slot.index), {
        type: type,
        url: url,
        note: note,
        createdAt: c.fs.serverTimestamp()
      });
      form.reset();
      say('تم الإرسال. شكرًا — هنراجعه ونحدّث المكتبة.');
    } catch (err) {
      say('الإرسال ما نجحش. جرّب تاني بعد شوية.');
    } finally {
      if (btn) { btn.disabled = false; btn.textContent = 'إرسال'; }
    }
  });
})();
