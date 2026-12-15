/* مزامنة المفضلة (اختيارية) — مكتبة عز
   - لو firebase-config.js فاضي: مفيش أي تحميل خارجي ومفيش أي تسجيل، والمفضلة بتفضل على الجهاز زي ما هي.
   - لو مليان: زر «دخول بجوجل» بيظهر، والمفضلة بتتزامن بين الأجهزة.
   - اللي بيتحفظ: الإيميل + قائمة أرقام الموارد المفضلة. مفيش أي حاجة تانية. */
(function () {
  'use strict';
  var cfg = window.EZZ_FIREBASE || {};
  var enabled = !!(cfg.apiKey && cfg.projectId && cfg.appId);
  var state = { user: null, auth: null, db: null };
  var SDK = 'https://www.gstatic.com/firebasejs/10.12.2/';

  window.EZZ_SYNC_ENABLED = enabled;
  window.EzzSync = {
    enabled: enabled,
    signedIn: function () { return !!state.user; },
    push: function (ids) {
      if (!enabled || !state.user || !state.db) return;
      state.db.setDoc(state.db.doc(state.db.db, 'users', state.user.uid), {
        favs: ids,
        updatedAt: Date.now()
      }, { merge: true }).catch(function () { /* الشبكة وقعت — المفضلة المحلية زي ما هي */ });
    },
    signIn: signIn,
    signOut: signOut
  };

  function $(s) { return document.querySelector(s); }

  function paint() {
    var chip = $('#authChip');
    if (chip) {
      chip.hidden = !enabled;
      if (enabled) {
        if (state.user) {
          chip.textContent = 'خروج';
          chip.title = state.user.email || '';
          chip.classList.add('on');
        } else {
          chip.textContent = 'دخول';
          chip.title = 'سجّل الدخول لتزامن المفضلة';
          chip.classList.remove('on');
        }
      }
    }
    var box = $('#syncBox');
    if (box) {
      box.hidden = !enabled;
      var who = $('#syncWho');
      if (who) who.textContent = state.user ? (state.user.email || 'حسابك') : '';
      var btn = $('#syncBtn');
      if (btn) btn.textContent = state.user ? 'تسجيل الخروج' : 'تسجيل الدخول بجوجل';
      var st = $('#syncState');
      if (st) st.textContent = state.user
        ? 'مفضلتك متزامنة على حسابك — بتظهر على الموبايل والكمبيوتر.'
        : 'مفضلتك محفوظة على الجهاز ده. سجّل الدخول لو عايزها تفضل معاك على أي جهاز.';
    }
  }

  function announce(ids) {
    document.dispatchEvent(new CustomEvent('ezz:remote-favs', { detail: { ids: ids || [] } }));
  }

  async function signIn() {
    if (!enabled) return;
    try {
      var provider = new state.mod.GoogleAuthProvider();
      provider.setCustomParameters({ prompt: 'select_account' });
      await state.mod.signInWithPopup(state.auth, provider);
    } catch (e) {
      var st = $('#syncState');
      if (st) st.textContent = 'تعذر تسجيل الدخول. جرّب تاني أو كمّل من غير تسجيل.';
    }
  }

  async function signOut() {
    if (!state.auth) return;
    try { await state.mod.signOut(state.auth); } catch (e) {}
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
      state.db = { db: db, doc: fsMod.doc, setDoc: fsMod.setDoc, getDoc: fsMod.getDoc };

      authMod.onAuthStateChanged(state.auth, async function (user) {
        state.user = user || null;
        paint();
        if (!user) return;
        try {
          var ref = fsMod.doc(db, 'users', user.uid);
          var snap = await fsMod.getDoc(ref);
          var remote = (snap.exists() && snap.data() && snap.data().favs) || [];
          await fsMod.setDoc(ref, { email: user.email || '', updatedAt: Date.now() }, { merge: true });
          announce(remote);
        } catch (e) { /* لو القراءة فشلت، المحلي بيفضل شغال */ }
      });
    } catch (e) {
      /* فشل تحميل SDK: نسيب الموقع شغال بالمحلي */
      enabled = false; window.EZZ_SYNC_ENABLED = false; paint();
    }
  }

  document.addEventListener('DOMContentLoaded', function () {
    var chip = $('#authChip');
    if (chip) chip.addEventListener('click', function () {
      if (state.user) signOut(); else signIn();
    });
    var btn = $('#syncBtn');
    if (btn) btn.addEventListener('click', function () {
      if (state.user) signOut(); else signIn();
    });
    boot();
  });
})();
