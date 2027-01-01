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
    + '.a11y-panel{position:absolute;bottom:3rem;inset-inline-start:0;max-width:calc(100vw - 2rem);box-sizing:border-box;background:#fff;color:#0F1C2E;border:1px solid #E6EAF0;border-radius:14px;padding:.5rem;display:flex;flex-direction:column;gap:.35rem;min-width:12rem;box-shadow:0 18px 40px rgba(5,15,30,.22)}'
    + '.a11y-panel[hidden]{display:none}'
    + '.a11y-panel button{min-height:44px;display:flex;align-items:center;background:#F3F5F9;border:1px solid #E1E6EE;border-radius:9px;padding:.5rem .7rem;font-size:.85rem;font-weight:700;color:#0F1C2E;cursor:pointer;text-align:start}'
    + '.a11y-panel button:hover{background:#E9EEF6}'
    // (١ يناير ٢٠٢٧، main) الشريط الثابت كان قاعد على المحتوى اللي بيتقرأ. بيختفي
    // مع النزول ويرجع مع الطلوع — نفس مكانه، بس مش فوق السطر اللي بتقراه.
    + '.a11y{transition:transform .22s ease,opacity .22s ease}'
    + '.a11y[data-hide="1"]{transform:translateY(130%);opacity:0;pointer-events:none}'
    + '@media (prefers-reduced-motion:reduce){.a11y{transition:none}}'
    // على الشاشات الصغيرة الزر العايم كان بيغطي سطر من النص. بقى شريط رفيع
    // بعرض الشاشة في آخرها، والصفحة بتحجز مساحته فمفيش نص بيتخبى تحته.
    + '@media (max-width:480px){'
    + '.a11y{inset-inline:0;bottom:0;padding:.3rem .5rem;background:rgba(255,255,255,.97);border-top:1px solid #E6EAF0;max-width:100vw;box-sizing:border-box}'
    + '.a11y-toggle{width:100%;max-width:100%;border-radius:10px;padding:.45rem .7rem;font-size:.8rem;box-shadow:none}'
    + '.a11y-panel{position:fixed;left:.4rem;right:.4rem;bottom:3.1rem;min-width:0;max-width:calc(100vw - .8rem);max-height:60vh;overflow:auto;box-sizing:border-box}'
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
    // الوضع الليلي لازم يغيّر توكنز النظام (--c-* والأدوار)، مش الأسماء القديمة بس —
    // بعد تحويل المكتبة لتوكنز، الأسماء القديمة مابقتش بتلوّن أغلب النصوص.
    + 'html[data-theme="dark"]{'
      + '--bg-page:#0B1220;--bg-surface:#121C2E;--bg-surface-2:#16233A;--bg-inverse:#08122A;--bg-inverse-2:#101B33;'
      + '--c-ink-050:#0B1220;--c-ink-100:#16233A;--c-ink-150:#1D2C46;--c-ink-200:#C8D3E2;--c-ink-250:#DCE4F0;'
      + '--c-ink-900:#F5F8FC;--c-ink-800:#E9EEF7;--c-ink-700:#DCE4F0;--c-ink-600:#C8D3E2;--c-ink-500:#C8D3E2;--c-ink-400:#B4C2D6;--c-ink-300:#C8D3E2;'
      + '--text-strong:#F5F8FC;--text-body:#E9EEF7;--text-muted:#C8D3E2;--text-on-dark:#F5F8FC;--text-on-dark-muted:#C8D3E2;--text-link:#FFD400;'
      + '--c-gold-700:#FFD400;--c-gold-600:#FFD400;--c-gold-500:#FFD400;--c-gold-400:#FFD400;--c-gold-300:#FFD400;--c-gold-200:#FFE680;--c-gold-100:#3A2F10;--c-gold-050:#241D0A;'
      + '--text-gold:#FFD400;--text-gold-on-dark:#FFD400;--accent:#FFD400;--accent-text:#FFD400;--text-on-gold:#0B1220;--text-on-brand:#FFFFFF;--gold-dim:#241D0A;--golddim:#241D0A;--info:#9CC7FF;--ok:#7EE2A8;--warn:#FFD400;--bad:#FF9A9A;'
      + '--border:rgba(255,255,255,.28);--border-subtle:rgba(255,255,255,.16);--border-strong:rgba(255,255,255,.42);--border-brand:#FFD400;--border-on-dark:rgba(255,255,255,.20);'
      + '--success:#7EE2A8;--success-bg:#0E2419;--success-border:#2F6B4C;--warning:#FFD400;--warning-bg:#241D0A;--warning-border:#6B5A18;'
      + '--danger:#FF9A9A;--danger-bg:#2A1414;--danger-border:#6E3030;--info:#9CC7FF;--info-bg:#101C2E;--info-border:#2E4A72;'
      + '--accent2:#C9B6FF;--accent2-bg:#1B1630;--accent2-border:#413A63;'
      + '--c-green-700:#7EE2A8;--c-green-600:#0B7A43;--c-green-200:#2F6B4C;--c-green-100:#0E2419;'
      + '--c-amber-700:#FFD400;--c-amber-200:#6B5A18;--c-amber-100:#241D0A;'
      + '--c-red-700:#FF9A9A;--c-red-200:#6E3030;--c-red-100:#2A1414;'
      + '--c-info-700:#9CC7FF;--c-info-200:#2E4A72;--c-info-100:#101C2E;'
      + '--c-accent-700:#C9B6FF;--c-accent-200:#413A63;--c-accent-100:#1B1630;'
      + '--white:#0B1220;--ink:#E9EEF7;--card:#121C2E;--muted:#C8D3E2;--muted-2:#C8D3E2;--navy:#0B1220;--navy-2:#101B33;--navy-3:#16233A;'
      + '--gold:#FFD400;--gold-2:#FFD400;--line:rgba(255,212,0,.35);--ok:#7EE2A8;}'
    + 'html[data-theme="dark"] body{background:#0B1220;color:#E9EEF7}'
    + 'html[data-theme="dark"] .art-h{color:var(--text-strong)}'
    + 'html[data-theme="dark"] .hdr,html[data-theme="dark"] body[data-page="home"] .hdr{background:#08122A;border-bottom:1px solid rgba(255,255,255,.12)}'
    + 'html[data-theme="dark"] body[data-page="home"] .brand-t strong{color:#F3F6FB}'
    + 'html[data-theme="dark"] body[data-page="home"] .nav a{color:#DCE6F3}'
    + 'html[data-theme="dark"] .scard,html[data-theme="dark"] .rcard,html[data-theme="dark"] .block,html[data-theme="dark"] .panel,html[data-theme="dark"] table,html[data-theme="dark"] .searchbox{background:#121C2E;border-color:rgba(255,255,255,.12);color:#E9EEF7}'
    + 'html[data-theme="dark"] .scard .scnt{border-color:rgba(255,255,255,.12);color:#A7B6CB}'
    + 'html[data-theme="dark"] h1,html[data-theme="dark"] h2,html[data-theme="dark"] h3,html[data-theme="dark"] h4,html[data-theme="dark"] strong,html[data-theme="dark"] .sec-title{color:#F3F6FB}'
    + 'html[data-theme="dark"] p,html[data-theme="dark"] li,html[data-theme="dark"] .muted{color:#C8D3E2}'
    // (٣٠ ديسمبر ٢٠٢٦) عناصر ليها خلفية فاتحة **خاصة بيها**: قاعدة النص الفاتح
    // العامة كانت بتمسها، فالكارت الأبيض بقى نصه فاتح (1.16:1) وشريط «مجانية
    // بالكامل» الذهبي اختفى (1.06:1). القاعدة العامة متلمسش العناصر دي.
    + 'html[data-theme="dark"] .path-card{background:#fff;color:#22334A}'
    + 'html[data-theme="dark"] .path-desc{color:#4A5A73}'
    + 'html[data-theme="dark"] .path-go{color:#7A611C}'
    + 'html[data-theme="dark"] p.hero-free{color:#07182F}'
    + 'html[data-theme="dark"] .searchbox input{color:#E9EEF7}'
    + 'html[data-theme="dark"] .a11y-panel{background:#121C2E;border-color:rgba(255,255,255,.14);color:#E9EEF7}'
    + 'html[data-theme="dark"] .a11y-panel button{background:#1A2740;border-color:#243553;color:#E9EEF7}'
    + 'html[data-theme="dark"] .searchbox,html[data-theme="dark"] .filters,html[data-theme="dark"] .empty,html[data-theme="dark"] .prose,html[data-theme="dark"] .panel,html[data-theme="dark"] .pband-a,html[data-theme="dark"] .btn-ghost,html[data-theme="dark"] .chip,html[data-theme="dark"] .scope,html[data-theme="dark"] .sec-head--home .more,html[data-theme="dark"] select,html[data-theme="dark"] input{background:#121C2E;color:#E9EEF7;border-color:rgba(255,255,255,.14)}'
    + 'html[data-theme="dark"] .grid-sections--home .scard .ico,html[data-theme="dark"] .pband-ico{background:#1A2740;color:#E9EEF7}'
    + 'html[data-theme="dark"] body[data-page="home"] .nav a:hover,html[data-theme="dark"] body[data-page="home"] .nav a[aria-current="page"]{background:rgba(200,164,92,.20);color:#fff}'
    + 'html[data-theme="dark"] body[data-page="home"] .icon-btn{background:#1A2740;color:#E9EEF7;border-color:#243553}'
    + 'html[data-theme="dark"] .rcard p,html[data-theme="dark"] .scard p,html[data-theme="dark"] .tag{color:#C8D3E2}'
    // التباين العالي: يغيّر توكنز النظام كلها. قبل كده كان بيغيّر الأسماء القديمة بس،
    // فالنصوص اللي بقت بتقرأ من --c-* فضلت غامقة على أسود.
    + 'html[data-hc="1"]{'
      + '--bg-page:#000;--bg-surface:#000;--bg-surface-2:#000;--bg-inverse:#000;--bg-inverse-2:#000;'
      + '--c-ink-050:#000;--c-ink-100:#000;--c-ink-150:#000;--c-ink-200:#FFF;--c-ink-250:#FFF;'
      + '--c-ink-900:#FFF;--c-ink-800:#FFF;--c-ink-700:#FFF;--c-ink-600:#FFF;--c-ink-500:#FFF;--c-ink-400:#FFF;--c-ink-300:#FFF;'
      + '--text-strong:#FFF;--text-body:#FFF;--text-muted:#FFF;--text-on-dark:#FFF;--text-on-dark-muted:#FFF;--text-link:#FFD400;'
      + '--c-gold-700:#FFD400;--c-gold-600:#FFD400;--c-gold-500:#FFD400;--c-gold-400:#FFD400;--c-gold-300:#FFD400;--c-gold-200:#FFD400;--c-gold-100:#000;--c-gold-050:#000;'
      + '--text-gold:#FFD400;--text-gold-on-dark:#FFD400;--accent:#FFD400;--accent-text:#FFD400;--text-on-gold:#000;--text-on-brand:#000;--gold-dim:#000;--golddim:#000;--info:#B0D4FF;--ok:#8FF0B8;--warn:#FFD400;--bad:#FFB0B0;'
      + '--border:#FFF;--border-subtle:#FFF;--border-strong:#FFF;--border-brand:#FFD400;--border-on-dark:#FFF;'
      + '--success:#8FF0B8;--success-bg:#000;--success-border:#8FF0B8;--warning:#FFD400;--warning-bg:#000;--warning-border:#FFD400;'
      + '--danger:#FFB0B0;--danger-bg:#000;--danger-border:#FFB0B0;--info:#B0D4FF;--info-bg:#000;--info-border:#B0D4FF;'
      + '--accent2:#D6C7FF;--accent2-bg:#000;--accent2-border:#D6C7FF;'
      + '--c-green-700:#8FF0B8;--c-green-600:#8FF0B8;--c-green-200:#000;--c-green-100:#000;'
      + '--c-amber-700:#FFD400;--c-amber-200:#000;--c-amber-100:#000;'
      + '--c-red-700:#FFB0B0;--c-red-200:#000;--c-red-100:#000;'
      + '--c-info-700:#B0D4FF;--c-info-200:#000;--c-info-100:#000;'
      + '--c-accent-700:#D6C7FF;--c-accent-200:#000;--c-accent-100:#000;'
      + '--c-brand-telegram:#000;--c-brand-facebook:#000;--c-brand-whatsapp:#000;--c-brand-youtube:#000;--c-brand-tiktok:#000;--c-brand-instagram:#000;'
      + '--white:#000;--ink:#FFF;--card:#000;--navy:#000;--navy-2:#000;--navy-3:#000;--gold:#FFD400;--gold-2:#FFD400;--line:#FFF;--muted:#FFF;--muted-2:#FFF;--ok:#8FF0B8;}'
    + 'html[data-hc="1"] body,html[data-hc="1"] .hero,html[data-hc="1"] .hdr,html[data-hc="1"] body[data-page="home"] .hdr,html[data-hc="1"] footer{background:#000 !important;color:#fff !important;background-image:none !important}'
    + 'html[data-hc="1"] .scard,html[data-hc="1"] .rcard,html[data-hc="1"] .block,html[data-hc="1"] .panel,html[data-hc="1"] table{background:#000 !important;border:1px solid #fff !important}'
    + 'html[data-hc="1"] .scard *,html[data-hc="1"] .rcard *,html[data-hc="1"] p,html[data-hc="1"] li,html[data-hc="1"] h1,html[data-hc="1"] h2,html[data-hc="1"] h3,html[data-hc="1"] h4{color:#fff !important}'
    + 'html[data-hc="1"] a{color:#FFD400 !important;text-decoration:underline !important}'
    + 'html[data-hc="1"] .btn,html[data-hc="1"] button{background:#FFD400 !important;color:#000 !important;border-color:#FFD400 !important}'
    // الوضع الليلي: الأسطح الداكنة والبحث والروابط
    + 'html[data-theme="dark"] .hdr,html[data-theme="dark"] .hero,html[data-theme="dark"] .page-head,html[data-theme="dark"] footer,html[data-theme="dark"] .band,html[data-theme="dark"] .rate-card,html[data-theme="dark"] .isl-hero,html[data-theme="dark"] .life-hero,html[data-theme="dark"] .pband-a,html[data-theme="dark"] .pband-b,html[data-theme="dark"] .soc{background-color:#08122A !important;background-image:none !important}'
    + 'html[data-theme="dark"] .btn-primary,html[data-theme="dark"] .btn{background-color:#1A2740 !important;color:#F5F8FC !important;border-color:rgba(255,255,255,.35) !important}'
    + 'html[data-theme="dark"] .btn-gold{background-color:#FFD400 !important;color:#0B1220 !important}'
    + 'html[data-theme="dark"] .soc-b,html[data-theme="dark"] .soc-b *{background-color:#1A2740 !important;color:#F5F8FC !important;border-color:rgba(255,255,255,.35) !important}'
    + 'html[data-theme="dark"] .soc-ttl{color:#FFD400 !important}'
    + 'html[data-theme="dark"] .searchbox,html[data-theme="dark"] .searchbox input,html[data-theme="dark"] .filters input,html[data-theme="dark"] .filters select{background-color:#121C2E !important;color:#F5F8FC !important}'
    + 'html[data-theme="dark"] input::placeholder,html[data-theme="dark"] textarea::placeholder{color:#C8D3E2;opacity:1}'
    + 'html[data-theme="dark"] .skip,html[data-theme="dark"] .skip *,html[data-theme="dark"] .btn-gold,html[data-theme="dark"] .btn-gold *,html[data-theme="dark"] .searchbox button,html[data-theme="dark"] .searchbox button *{color:#0B1220 !important}'
    + 'html[data-theme="dark"] .badge.gold,html[data-theme="dark"] .badge.gold *,html[data-theme="dark"] .pill-gold,html[data-theme="dark"] .pill-gold *,html[data-theme="dark"] .tag.gold,html[data-theme="dark"] .tag.gold *{color:#FFD400 !important;border-color:rgba(255,212,0,.45) !important}'
    + 'html[data-theme="dark"] .tg-follow{background-color:#FFD400 !important;color:#0B1220 !important;border-color:#FFD400 !important}'
    + 'html[data-theme="dark"] .pill-info,html[data-theme="dark"] .p-info{color:#9CC7FF !important;border-color:rgba(156,199,255,.45) !important}'
    + 'html[data-theme="dark"] .pill-ok,html[data-theme="dark"] .p-ok{color:#7EE2A8 !important;border-color:rgba(126,226,168,.45) !important}'
    + 'html[data-theme="dark"] .pill-warn,html[data-theme="dark"] .p-warn{color:#FFD400 !important;border-color:rgba(255,212,0,.45) !important}'
    + 'html[data-theme="dark"] .badge.pending,html[data-theme="dark"] .badge.pending *,html[data-theme="dark"] .notice.warn,html[data-theme="dark"] .notice.warn *,html[data-theme="dark"] .statusnote a,html[data-theme="dark"] .statusnote b,html[data-theme="dark"] .statusnote strong{color:#FFD400 !important}'
    + 'html[data-theme="dark"] [class*="warn"]:not(.btn):not(.badge.pending),html[data-theme="dark"] [class*="warn"] *{color:#FFD400 !important}'
    + 'html[data-theme="dark"] .skip{background-color:#FFD400 !important;color:#0B1220 !important;border-color:#FFD400 !important}'
    // --navy2/--navy3 مستخدمين كخلفية في ٧٢ مكان (شريط الأعمدة والهيرو)، فمش بنقلب
    // التوكن نفسه — بنلوّن العناصر اللي بتستخدمه كنص بس، ونسيب الخلفيات زي ما هي.
    + 'html[data-theme="dark"] .lib h2,html[data-theme="dark"] .lib .art-h,html[data-theme="dark"] .art-h{color:#F5F8FC}'
    + 'html[data-theme="dark"] .pillars,html[data-theme="dark"] .pillars-in{background-color:#101B33}'
    + 'html[data-theme="dark"] .pillars a,html[data-theme="dark"] .pillars-in a{color:#E9EEF7}'
    + 'html[data-theme="dark"] .ld-file a,html[data-theme="dark"] .ld-file a *{color:#0B1220 !important;background-color:#FFD400 !important}'
    + 'html[data-theme="dark"] .stat b,html[data-theme="dark"] .stat strong,html[data-theme="dark"] .num{color:#F5F8FC !important}'
    + 'html[data-theme="dark"] .gloss dt,html[data-theme="dark"] .gloss dt *{color:#E9EEF7 !important}'
    + 'html[data-theme="dark"] .foot a,html[data-theme="dark"] .foot a *{color:#E9EEF7 !important}'
    + 'html[data-theme="dark"] .more,html[data-theme="dark"] .more *{color:#E9EEF7 !important}'
    + 'html[data-theme="dark"] .wa{background-color:#0B5F35 !important;color:#FFFFFF !important}'
    + 'html[data-theme="dark"] .tg{background-color:#12507A !important;color:#FFFFFF !important}'
    // التباين العالي: أسود/أبيض/أصفر فقط، بلا تدرجات ولا خلفيات صور.
    + 'html[data-hc="1"] *{background-color:#000 !important;background-image:none !important;color:#FFF !important;border-color:#FFF !important;box-shadow:none !important}'
    + 'html[data-hc="1"] a,html[data-hc="1"] a *{color:#FFD400 !important}'
    + 'html[data-hc="1"] button,html[data-hc="1"] .btn,html[data-hc="1"] .chip,html[data-hc="1"] .wa,html[data-hc="1"] .tg,html[data-hc="1"] .fav,html[data-hc="1"] .icon-btn,html[data-hc="1"] .a11y-toggle,html[data-hc="1"] .a11y-panel button{background-color:#FFD400 !important;color:#000 !important;border-color:#FFD400 !important}'
    + 'html[data-hc="1"] button *,html[data-hc="1"] .btn *,html[data-hc="1"] .chip *,html[data-hc="1"] .wa *,html[data-hc="1"] .tg *,html[data-hc="1"] .fav *{color:#000 !important}'
    // الابنه جوه زر ذهبي لازم تفضل شفافة: القاعدة العامة (html[data-hc="1"] *) بتدّيها خلفية سودا،
    // فكان النص الأسود بيقع على أسود في نفس الزر (١:١). الخلفية بترجع لخلفية الزر الذهبي.
    + 'html[data-hc="1"] button *,html[data-hc="1"] .btn *,html[data-hc="1"] .chip *,html[data-hc="1"] .wa *,html[data-hc="1"] .tg *,html[data-hc="1"] .fav *,html[data-hc="1"] .icon-btn *,html[data-hc="1"] .a11y-toggle *{background-color:transparent !important;background-image:none !important}'
    + 'html[data-hc="1"] input,html[data-hc="1"] select,html[data-hc="1"] textarea{background-color:#000 !important;color:#FFF !important;border-color:#FFF !important}'
    + 'html[data-hc="1"] input::placeholder,html[data-hc="1"] textarea::placeholder{color:#F2F2F2 !important;opacity:1 !important}'
    + 'html[data-hc="1"] .skip{background-color:#000 !important;color:#FFD400 !important;border:1px solid #FFD400 !important}'
    + 'html[data-hc="1"] img{background:transparent !important}'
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
      box.removeAttribute('data-hide');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    });

    // (١ يناير ٢٠٢٧، main) يختفي مع النزول ويرجع مع الطلوع، ويفضل ظاهر عند أول
    // الصفحة. لو اللوحة مفتوحة ما بيختفيش أبدًا.
    var lastY = window.pageYOffset || 0, ticking = false;
    function onScroll() {
      if (ticking) return; ticking = true;
      requestAnimationFrame(function () {
        var y = window.pageYOffset || 0, d = y - lastY;
        if (!panel.hasAttribute('hidden')) { box.removeAttribute('data-hide'); }
        else if (y < 80) { box.removeAttribute('data-hide'); }
        else if (d > 6) { box.setAttribute('data-hide', '1'); }
        else if (d < -6) { box.removeAttribute('data-hide'); }
        lastY = y; ticking = false;
      });
    }
    window.addEventListener('scroll', onScroll, { passive: true });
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

