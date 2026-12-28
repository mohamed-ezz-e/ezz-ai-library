/* لوحة إدارة بوابة عز — admin.js
   تعمل بلا خادم: التعديلات تُحفظ كمسودة في هذا المتصفح، ثم تُصدَّر ملف JSON
   ويُدمجها مالك النشر في ملفات البيانات. لا تُنشر أي مسودة تلقائيًا. */
(function () {
  'use strict';
  var DK = 'ezz_opps_drafts_v1', PK = 'ezz_opps_pub_v1', HK = 'ezz_opps_hidden_v1', RK = 'ezz_opps_role_v1';
  var ROLES = {
    admin: { ar: 'مدير المكتبة', can: ['إضافة', 'تعديل', 'حذف', 'نشر', 'مراجعة المصادر', 'إدارة التنبيهات'] },
    editor: { ar: 'محرر محتوى', can: ['إضافة', 'تعديل'] },
    reviewer: { ar: 'مراجع مصادر', can: ['مراجعة المصادر', 'تسجيل تاريخ التحقق'] },
    supervisor: { ar: 'مشرف قسم', can: ['تعديل', 'اعتماد النشر داخل القسم'] }
  };
  function $(s, c) { return (c || document).querySelector(s); }
  function $$(s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function load(k, d) { try { return JSON.parse(localStorage.getItem(k) || 'null') || d; } catch (e) { return d; } }
  function save(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  function toast(m) { var t = $('#toast'); if (!t) return; t.textContent = m; t.classList.add('show'); clearTimeout(t._h); t._h = setTimeout(function () { t.classList.remove('show'); }, 2200); }
  var ST = { open: 'مفتوح', upcoming: 'لم يُفتح بعد', closed: 'مغلق', expired: 'منتهي', pending: 'بانتظار تأكيد' };
  var SEC = { A: 'أ) دورات', B: 'ب) منح', C: 'ج) توظيف وزمالات' };
  function fmt(iso) { if (!iso) return '—'; var d = new Date(iso); return isNaN(d) ? '—' : d.toLocaleDateString('en-GB', { day: '2-digit', month: '2-digit', year: 'numeric' }); }

  function ready(fn) {
    var tries = 0;
    (function tick() {
      if (document.documentElement.getAttribute('data-ready') === '1' && window.EZZ_OPPS) { fn(); return; }
      if (++tries > 100) { var e = $('#adminErr'); if (e) { e.hidden = false; e.textContent = 'تعذر تحميل البيانات — افتح الصفحة عبر خادم ويب.'; } return; }
      setTimeout(tick, 100);
    })();
  }

  ready(function () {
    var L = window.EZZ_OPPS.lookups(), O = window.EZZ_OPPS.all(), META = window.EZZ_OPPS.meta();
    var drafts = load(DK, {}), pub = load(PK, {}), hidden = load(HK, []), role = load(RK, 'admin');
    var maps = L._maps;

    /* ---- role ---- */
    var roleSel = $('#roleSel');
    if (roleSel) {
      roleSel.innerHTML = Object.keys(ROLES).map(function (k) { return '<option value="' + k + '">' + esc(ROLES[k].ar) + '</option>'; }).join('');
      roleSel.value = role;
      roleSel.addEventListener('change', function () { role = roleSel.value; save(RK, role); paintPerms(); });
    }
    function paintPerms() {
      var p = $('#permList'); if (!p) return;
      p.textContent = 'الصلاحيات: ' + ROLES[role].can.join(' · ');
    }

    function merged() {
      return O.filter(function (o) { return hidden.indexOf(o.id) === -1; }).map(function (o) {
        var d = drafts[o.id];
        var m = d ? Object.assign({}, o, d) : o;
        m._published = pub[o.id] !== 'draft';
        m._isDraft = !!d;
        return m;
      });
    }

    /* ---- table ---- */
    function paintTable() {
      var tb = $('#adminBody'); if (!tb) return;
      var rows = merged();
      var q = ($('#adminSearch') && $('#adminSearch').value || '').trim();
      if (q) rows = rows.filter(function (o) { return (o.id + ' ' + (o.name && (o.name.ar + ' ' + o.name.en))).indexOf(q) > -1; });
      tb.innerHTML = rows.map(function (o) {
        var due = !o.verified || (Date.now() - new Date(o.verified).getTime()) > 30 * 86400000;
        return '<tr>' +
          '<td>' + esc(o.id) + '</td>' +
          '<td>' + esc(o.name ? o.name.ar : '') + '<br><small class="muted">' + esc(o.name ? o.name.en : '') + '</small></td>' +
          '<td>' + esc(SEC[o.section] || o.section) + '</td>' +
          '<td>' + esc(ST[o.status] || o.status) + '</td>' +
          '<td>' + esc(fmt(o.verified)) + (due ? ' <span class="badge pending">مراجعة</span>' : '') + '</td>' +
          '<td>' + (o._published ? '<span class="badge open">منشورة</span>' : '<span class="badge closed">مسودة</span>') + (o._isDraft ? ' <span class="badge gold">تعديل محلي</span>' : '') + '</td>' +
          '<td><div class="row">' +
            '<button class="btn btn-ghost btn-sm" data-edit="' + esc(o.id) + '">تعديل</button>' +
            '<button class="btn btn-ghost btn-sm" data-pub="' + esc(o.id) + '">' + (o._published ? 'إخفاء' : 'نشر') + '</button>' +
            '<button class="btn btn-ghost btn-sm" data-del="' + esc(o.id) + '">حذف</button>' +
          '</div></td>' +
        '</tr>';
      }).join('') || '<tr><td colspan="7">لا سجلات.</td></tr>';
      $$('[data-edit]', tb).forEach(function (b) { b.addEventListener('click', function () { openForm(b.getAttribute('data-edit')); }); });
      $$('[data-pub]', tb).forEach(function (b) {
        b.addEventListener('click', function () {
          if (role === 'editor') { toast('هذا الدور لا يملك صلاحية النشر'); return; }
          var id = b.getAttribute('data-pub');
          pub[id] = pub[id] === 'draft' ? 'published' : 'draft';
          save(PK, pub); paintTable(); toast('تم تحديث حالة النشر محليًا');
        });
      });
      $$('[data-del]', tb).forEach(function (b) {
        b.addEventListener('click', function () {
          if (role !== 'admin') { toast('الحذف متاح لمدير المكتبة فقط'); return; }
          var id = b.getAttribute('data-del');
          if (!confirm('حذف/إخفاء ' + id + '؟')) return;
          hidden.push(id); save(HK, hidden); paintTable();
        });
      });
    }

    /* ---- form ---- */
    var editing = null;
    function openForm(id) {
      var o = merged().filter(function (x) { return x.id === id; })[0];
      if (!o) return;
      editing = id;
      var f = $('#editForm');
      f.hidden = false;
      $('#editTitle').textContent = 'تعديل: ' + (o.name ? o.name.ar : id);
      f.elements.id.value = o.id;
      f.elements.name_ar.value = o.name ? o.name.ar : '';
      f.elements.name_en.value = o.name ? o.name.en : '';
      f.elements.status.value = o.status;
      f.elements.deadline.value = (o.dates && o.dates.deadline) ? String(o.dates.deadline).slice(0, 10) : '';
      f.elements.apply.value = o.links.apply;
      f.elements.announcement.value = o.links.announcement;
      f.elements.verified.value = o.verified || '';
      f.elements.json.value = JSON.stringify(o, null, 2).replace(/"_published"[\s\S]*$/m, '').replace(/"_isDraft"[\s\S]*$/m, '');
      $('#editForm').scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
    var form = $('#editForm');
    if (form) {
      form.addEventListener('submit', function (e) {
        e.preventDefault();
        if (role === 'reviewer') { toast('دور مراجع المصادر لا يعدّل بيانات الفرصة'); return; }
        var raw = form.elements.json.value;
        var obj;
        try { obj = JSON.parse(raw); } catch (err) { toast('JSON غير صالح: ' + err.message); return; }
        obj.name = { ar: form.elements.name_ar.value, en: form.elements.name_en.value };
        obj.status = form.elements.status.value;
        obj.dates = obj.dates || {};
        obj.dates.deadline = form.elements.deadline.value || null;
        obj.links = obj.links || {};
        obj.links.apply = form.elements.apply.value;
        obj.links.announcement = form.elements.announcement.value;
        obj.verified = form.elements.verified.value || obj.verified;
        delete obj._published; delete obj._isDraft;
        drafts[editing] = obj; save(DK, drafts);
        pub[editing] = 'draft'; save(PK, pub);
        paintTable(); toast('حُفظت كمسودة محلية — تصدير ثم دمج لنشرها');
      });
      $('#cancelEdit').addEventListener('click', function () { form.hidden = true; editing = null; });
    }

    /* ---- review queue ---- */
    function paintQueue() {
      var box = $('#reviewQueue'); if (!box) return;
      var rows = (META.manual_review || []).map(function (r) {
        var o = merged().filter(function (x) { return x.id === r.opp_id; })[0];
        return '<tr><td>' + esc(o ? (o.name ? o.name.ar : r.opp_id) : r.opp_id) + '</td><td>' + esc(r.reason_ar) + '</td><td>' + esc(fmt(r.next_check)) + '</td>' +
          '<td><button class="btn btn-ghost btn-sm" data-ok="' + esc(r.opp_id) + '">تم التحقق اليوم</button></td></tr>';
      }).join('');
      var stale = merged().filter(function (o) { return !o.verified || (Date.now() - new Date(o.verified).getTime()) > 30 * 86400000; })
        .map(function (o) { return '<tr><td>' + esc(o.name ? o.name.ar : o.id) + '</td><td>لم تُراجع منذ أكثر من 30 يومًا</td><td>—</td><td><button class="btn btn-ghost btn-sm" data-ok="' + esc(o.id) + '">تم التحقق اليوم</button></td></tr>'; }).join('');
      box.innerHTML = rows + stale || '<tr><td colspan="4">لا عناصر تحتاج مراجعة.</td></tr>';
      $$('[data-ok]', box).forEach(function (b) {
        b.addEventListener('click', function () {
          var id = b.getAttribute('data-ok');
          var d = drafts[id] || {};
          d.verified = new Date().toISOString().slice(0, 10);
          drafts[id] = d; save(DK, drafts); paintTable(); paintQueue(); toast('سُجل تاريخ تحقق جديد كمسودة');
        });
      });
    }

    /* ---- export / import ---- */
    function download(name, text) {
      var blob = new Blob([text], { type: 'application/json;charset=utf-8' });
      var a = document.createElement('a');
      a.href = URL.createObjectURL(blob); a.download = name; a.click();
      setTimeout(function () { URL.revokeObjectURL(a.href); }, 1500);
    }
    var exp = $('#exportBtn');
    if (exp) exp.addEventListener('click', function () {
      var out = { library: 'مكتبة عز للذكاء الاصطناعي', url: 'https://ezz-library.pages.dev', generated: new Date().toISOString(), drafts: drafts, unpublished: Object.keys(pub).filter(function (k) { return pub[k] === 'draft'; }), hidden: hidden, records: merged() };
      download('ezz-opps-export-' + new Date().toISOString().slice(0, 10) + '.json', JSON.stringify(out, null, 2));
      toast('تم تصدير الملف');
    });
    var imp = $('#importInput');
    if (imp) imp.addEventListener('change', function () {
      var f = imp.files[0]; if (!f) return;
      var r = new FileReader();
      r.onload = function () {
        try {
          var d = JSON.parse(r.result);
          if (d.drafts) { drafts = d.drafts; save(DK, drafts); }
          if (d.unpublished) { pub = {}; d.unpublished.forEach(function (k) { pub[k] = 'draft'; }); save(PK, pub); }
          paintTable(); paintQueue(); toast('تم استيراد المسودات');
        } catch (e) { toast('ملف غير صالح'); }
      };
      r.readAsText(f);
    });
    var clr = $('#clearBtn');
    if (clr) clr.addEventListener('click', function () {
      if (!confirm('حذف كل المسودات المحلية؟')) return;
      drafts = {}; pub = {}; hidden = []; save(DK, drafts); save(PK, pub); save(HK, hidden);
      paintTable(); paintQueue(); toast('حُذفت المسودات');
    });
    var s = $('#adminSearch');
    if (s) s.addEventListener('input', paintTable);
    var nb = $('#newBtn');
    if (nb) nb.addEventListener('click', function () {
      var id = prompt('معرّف جديد للفرصة (بالإنجليزية بدون مسافات):');
      if (!id) return;
      var tpl = { id: id, kind: 'course', section: 'A', name: { ar: '', en: '' }, org_id: '', country_ids: [], organizer_type: '', field_ids: [], language_ids: [], summary: { ar: '' }, status: 'pending', dates: { announced: null, opens: null, deadline: null }, links: { announcement: '', apply: '', organizer: '' }, verified: new Date().toISOString().slice(0, 10), source_id: '', source_class: 'F', evidence: [], caveats: { ar: [] } };
      drafts[id] = tpl; save(DK, drafts); paintTable(); openForm(id);
    });

    paintPerms(); paintTable(); paintQueue();
  });
})();
