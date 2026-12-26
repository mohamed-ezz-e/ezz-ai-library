/* أدوات العرض — تكبير الخط، وضع ليلي، تباين عالي.
   كل حاجة بتتخزن في المتصفح نفسه (localStorage) ومفيش أي إرسال لأي خادم.
   الصفحة اللي بتحمّل الملف ده بتاخد شريط أدوات صغير تحت، من غير أي تعديل في محتواها. */
(function () {
  var KEY = 'ezz.a11y';
  var root = document.documentElement;
  var state = { fs: '', theme: '', hc: '' };
  try {
    var saved = JSON.parse(localStorage.getItem(KEY) || '{}');
    if (saved && typeof saved === 'object') {
      state.fs = saved.fs || '';
      state.theme = saved.theme || '';
      state.hc = saved.hc || '';
    }
  } catch (e) { /* متصفح بيمنع التخزين — بنكمل بالافتراضي */ }

  var CSS = ''
    + '.a11y{position:fixed;inset-inline-start:1rem;bottom:1rem;z-index:80;font-family:inherit;direction:rtl}'
    + '.a11y-toggle{min-height:48px;min-width:48px;display:inline-flex;align-items:center;justify-content:center;background:#0A1A33;color:#fff;border:1px solid #C8A45C;border-radius:999px;padding:.55rem .95rem;font-size:.85rem;font-weight:800;cursor:pointer;box-shadow:0 8px 22px rgba(5,15,30,.25)}'
    + '.a11y-toggle:hover{background:#132F55}'
    + '.a11y-panel{position:absolute;bottom:3rem;inset-inline-start:0;background:#fff;color:#0F1C2E;border:1px solid #E6EAF0;border-radius:14px;padding:.5rem;display:flex;flex-direction:column;gap:.35rem;min-width:12rem;box-shadow:0 18px 40px rgba(5,15,30,.22)}'
    + '.a11y-panel[hidden]{display:none}'
    + '.a11y-panel button{min-height:44px;display:flex;align-items:center;background:#F3F5F9;border:1px solid #E1E6EE;border-radius:9px;padding:.5rem .7rem;font-size:.85rem;font-weight:700;color:#0F1C2E;cursor:pointer;text-align:start}'
    + '.a11y-panel button:hover{background:#E9EEF6}'
    // على الشاشات الصغيرة الزر العايم كان بيغطي سطر من النص. بقى شريط رفيع
    // بعرض الشاشة في آخرها، والصفحة بتحجز مساحته فمفيش نص بيتخبى تحته.
    + '@media (max-width:480px){'
    + '.a11y{inset-inline:0;bottom:0;padding:.3rem .5rem;background:rgba(255,255,255,.97);border-top:1px solid #E6EAF0}'
    + '.a11y-toggle{width:100%;border-radius:10px;padding:.45rem .7rem;font-size:.8rem;box-shadow:none}'
    + '.a11y-panel{bottom:3.1rem;inset-inline:.4rem;min-width:0}'
    + 'body{padding-bottom:3.4rem}'
    + '}'
    + '.a11y-panel button[aria-pressed="true"]{background:#0A1A33;color:#fff;border-color:#0A1A33}'
    + 'html[data-fs="sm"]{font-size:14px}'
    + 'html[data-fs="lg"]{font-size:18px}'
    + 'html[data-fs="xl"]{font-size:20.5px}'
    + 'html[data-fs="lg"] .hdr-in,html[data-fs="xl"] .hdr-in{flex-wrap:wrap;row-gap:.35rem}'
    + 'html[data-fs="lg"] .nav,html[data-fs="xl"] .nav{flex-wrap:wrap}'
    + 'html[data-fs="lg"] body[data-page="home"] .nav,html[data-fs="xl"] body[data-page="home"] .nav{flex-wrap:wrap}'
    + 'html[data-fs="lg"] .nav a,html[data-fs="xl"] .nav a,html[data-fs="lg"] body[data-page="home"] .nav a,html[data-fs="xl"] body[data-page="home"] .nav a{white-space:normal}'
    + 'html[data-fs="lg"] .wrap,html[data-fs="xl"] .wrap{width:min(1180px,94vw)}'
    + 'html[data-theme="dark"]{--white:#0B1220;--ink:#E9EEF7;--card:#121C2E;--muted:#A7B6CB;--muted-2:#93A3B8;--line:rgba(200,164,92,.30)}'
    + 'html[data-theme="dark"] body{background:#0B1220;color:#E9EEF7}'
    + 'html[data-theme="dark"] .hdr,html[data-theme="dark"] body[data-page="home"] .hdr{background:#08122A;border-bottom:1px solid rgba(255,255,255,.12)}'
    + 'html[data-theme="dark"] body[data-page="home"] .brand-t strong{color:#F3F6FB}'
    + 'html[data-theme="dark"] body[data-page="home"] .nav a{color:#DCE6F3}'
    + 'html[data-theme="dark"] .scard,html[data-theme="dark"] .rcard,html[data-theme="dark"] .block,html[data-theme="dark"] .panel,html[data-theme="dark"] table,html[data-theme="dark"] .searchbox{background:#121C2E;border-color:rgba(255,255,255,.12);color:#E9EEF7}'
    + 'html[data-theme="dark"] .scard .scnt{border-color:rgba(255,255,255,.12);color:#A7B6CB}'
    + 'html[data-theme="dark"] h1,html[data-theme="dark"] h2,html[data-theme="dark"] h3,html[data-theme="dark"] h4,html[data-theme="dark"] strong,html[data-theme="dark"] .sec-title{color:#F3F6FB}'
    + 'html[data-theme="dark"] p,html[data-theme="dark"] li,html[data-theme="dark"] .muted{color:#C8D3E2}'
    + 'html[data-theme="dark"] .searchbox input{color:#E9EEF7}'
    + 'html[data-theme="dark"] .a11y-panel{background:#121C2E;border-color:rgba(255,255,255,.14);color:#E9EEF7}'
    + 'html[data-theme="dark"] .a11y-panel button{background:#1A2740;border-color:#243553;color:#E9EEF7}'
    + 'html[data-theme="dark"] .searchbox,html[data-theme="dark"] .filters,html[data-theme="dark"] .empty,html[data-theme="dark"] .prose,html[data-theme="dark"] .panel,html[data-theme="dark"] .pband-a,html[data-theme="dark"] .btn-ghost,html[data-theme="dark"] .chip,html[data-theme="dark"] .scope,html[data-theme="dark"] .sec-head--home .more,html[data-theme="dark"] select,html[data-theme="dark"] input{background:#121C2E;color:#E9EEF7;border-color:rgba(255,255,255,.14)}'
    + 'html[data-theme="dark"] .grid-sections--home .scard .ico,html[data-theme="dark"] .pband-ico{background:#1A2740;color:#E9EEF7}'
    + 'html[data-theme="dark"] body[data-page="home"] .nav a:hover,html[data-theme="dark"] body[data-page="home"] .nav a[aria-current="page"]{background:rgba(200,164,92,.20);color:#fff}'
    + 'html[data-theme="dark"] body[data-page="home"] .icon-btn{background:#1A2740;color:#E9EEF7;border-color:#243553}'
    + 'html[data-theme="dark"] .rcard p,html[data-theme="dark"] .scard p,html[data-theme="dark"] .tag{color:#C8D3E2}'
    + 'html[data-hc="1"]{--white:#000;--ink:#FFFFFF;--card:#000;--navy:#000;--navy-2:#000;--gold:#FFD400;--gold-2:#FFD400;--line:#FFFFFF;--muted:#FFFFFF;--muted-2:#FFFFFF}'
    + 'html[data-hc="1"] body,html[data-hc="1"] .hero,html[data-hc="1"] .hdr,html[data-hc="1"] body[data-page="home"] .hdr,html[data-hc="1"] footer{background:#000 !important;color:#fff !important;background-image:none !important}'
    + 'html[data-hc="1"] .scard,html[data-hc="1"] .rcard,html[data-hc="1"] .block,html[data-hc="1"] .panel,html[data-hc="1"] table{background:#000 !important;border:1px solid #fff !important}'
    + 'html[data-hc="1"] .scard *,html[data-hc="1"] .rcard *,html[data-hc="1"] p,html[data-hc="1"] li,html[data-hc="1"] h1,html[data-hc="1"] h2,html[data-hc="1"] h3,html[data-hc="1"] h4{color:#fff !important}'
    + 'html[data-hc="1"] a{color:#FFD400 !important;text-decoration:underline !important}'
    + 'html[data-hc="1"] .btn,html[data-hc="1"] button{background:#FFD400 !important;color:#000 !important;border-color:#FFD400 !important}'
    + '@media print{.a11y{display:none}}';

  function paint() {
    if (state.fs) { root.setAttribute('data-fs', state.fs); } else { root.removeAttribute('data-fs'); }
    if (state.theme) { root.setAttribute('data-theme', state.theme); } else { root.removeAttribute('data-theme'); }
    if (state.hc) { root.setAttribute('data-hc', state.hc); } else { root.removeAttribute('data-hc'); }
    var t = document.querySelector('[data-act="theme"]');
    if (t) t.setAttribute('aria-pressed', state.theme === 'dark' ? 'true' : 'false');
    var h = document.querySelector('[data-act="hc"]');
    if (h) h.setAttribute('aria-pressed', state.hc === '1' ? 'true' : 'false');
  }

  function save() {
    try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) { /* ignore */ }
    paint();
  }

  function build() {
    var style = document.createElement('style');
    style.textContent = CSS;
    document.head.appendChild(style);

    var box = document.createElement('div');
    box.className = 'a11y';
    box.setAttribute('role', 'region');
    box.setAttribute('aria-label', 'أدوات العرض');
    box.innerHTML =
      '<button class="a11y-toggle" type="button" aria-expanded="false" aria-controls="a11yPanel">أدوات العرض</button>' +
      '<div class="a11y-panel" id="a11yPanel" hidden>' +
      '<button type="button" data-act="fs+">تكبير الخط +</button>' +
      '<button type="button" data-act="fs-">تصغير الخط −</button>' +
      '<button type="button" data-act="theme" aria-pressed="false">وضع ليلي</button>' +
      '<button type="button" data-act="hc" aria-pressed="false">تباين عالي</button>' +
      '<button type="button" data-act="reset">إعادة الضبط</button>' +
      '</div>';
    document.body.appendChild(box);

    var toggle = box.querySelector('.a11y-toggle');
    var panel = box.querySelector('.a11y-panel');
    toggle.addEventListener('click', function () {
      var open = panel.hasAttribute('hidden');
      if (open) { panel.removeAttribute('hidden'); } else { panel.setAttribute('hidden', ''); }
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    box.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && !panel.hasAttribute('hidden')) {
        panel.setAttribute('hidden', '');
        toggle.setAttribute('aria-expanded', 'false');
        toggle.focus();
      }
    });
    box.addEventListener('click', function (e) {
      var b = e.target.closest('[data-act]');
      if (!b) return;
      var act = b.getAttribute('data-act');
      var order = ['sm', '', 'lg', 'xl'];
      if (act === 'fs+') { state.fs = order[Math.min(order.length - 1, order.indexOf(state.fs) + 1)]; }
      else if (act === 'fs-') { state.fs = order[Math.max(0, order.indexOf(state.fs) - 1)]; }
      else if (act === 'theme') { state.theme = state.theme === 'dark' ? '' : 'dark'; }
      else if (act === 'hc') { state.hc = state.hc === '1' ? '' : '1'; }
      else if (act === 'reset') { state = { fs: '', theme: '', hc: '' }; }
      save();
    });
    paint();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', build);
  } else {
    build();
  }
})();