/* نص داكن على أي زر خلفيته تدرّج ذهبي في الوضع الليلي.
   قاعدة عامة: بنقيس لون الخلفية الفعلي (background-image أو background-color) على البكسل
   ولو الخلفية فاتحة بنحط النص #0B1220، ولو الخلفية غامقة بنشيل اللون عشان قواعد الليلي تشتغل. */
(function () {
  var DARK = '#0B1220';
  function lum(rgb) {
    var a = rgb.map(function (v) { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); });
    return 0.2126 * a[0] + 0.7152 * a[1] + 0.0722 * a[2];
  }
  function stops(bgImage) {
    var m = bgImage.match(/rgba?\([^)]+\)/g) || [], out = [];
    m.forEach(function (s) {
      var n = s.replace(/[^0-9.,]/g, '').split(',').map(parseFloat);
      if (n.length < 3) return;
      var alpha = n.length > 3 ? n[3] : 1;
      if (alpha < 0.3) return;
      out.push([n[0], n[1], n[2]]);
    });
    return out;
  }
  function isLightBg(el) {
    var s = getComputedStyle(el), bi = s.backgroundImage || '', bc = s.backgroundColor || '';
    var pts = [];
    if (bi && bi.indexOf('gradient') > -1) pts = stops(bi);
    var m = bc.match(/rgba?\([^)]+\)/);
    if (m) {
      var n = m[0].replace(/[^0-9.,]/g, '').split(',').map(parseFloat);
      if (n.length > 3 && n[3] < 0.3) { /* شفاف: نتجاهله */ } else if (n.length >= 3) pts.push([n[0], n[1], n[2]]);
    }
    if (!pts.length) return null;
    var sum = 0;
    pts.forEach(function (p) { sum += lum(p); });
    return (sum / pts.length) > 0.45;
  }
  function run() {
    var dark = document.documentElement.getAttribute('data-theme') === 'dark' ||
      document.documentElement.getAttribute('data-hc') === '1';
    var els = document.querySelectorAll('.btn, .btn-primary, .btn-gold, button, a.btn, .copy, .pf-box button');
    for (var i = 0; i < els.length; i++) {
      var el = els[i];
      var light = dark ? isLightBg(el) : null;
      // أي حالة غير مؤكدة (شفاف، لسه الستايلات ماستقرّتش، ثيم فاتح) بنشيل اللون المضمّن
      // عشان قواعد الصفحة والثيم تشتغل، ومايفضلش لون داكن عالق على خلفية غامقة.
      if (light === true) { el.style.setProperty('color', DARK, 'important'); }
      else { el.style.removeProperty('color'); }
    }
  }
  function schedule() {
    if (window.requestAnimationFrame) {
      requestAnimationFrame(function () { requestAnimationFrame(run); });
    } else { setTimeout(run, 16); }
    // الستايلات (وأي حقن من a11y نفسها) بتستقر بعد أول فريم، فبنعيد التقييم كام مرة
    // بدل ما نسيب لون مضمّن اتحسب على خلفية قديمة.
    setTimeout(run, 60); setTimeout(run, 250); setTimeout(run, 800);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', schedule);
  else schedule();
  new MutationObserver(schedule).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme', 'data-hc'] });
  window.addEventListener('load', schedule);
  document.addEventListener('click', function () { setTimeout(run, 120); }, true);
})();
