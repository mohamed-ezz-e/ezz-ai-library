/* حفظ المفضلة والتقييم — مكتبة عز
   - الأساس حساب مجهول (Anonymous): مفيش بريد ولا اسم ولا تسجيل إجباري.
   - تسجيل جوجل اختياري لسبب واحد: مزامنة المفضلة بين الأجهزة. ولو المستخدم مجهول وربط جوجل،
     الهوية بتفضل هي هي (linkWithPopup) فالمفضلة بتتنقل معاه مش تبدأ من الصفر.
   - اللي بيتحفظ في Firestore: قائمة أرقام الموارد المفضلة، والتقييم (نجوم + وقت التحديث).
     مفيش بريد ولا اسم ولا صورة ولا أي بيانات شخصية في مستندات Firestore.
   - لو firebase-config.js فاضي: مفيش أي تحميل خارجي، والمفضلة بتفضل على الجهاز زي ما هي. */
(function () {
  'use strict';

  var cfg = window.EZZ_FIREBASE || {};
  var enabled = !!(cfg.apiKey && cfg.projectId && cfg.appId);
  var SDK = 'https://www.gstatic.com/firebasejs/10.12.2/';
  var state = { user: null, auth: null, db: null };

  window.EZZ_SYNC_ENABLED = enabled;

  window.EzzSync = {
    enabled: enabled,
    signedIn: function () { return !!state.user; },
    linked: function () { return !!(state.user && state.user.providerData && state.user.providerData.length); },
    push: function (ids) {
      if (!enabled) return;
      /* المفضلة محفوظة محليًا على طول؛ الرفع للسحابة بيستنى الـSDK بس */
      ensure().then(function () {
        if (!state.user || !state.db) return;
        state.db.setDoc(state.db.doc(state.db.db, 'users', state.user.uid), {
          favs: ids,
          updatedAt: Date.now()
        }, { merge: true }).catch(function () { /* الشبكة وقعت — المفضلة المحلية زي ما هي */ });
      });
    },
    ensure: ensure,
    linkGoogle: linkGoogle,
    unlinkGoogle: unlinkGoogle
  };

  /* تقييم المكتبة: 1..5 نجوم، مستند لكل مستخدم فيه stars و updatedAt بس */
  window.EzzRate = {
    set: async function (stars) {
      if (!enabled) throw new Error('sync-off');
      await ensure();
      if (!state.user || !state.db) throw new Error('sync-off');
      var n = Number(stars);
      if (!(n === 1 || n === 2 || n === 3 || n === 4 || n === 5)) throw new Error('bad-stars');
      await state.db.setDoc(state.db.doc(state.db.db, 'ratings', state.user.uid), {
        stars: n,
        updatedAt: Date.now()
      });
      return n;
    },
    mine: async function () {
      if (!enabled) return null;
      await ensure();
      if (!state.user || !state.db) return null;
      var snap = await state.db.getDoc(state.db.doc(state.db.db, 'ratings', state.user.uid));
      return snap.exists() ? snap.data() : null;
    },
    summary: async function () {
      if (!enabled) return null;
      await ensure();
      if (!state.db || !state.db.aggregate) return null;
      var agg = await state.db.aggregate(state.db.collection(state.db.db, 'ratings'));
      var d = agg.data();
      return { count: d.n || 0, average: d.avg || 0 };
    }
  };

  function $(s) { return document.querySelector(s); }

  function paint() {
    var chip = $('#authChip');
    if (chip) { chip.hidden = true; }

    var box = $('#syncBox');
    if (box) {
      box.hidden = !enabled;
      var st = $('#syncState');
      if (st) {
        if (!enabled) st.textContent = '';
        else if (!state.user) st.textContent = 'جارٍ تجهيز الحفظ في المتصفح…';
        else if (window.EzzSync.linked()) st.textContent = 'مفضلتك متزامنة مع حساب جوجل — بتظهر على أي جهاز تدخل منه.';
        else st.textContent = 'مفضلتك محفوظة في المتصفح ده. لو مسحت بيانات المتصفح، المفضلة تروح.';
      }
      var btn = $('#googleBtn');
      if (btn) {
        btn.hidden = !enabled || !state.user;
        btn.textContent = window.EzzSync.linked() ? 'فصل حساب جوجل' : 'اربط حساب جوجل للمزامنة بين الأجهزة';
      }
      var gs = $('#googleState');
      if (gs) {
        gs.hidden = !enabled || !state.user || !window.EzzSync.linked();
        gs.textContent = 'الحساب مربوط. اللي محفوظ في Firestore: قائمة المفضلة والتقييم بس — مفيش بريد ولا اسم ولا صورة.';
      }
    }
    var rb = $('#rateBox');
    if (rb) rb.hidden = !enabled;
    /* المتوسط بيتجاب بس لو الـSDK محمّل بالفعل — مش بنحمّله عشان رقم */
    if (state.db) showSummary();
  }

  var summaryDone = false;
  function showSummary() {
    if (summaryDone || !window.EzzRate) return;
    var st = $('#rateState'); if (!st) return;
    window.EzzRate.summary().then(function (r) {
      if (!r) return;
      summaryDone = true;
      st.textContent = r.count
        ? 'متوسط التقييم ' + (Math.round(r.average * 10) / 10) + ' من ٥، من ' + r.count + ' تقييمًا.'
        : 'لسه مفيش تقييمات — كن أول واحد يقيّم.';
    }).catch(function () {});
  }

  function announce(ids) {
    document.dispatchEvent(new CustomEvent('ezz:remote-favs', { detail: { ids: ids || [] } }));
  }

  async function linkGoogle() {
    if (!state.user) return;
    var provider = new state.mod.GoogleAuthProvider();
    provider.setCustomParameters({ prompt: 'select_account' });
    try {
      await state.mod.linkWithPopup(state.user, provider);
    } catch (e) {
      /* الحساب موجود قبل كده على جهاز تاني: ندخل عليه بدل ما نعمل واحد جديد */
      if (e && (e.code === 'auth/credential-already-in-use' || e.code === 'auth/email-already-in-use')) {
        var cred = state.mod.GoogleAuthProvider.credentialFromError(e);
        if (!cred) throw e;
        await state.mod.signInWithCredential(state.auth, cred);
      } else {
        throw e;
      }
    }
  }

  async function unlinkGoogle() {
    if (!state.user || !window.EzzSync.linked()) return;
    await state.mod.unlink(state.user, state.mod.GoogleAuthProvider.providerId);
  }

  var bootPromise = null;
  function ensure() {
    if (!bootPromise) bootPromise = boot();
    return bootPromise;
  }

  async function boot() {
    if (!enabled) { paint(); return; }
    try {
      var appMod = await import(SDK + 'firebase-app.js');
      var authMod = await import(SDK + 'firebase-auth.js');
      var fsMod = await import(SDK + 'firebase-firestore.js');
      var app = appMod.initializeApp(cfg);
      state.mod = authMod;
      state.auth = authMod.getAuth(app);
      var db = fsMod.getFirestore(app);
      state.db = {
        db: db,
        doc: fsMod.doc,
        collection: fsMod.collection,
        setDoc: fsMod.setDoc,
        getDoc: fsMod.getDoc,
        aggregate: async function (coll) {
          return fsMod.getAggregateFromServer(coll, { n: fsMod.count(), avg: fsMod.average('stars') });
        }
      };

      authMod.onAuthStateChanged(state.auth, async function (user) {
        if (!user) {
          state.user = null;
          paint();
          try { await authMod.signInAnonymously(state.auth); } catch (e) { /* الموقع بيفضل شغال بالمحلي */ }
          return;
        }
        state.user = user;
        paint();
        try {
          var ref = fsMod.doc(db, 'users', user.uid);
          var snap = await fsMod.getDoc(ref);
          var remote = (snap.exists() && snap.data() && snap.data().favs) || [];
          announce(remote);
        } catch (e) { /* لو القراءة فشلت، المحلي بيفضل شغال */ }
      });
    } catch (e) {
      enabled = false; window.EZZ_SYNC_ENABLED = false; paint();
    }
  }

  document.addEventListener('DOMContentLoaded', function () {
    paint();
    setTimeout(function () {
      if (enabled && !state.user) {
        var st = $('#syncState');
        if (st) st.textContent = 'تعذر تجهيز الحفظ السحابي دلوقتي. المفضلة شغالة ومحفوظة على المتصفح ده.';
        var rs = $('#rateState');
        if (rs && !summaryDone) rs.textContent = 'التقييم مش متاح دلوقتي. جرّب تحديث الصفحة بعد شوية.';
      }
    }, 9000);
    var btn = $('#googleBtn');
    if (btn) btn.addEventListener('click', function () {
      var p = window.EzzSync.linked() ? unlinkGoogle() : linkGoogle();
      p.then(function () { paint(); }).catch(function (e) {
        var st = $('#syncState');
        if (st) st.textContent = 'تعذر إتمام العملية. جرّب تاني أو كمّل بالمتصفح زي ما هو.';
      });
    });
    var starBtns = document.querySelectorAll('#rateStars [data-star]');
    if (starBtns.length) {
      Array.prototype.forEach.call(starBtns, function (b) {
        b.addEventListener('click', async function () {
          var n = Number(b.getAttribute('data-star'));
          var st = $('#rateState');
          try {
            if (!state.user) { if (st) st.textContent = 'جارٍ تجهيز التقييم… جرّب بعد لحظة.'; return; }
            await window.EzzRate.set(n);
            if (st) st.textContent = 'شكرًا — سجّلنا تقييمك: ' + n + ' من ٥.';
            window.EzzRate.summary().then(function (s) {
              if (st && s && s.count) st.textContent += ' متوسط التقييم ' + (Math.round(s.average * 10) / 10) + ' من ٥ من ' + s.count + ' تقييمًا.';
            }).catch(function () {});
          } catch (e) {
            if (st) st.textContent = 'تعذر حفظ التقييم. جرّب تاني.';
          }
        });
      });
    }

    /* مش بنحمّل Firebase مع فتح الصفحة: بنستناه لأول لحظة محتاجينه فيها،
       عشان الصفحة تفتح أسرع ومالكش داعي تحمّل SDK مش مستخدم. */
    var page = document.body.getAttribute('data-page');
    if (page === 'favorites') {
      ensure().then(function () { return window.EzzRate.summary(); }).then(function (s) {
        var st = $('#rateState');
        if (!st || !s || !s.count) return;
        st.textContent = 'متوسط التقييم ' + (Math.round(s.average * 10) / 10) + ' من ٥، من ' + s.count + ' تقييمًا.';
      }).catch(function () {});
    }
    /* على أي صفحة تانية مفيش تحميل لـFirebase خالص لحد ما الزائر يستخدم
       المفضلة أو التقييم بنفسه — المتوسط بيظهر بعد ما يقيّم. */
  });
})();
