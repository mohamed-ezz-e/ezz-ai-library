/* مكتبة عز — لوحة التحكم admin.js */
(function () {
  'use strict';
  var KEY_DB = 'ezz_admin_db_v1', KEY_PASS = 'ezz_admin_pass_v1', KEY_GH = 'ezz_admin_gh_v1';
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  var db = null, editing = null;
  var SECTIONS = [];

  function toast(m) { var t = $('#toast'); if (!t) return; t.textContent = m; t.classList.add('show'); clearTimeout(t._h); t._h = setTimeout(function () { t.classList.remove('show'); }, 2400); }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function store(k, v) { try { if (v === undefined) { var r = localStorage.getItem(k); return r ? JSON.parse(r) : null; } localStorage.setItem(k, JSON.stringify(v)); } catch (e) { return null; } }
  async function sha(s) {
    var buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s));
    return Array.from(new Uint8Array(buf)).map(function (b) { return b.toString(16).padStart(2, '0'); }).join('');
  }
  function slug(u) { return String(u || '').replace(/^https?:\/\//, '').replace(/^www\./, '').replace(/[^a-z0-9]+/gi, '-').replace(/^-|-$/g, '').slice(0, 60) || ('r-' + Date.now()); }

  /* ---------- gate ---------- */
  async function unlock() {
    var saved = store(KEY_PASS);
    var input = $('#passInput').value.trim();
    if (!input) { toast('اكتب كلمة المرور'); return; }
    if (!saved) {
      if (input.length < 6) { toast('كلمة المرور 6 أحرف على الأقل'); return; }
      store(KEY_PASS, await sha(input));
      toast('تم تعيين كلمة المرور');
    } else if (await sha(input) !== saved) { toast('كلمة المرور غير صحيحة'); return; }
    $('#gate').hidden = true; $('#app').hidden = false;
    sessionStorage.setItem('ezz_admin_ok', '1');
    boot();
  }

  /* ---------- data ---------- */
  function loadData() {
    var local = store(KEY_DB);
    if (local && local.resources) { db = local; return Promise.resolve(db); }
    return fetch('resources.json').then(function (r) { return r.json(); }).then(function (d) { db = d; return d; });
  }
  function saveLocal() {
    db.meta = db.meta || {}; db.meta.updated = new Date().toISOString().slice(0, 10); db.meta.count = db.resources.length;
    store(KEY_DB, db);
    var s = $('#saveState'); if (s) s.textContent = 'محفوظ محليًا في المتصفح — ' + new Date().toLocaleString('ar-EG');
  }

  function renderTable() {
    var q = ($('#tq').value || '').toLowerCase();
    var rows = db.resources.map(function (r, i) { return { r: r, i: i }; });
    if (q) rows = rows.filter(function (x) { return (x.r.n + ' ' + x.r.e + ' ' + x.r.u + ' ' + x.r.s).toLowerCase().indexOf(q) > -1; });
    $('#tcount').textContent = rows.length + ' من ' + db.resources.length;
    $('#tbody').innerHTML = rows.slice(0, 400).map(function (x) {
      var r = x.r;
      return '<tr><td>' + esc(r.n) + '<br><small class="muted">' + esc(r.e) + '</small></td>' +
        '<td>' + esc(r.s) + '/' + esc(r.c) + '</td>' +
        '<td><a href="' + esc(r.u) + '" target="_blank" rel="noopener">' + esc(r.u.replace(/^https?:\/\//, '').slice(0, 32)) + '</a></td>' +
        '<td>' + esc(r.f) + '</td>' +
        '<td style="white-space:nowrap"><button class="btn btn-ghost mini" data-edit="' + x.i + '">تعديل</button> ' +
        '<button class="btn btn-ghost mini" data-del="' + x.i + '">حذف</button></td></tr>';
    }).join('');
  }

  function fillSectionSelects() {
    var sel = $('#f_s'), sub = $('#f_c');
    sel.innerHTML = SECTIONS.map(function (s) { return '<option value="' + s.id + '">' + esc(s.title) + '</option>'; }).join('');
    function subs() {
      var s = SECTIONS.filter(function (x) { return x.id === sel.value; })[0];
      sub.innerHTML = (s ? s.subs : []).map(function (x) { return '<option value="' + x.id + '">' + esc(x.title) + '</option>'; }).join('');
    }
    sel.onchange = subs; subs();
  }

  function openForm(idx) {
    editing = (idx === undefined || idx === null) ? null : idx;
    var r = editing === null ? { n: '', e: '', s: 'ai', c: '', d: '', u: '', t: 'أداة', l: 'إنجليزي', f: 'خطة مجانية', r: false } : db.resources[editing];
    $('#f_n').value = r.n; $('#f_e').value = r.e; $('#f_d').value = r.d; $('#f_u').value = r.u;
    $('#f_t').value = r.t; $('#f_l').value = r.l; $('#f_f').value = r.f; $('#f_r').checked = !!r.r; $('#f_hot').checked = !!r.hot;
    $('#f_s').value = r.s; fillSectionSelects(); $('#f_s').value = r.s;
    $('#f_s').dispatchEvent(new Event('change')); $('#f_c').value = r.c;
    $('#formTitle').textContent = editing === null ? 'إضافة مورد جديد' : 'تعديل: ' + r.n;
    $('#formPanel').hidden = false;
    $('#formPanel').scrollIntoView({ behavior: 'smooth', block: 'center' });
  }

  function submitForm(e) {
    e.preventDefault();
    var rec = {
      id: editing === null ? slug($('#f_u').value) : db.resources[editing].id,
      n: $('#f_n').value.trim(), e: $('#f_e').value.trim(), s: $('#f_s').value, c: $('#f_c').value,
      d: $('#f_d').value.trim(), u: $('#f_u').value.trim(), t: $('#f_t').value, l: $('#f_l').value,
      f: $('#f_f').value, r: $('#f_r').checked, v: new Date().toISOString().slice(0, 10), st: 'تم التحقق', hot: $('#f_hot').checked
    };
    if (!rec.n || !rec.u) { toast('الاسم والرابط مطلوبان'); return; }
    if (!/^https?:\/\//.test(rec.u)) { toast('الرابط لازم يبدأ بـ https://'); return; }
    if (editing === null) db.resources.unshift(rec); else db.resources[editing] = rec;
    saveLocal(); renderTable(); $('#formPanel').hidden = true; toast(editing === null ? 'تمت الإضافة (محليًا)' : 'تم التعديل (محليًا)');
  }

  function exportJSON() {
    var blob = new Blob([JSON.stringify(db, null, 1)], { type: 'application/json' });
    var a = document.createElement('a');
    a.href = URL.createObjectURL(blob); a.download = 'resources.json'; a.click();
    setTimeout(function () { URL.revokeObjectURL(a.href); }, 4000);
    toast('تم تنزيل resources.json');
  }

  function importJSON(file) {
    var fr = new FileReader();
    fr.onload = function () {
      try {
        var d = JSON.parse(fr.result);
        if (!d.resources || !d.resources.length) throw new Error('ملف غير صالح');
        db = d; saveLocal(); renderTable(); toast('تم الاستيراد: ' + d.resources.length + ' موردًا');
      } catch (err) { toast('تعذر قراءة الملف: ' + err.message); }
    };
    fr.readAsText(file);
  }

  /* ---------- GitHub publish ---------- */
  async function publish() {
    var gh = store(KEY_GH) || {};
    gh.owner = $('#g_owner').value.trim(); gh.repo = $('#g_repo').value.trim();
    gh.path = $('#g_path').value.trim() || 'resources.json'; gh.branch = $('#g_branch').value.trim() || 'main';
    if ($('#g_token').value.trim()) gh.token = $('#g_token').value.trim();
    store(KEY_GH, gh);
    if (!gh.token) { toast('محتاج رمز الوصول (Token) مرة واحدة'); return; }
    var st = $('#g_status'); st.textContent = 'جارٍ النشر…';
    try {
      var api = 'https://api.github.com/repos/' + gh.owner + '/' + gh.repo + '/contents/' + gh.path;
      var headers = { Authorization: 'Bearer ' + gh.token, Accept: 'application/vnd.github+json' };
      var cur = await fetch(api + '?ref=' + encodeURIComponent(gh.branch), { headers: headers });
      var sha = null;
      if (cur.ok) { var j = await cur.json(); sha = j.sha; }
      var body = { message: 'تحديث بيانات المكتبة من لوحة التحكم — ' + new Date().toISOString().slice(0, 16).replace('T', ' '), branch: gh.branch, content: btoa(unescape(encodeURIComponent(JSON.stringify(db, null, 1)))) };
      if (sha) body.sha = sha;
      var res = await fetch(api, { method: 'PUT', headers: headers, body: JSON.stringify(body) });
      if (!res.ok) { var t = await res.text(); throw new Error(res.status + ' ' + t.slice(0, 140)); }
      var out = await res.json();
      st.innerHTML = 'تم النشر ✓ — <a href="' + out.commit.html_url + '" target="_blank" rel="noopener">شوف الـ commit</a>. الموقع هيتحدث خلال دقيقة تقريبًا.';
      toast('تم النشر على GitHub');
    } catch (err) {
      st.textContent = 'فشل النشر: ' + err.message;
    }
  }

  /* ---------- boot ---------- */
  function boot() {
    loadData().then(function (d) {
      SECTIONS = d.sections || [];
      $('#stat').textContent = d.resources.length + ' موردًا في ' + SECTIONS.length + ' أقسام';
      renderTable(); fillSectionSelects();
      var gh = store(KEY_GH) || {};
      $('#g_owner').value = gh.owner || 'mohamed-ezz-e'; $('#g_repo').value = gh.repo || 'ezz-ai-library';
      $('#g_path').value = gh.path || 'resources.json'; $('#g_branch').value = gh.branch || 'main';
      $('#g_token').value = gh.token || '';
    });
    $('#tq').addEventListener('input', renderTable);
    $('#btnNew').addEventListener('click', function () { openForm(null); });
    $('#f_s').addEventListener('change', fillSectionSelects);
    $('#form').addEventListener('submit', submitForm);
    $('#btnCancel').addEventListener('click', function () { $('#formPanel').hidden = true; });
    $('#btnExport').addEventListener('click', exportJSON);
    $('#btnImport').addEventListener('click', function () { $('#fileImport').click(); });
    $('#fileImport').addEventListener('change', function (e) { if (e.target.files[0]) importJSON(e.target.files[0]); });
    $('#btnPublish').addEventListener('click', publish);
    $('#btnReset').addEventListener('click', function () {
      if (!confirm('حذف التعديلات المحلية والرجوع لملف الموقع الحالي؟')) return;
      localStorage.removeItem(KEY_DB); location.reload();
    });
    $('#tbody').addEventListener('click', function (e) {
      var ed = e.target.closest('[data-edit]'), dl = e.target.closest('[data-del]');
      if (ed) openForm(Number(ed.getAttribute('data-edit')));
      if (dl) {
        var i = Number(dl.getAttribute('data-del'));
        if (confirm('حذف: ' + db.resources[i].n + '؟')) { db.resources.splice(i, 1); saveLocal(); renderTable(); }
      }
    });
  }

  document.addEventListener('DOMContentLoaded', function () {
    if (sessionStorage.getItem('ezz_admin_ok')) { $('#gate').hidden = true; $('#app').hidden = false; boot(); }
    $('#btnUnlock').addEventListener('click', unlock);
    $('#passInput').addEventListener('keydown', function (e) { if (e.key === 'Enter') unlock(); });
  });
})();
