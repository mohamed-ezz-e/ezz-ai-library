import { SITE } from './structure.mjs';

export const esc = (s) => String(s == null ? '' : s)
  .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

export const FREE_LABEL = {
  free: { ar: 'مجاني', en: 'Free', cls: 'ok' },
  limited: { ar: 'مجاني محدود', en: 'Limited free', cls: 'warn' },
  paid: { ar: 'مدفوع', en: 'Paid', cls: 'bad' },
};

export const REG_LABEL = {
  none: { ar: 'بدون تسجيل', en: 'No sign-up' },
  optional: { ar: 'تسجيل اختياري', en: 'Sign-up optional' },
  required: { ar: 'يحتاج تسجيلًا مجانيًا', en: 'Free sign-up needed' },
};

const NAV1 = [
  ['index.html', 'الرئيسية', 'Home'],
  ['kg/', 'الحضانة', 'KG'],
  ['primary/', 'الابتدائي', 'Primary'],
  ['prep/', 'الإعدادي', 'Preparatory'],
  ['secondary/', 'الثانوي', 'Secondary'],
  ['curricula/', 'أنواع المدارس', 'Curricula'],
];
const NAV2 = [
  ['platforms/', 'المنصات المجانية', 'Free platforms'],
  ['library/', 'المكتبات', 'Libraries'],
  ['teachers/', 'المعلمون', 'Teachers'],
  ['parents/', 'أولياء الأمور', 'Parents'],
  ['ai/', 'الذكاء الاصطناعي', 'AI'],
  ['search/', 'البحث', 'Search'],
  ['quality/', 'قواعد الجودة', 'Quality'],
];

export function href(path, depth) {
  if (/^https?:/.test(path)) return path;
  return (depth ? '../' : '') + path;
}

export function shell(o) {
  const d = o.depth || 0;
  const p = '../'.repeat(d + 1);
  const nav = (items) => items.map(([h, ar, en]) =>
    `<a href="${href(h, d)}"${(o.page === h || (h === 'index.html' && !o.page)) ? ' aria-current="page"' : ''} data-en="${esc(en)}">${esc(ar)}</a>`).join('');
  const crumb = (o.crumb || []).map((c, i) =>
    i === (o.crumb.length - 1)
      ? `<span aria-current="page">${esc(c.ar)}</span>`
      : `<a href="${href(c.href, d)}">${esc(c.ar)}</a><span aria-hidden="true"> / </span>`).join('');

  return `<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(o.title)}</title>
<meta name="description" content="${esc(o.desc)}">
${o.noindex ? '<meta name="robots" content="noindex,nofollow">' : ''}
<meta name="theme-color" content="#0A1A33">
<meta property="og:title" content="${esc(o.title)}">
<meta property="og:description" content="${esc(o.desc)}">
<meta property="og:type" content="website">
<link rel="icon" href="${p}logo.svg" type="image/svg+xml">
<link rel="stylesheet" href="${p}fonts.css">
<link rel="stylesheet" href="${p}edu/assets/edu.css">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://abacus.jasoncameron.dev; style-src 'self' 'unsafe-inline'; font-src 'self' data:; img-src 'self' data: https:; connect-src 'self' https://abacus.jasoncameron.dev https://api.quran.com https://dspace.id.com.eg https://cdn.jsdelivr.net; worker-src 'self' blob:; frame-src 'self'; base-uri 'self'; form-action 'self'; object-src 'none'">
</head>
<body data-page="${esc(o.page || '')}"${o.attrs || ''}>
<a class="skip" href="#main" data-en="Skip to content">تخطي إلى المحتوى</a>
<header class="hdr">
  <div class="wrap hdr-in">
    <a class="brand" href="${p}edu/index.html" aria-label="مكتبة عز التعليمية الذكية">
      <img src="${p}logo.svg" alt="" width="40" height="40">
      <span class="brand-t"><strong>مكتبة عز <span>التعليمية</span></strong><small data-en="Smart Educational Library">مكتبة تعليمية ذكية</small></span>
    </a>
    <button class="icon-btn menu-btn" id="menuBtn" type="button" aria-label="القائمة" aria-expanded="false">☰</button>
    <button class="icon-btn lang-btn" id="langBtn" type="button" aria-label="Switch language">EN</button>
  </div>
  <nav class="nav nav-a" id="navA" aria-label="مراحل التعليم">${nav(NAV1)}</nav>
  <nav class="nav nav-b" id="navB" aria-label="أقسام المكتبة">${nav(NAV2)}</nav>
</header>
<main id="main">
${crumb ? `<div class="wrap crumb">${crumb}</div>` : ''}
${o.body}
</main>
<footer class="ftr">
  <div class="wrap ftr-in">
    <div>
      <p class="ftr-brand">${esc(SITE.ar)} · ${esc(SITE.en)}</p>
      <p class="ftr-slogan">${esc(SITE.sloganAr)}</p>
    </div>
    <ul class="ftr-links">
      <li><a href="${p}edu/quality/index.html" data-en="Quality & method">قواعد الجودة والمنهجية</a></li>
      <li><a href="${p}edu/search/index.html" data-en="Search">البحث</a></li>
      <li><a href="${SITE.mainSite}" data-en="Main library">المكتبة الأم</a></li>
    </ul>
    <p class="ftr-note">لا نجمع أي بيانات شخصية، ولا نطلب من الأطفال بيانات، ولا نستضيف كتبًا محمية بحقوق نشر. كل رابط هنا فُتح وتحقّق منه في تاريخ مذكور معه.</p>
  </div>
</footer>
<script src="${p}edu/assets/edu.js" defer></script>
</body>
</html>`;
}


export function mCount(n) {
  if (n === 0) return 'لا يوجد مصدر';
  if (n === 1) return 'مصدر واحد';
  if (n === 2) return 'مصدران';
  if (n <= 10) return `${n} مصادر`;
  return `${n} مصدرًا`;
}
export function mCountOk(n) {
  if (n === 1) return 'مصدر واحد موثق';
  if (n === 2) return 'مصدران موثقان';
  if (n <= 10) return `${n} مصادر موثقة`;
  return `${n} مصدرًا موثقًا`;
}

export function card(r, depth) {
  const f = FREE_LABEL[r.free] || FREE_LABEL.free;
  const reg = REG_LABEL[r.reg] || REG_LABEL.none;
  return `<article class="rcard" data-free="${r.free}" data-grp="${r.grp}" data-lang="${r.lang}">
  <div class="rcard-top">
    <span class="badge ${f.cls}" data-en="${f.en}">${f.ar}</span>
    <span class="badge ghost">${r.lang === 'ar' ? 'عربي' : 'إنجليزي'}</span>
  </div>
  <h3><a href="${esc(r.url)}" target="_blank" rel="noopener noreferrer">${esc(r.ar)}</a></h3>
  <p class="rcard-en">${esc(r.en)}</p>
  <p class="rcard-desc">${esc(r.desc)}</p>
  ${r.note ? `<p class="rcard-note">${esc(r.note)}</p>` : ''}
  <div class="rcard-meta">
    <span>${esc(reg.ar)}</span>
    <span class="dot">·</span>
    <span>آخر تحقق: ${esc(SITE.verified)}</span>
  </div>
  <a class="btn-open" href="${esc(r.url)}" target="_blank" rel="noopener noreferrer">افتح المصدر ↗</a>
</article>`;
}

export function emptyPanel(title, lines, depth) {
  return `<div class="empty">
  <h3>${esc(title)}</h3>
  <ul>${lines.map((l) => `<li>${esc(l)}</li>`).join('')}</ul>
  <p class="empty-cta">هذا القسم مبني وجاهز، وينقصه محتوى موثّق. <a href="${href('quality/index.html', depth)}">اقرأ لماذا وكيف يُضاف</a>.</p>
</div>`;
}
