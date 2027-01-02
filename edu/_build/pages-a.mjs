import { SITE, STAGES, GRADES, SUBJECTS, CURRICULA, LIBRARIES, CONTENT_TYPES } from './structure.mjs';
import { esc, shell, card, href, emptyPanel, mCount, mCountOk } from './html.mjs';

const ICONS = {
  blocks: '<path d="M4 9h7V4H4v5Zm9 0h7V4h-7v5ZM4 20h7v-5H4v5Zm9 0h7v-5h-7v5Z"/>',
  pencil: '<path d="M4 20h4l10-10-4-4L4 16v4Zm12.5-14.5 2 2"/>',
  flask: '<path d="M9 3h6M10 3v6l-5 9a2 2 0 0 0 2 3h10a2 2 0 0 0 2-3l-5-9V3"/>',
  cap: '<path d="M3 9l9-4 9 4-9 4-9-4Zm4 6v4c0 1 2.5 2.5 5 2.5s5-1.5 5-2.5v-4"/>',
  globe: '<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c2.5 3 2.5 14 0 17M12 3.5c-2.5 3-2.5 14 0 17"/>',
  board: '<path d="M3 4h18v12H3zM8 20l4-4 4 4"/>',
  home: '<path d="M4 11 12 4l8 7v9H4v-9Z"/><path d="M9 20v-6h6v6"/>',
};

export function icon(name, size = 26) {
  return `<svg viewBox="0 0 24 24" width="${size}" height="${size}" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round">${ICONS[name] || ICONS.blocks}</svg>`;
}

export function landing(ctx) {
  const stats = `<div class="stats">
    <div class="stat"><b>${ctx.resources.length}</b><span>مصدرًا موثقًا</span></div>
    <div class="stat"><b>${ctx.gradeCount}</b><span>صفًا دراسيًا</span></div>
    <div class="stat"><b>${CURRICULA.length}</b><span>نظامًا تعليميًا</span></div>
    <div class="stat"><b>${ctx.pageCount}</b><span>صفحة مبنية</span></div>
  </div>`;

  const libs = LIBRARIES.map((l) => `<a class="scard" href="${l.href}index.html">
    <span class="ico">${icon(l.icon)}</span>
    <h3>${esc(l.ar)}</h3>
    <p>${esc(l.desc)}</p>
    <span class="cnt" data-en="${esc(l.en)}">${esc(l.en)}</span>
  </a>`).join('');

  const sel = `<form class="selector" id="selector" action="search/index.html" method="get">
    <h2>اختر ما تريد أن تصل إليه</h2>
    <p class="sel-sub">حدد النوع والنظام والصف والمادة ونوع المحتوى، وسنعرض لك ما لدينا فعلًا في هذا التقاطع.</p>
    <div class="sel-grid">
      <label>نوع المدرسة
        <select name="school" id="selSchool">
          <option value="">كل الأنواع</option>
          <option value="gov-ar">حكومي عربي</option>
          <option value="official-lang">مدارس اللغات الرسمية</option>
          <option value="official-distinguished">رسمي متميز للغات</option>
          <option value="private-ar">خاص عربي</option>
          <option value="private-en">خاص إنجليزي</option>
          <option value="private-fr">خاص فرنسي / لغات أخرى</option>
          <option value="intl-british">دولي بريطاني</option>
          <option value="intl-american">دولي أمريكي</option>
          <option value="intl-ib">بكالوريا دولية IB</option>
          <option value="intl-french">دولي فرنسي</option>
          <option value="intl-german">دولي ألماني</option>
          <option value="intl-other">مناهج دولية أخرى</option>
        </select>
      </label>
      <label>الصف
        <select name="grade" id="selGrade"><option value="">كل الصفوف</option>${STAGES.map((st) => `<optgroup label="${esc(st.ar)}">${ctx.grades.filter((g) => g.stage === st.id).map((g) => `<option value="${g.id}">${esc(g.ar)}</option>`).join("")}</optgroup>`).join("")}</select>
      </label>
      <label>الفصل الدراسي
        <select name="term"><option value="">الترمان</option><option value="1">الفصل الأول</option><option value="2">الفصل الثاني</option></select>
      </label>
      <label>المادة
        <select name="subject" id="selSubject"><option value="">كل المواد</option>${STAGES.map((st) => `<optgroup label="${esc(st.ar)}">${SUBJECTS[st.id].map((x) => `<option value="${x.id}">${esc(x.ar)}</option>`).join("")}</optgroup>`).join("")}</select>
      </label>
      <label>نوع المحتوى
        <select name="type">
          <option value="">كل الأنواع</option>
          ${CONTENT_TYPES.map((t) => `<option value="${t.id}">${esc(t.ar)}</option>`).join('')}
        </select>
      </label>
      <button type="submit" class="btn-primary">اعرض الموارد</button>
    </div>
  </form>`;

  const featured = ctx.resources.slice(0, 6).map((r) => card(r, 0)).join('');

  const body = `
<section class="hero">
  <div class="wrap hero-in">
    <span class="kicker">قسم تعليمي داخل مكتبة عز · مجاني</span>
    <h1>مكتبة عز <span>التعليمية</span> الذكية</h1>
    <p class="tagline">${esc(SITE.taglineAr)}</p>
    <p class="sub">بيئة رقمية مجانية للطالب وولي الأمر والمعلم: مناهج وكتب وشرح وملخصات وفيديوهات وامتحانات ووسائل تعليمية لكل مراحل التعليم في مصر — مع تصريح واضح بما هو موثق وما ينقصه المحتوى.</p>
    <form class="searchbox" action="search/index.html" method="get" role="search">
      <input type="search" name="q" placeholder="ابحث بمادة أو صف أو منهج أو عنوان درس أو نوع محتوى…" aria-label="بحث">
      <button type="submit">ابحث</button>
    </form>
    ${stats}
    <p class="hero-slogan">${esc(SITE.sloganAr)}</p>
  </div>
</section>

<section class="block">
  <div class="wrap">
    <div class="sec-head"><div><h2>المكتبات السبع</h2><p>كل مكتبة صفحة مستقلة بتصنيفاتها الفرعية، وتحت كل مرحلة صفحات للصفوف والمواد.</p></div></div>
    <div class="grid-sections">${libs}</div>
  </div>
</section>

<section class="block alt">
  <div class="wrap">${sel}</div>
</section>

<section class="block">
  <div class="wrap">
    <div class="sec-head"><div><h2>المسارات التعليمية</h2><p>مسارات كاملة خطوة بخطوة، بمصادر مجانية متحقق منها لكل خطوة.</p></div>
      <a class="more" href="paths/index.html">كل المسارات</a></div>
    <div class="grid-cards">
      <article class="rcard">
        <div class="rcard-top"><span class="badge ok">مسار</span><span class="badge ghost">عربي وإنجليزي</span></div>
        <h3><a href="paths/ai-engineer.html">مسار مهندس الذكاء الاصطناعي</a></h3>
        <p class="rcard-desc">١١ مرحلة من أساسيات البرمجة إلى نشر وكيل يعمل، بمصادر مجانية فُتحت وتحقّق منها. يبدأ من الصفر ولا يفترض خبرة سابقة.</p>
        <div class="rcard-meta"><span>٢٩ مصدرًا</span><span class="dot">·</span><span>آخر تحقق: <span dir="ltr">2026-12-23</span></span></div>
        <a class="btn-open" href="paths/ai-engineer.html">افتح المسار ←</a>
      </article>
    </div>
  </div>
</section>

<section class="block">
  <div class="wrap">
    <div class="sec-head"><div><h2>منصات ومصادر موثقة</h2><p>كل رابط هنا فُتح فعليًا وتحقّقنا من وجوده ومن كونه مجانيًا أو ذا طبقة مجانية واضحة.</p></div>
      <a class="more" href="platforms/index.html">دليل المنصات كاملًا</a></div>
    <div class="grid-cards">${featured}</div>
  </div>
</section>

<section class="block alt">
  <div class="wrap">
    <div class="sec-head"><div><h2>ما الذي ينقص هذا القسم؟</h2><p>نقولها بوضوح بدلًا من ملء الصفحات بمحتوى غير موجود.</p></div></div>
    ${emptyPanel('الحالة الحقيقية للمحتوى الآن', ctx.gaps, 0)}
  </div>
</section>`;

  return shell({
    title: `${SITE.ar} — ${SITE.taglineAr}`,
    desc: 'قسم تعليمي مجاني داخل مكتبة عز: الحضانة والابتدائي والإعدادي والثانوي، أنواع المدارس والمناهج الدولية، منصات مجانية موثقة، مكتبات كتب وملخصات وامتحانات ووسائل تعليمية، وأقسام للمعلمين وأولياء الأمور.',
    page: '', body,
  });
}

export function stagePage(ctx, st) {
  const grades = GRADES[st.id];
  const subs = SUBJECTS[st.id];
  const list = ctx.resources.filter((r) => r.stages.includes(st.id));
  const gradeCards = grades.map((g) => `<a class="gcard" href="${g.id}.html">
      <span class="gcard-id">${esc(g.en)}</span>
      <strong data-en="${esc(g.en)}">${esc(g.ar)}</strong>
      <span class="gcard-sub" data-en="${subs.length} subjects · separate page">${subs.length} مادة · صفحة مستقلة</span>
    </a>`).join('');

  const body = `
<section class="page-head">
  <div class="wrap">
    <h1 data-en="${esc(st.en)}">${esc(st.ar)}</h1>
    <p>${esc(st.desc)}</p>
  </div>
</section>
<section class="block">
  <div class="wrap">
    <div class="sec-head"><div><h2>الصفوف</h2><p>كل صف صفحة مستقلة، وداخلها صفحة لكل مادة.</p></div></div>
    <div class="grid-grades">${gradeCards}</div>
  </div>
</section>
<section class="block alt">
  <div class="wrap">
    <div class="sec-head"><div><h2>مصادر موثقة تخدم هذه المرحلة</h2><p>${mCount(list.length)} فُتح وتحقّق منه. الترتيب ليس تقييمًا لجودة المحتوى التعليمي.</p></div></div>
    ${list.length ? `<div class="grid-cards">${list.map((r) => card(r, 1)).join('')}</div>` : emptyPanel('لا يوجد بعد مصدر موثق لهذه المرحلة', ['ستُضاف المصادر هنا بعد التحقق من كل رابط.'], 1)}
  </div>
</section>
<section class="block">
  <div class="wrap">
    <div class="sec-head"><div><h2>ما الذي تحتويه صفحة كل صف</h2></div></div>
    <div class="grid-types">${CONTENT_TYPES.map((t) => `<div class="tcard"><strong data-en="${esc(t.en)}">${esc(t.ar)}</strong><span>${esc(t.note)}</span></div>`).join('')}</div>
  </div>
</section>`;

  return shell({
    title: `${st.ar} — ${SITE.ar}`,
    desc: st.desc,
    page: `${st.id}/`, depth: 1,
    crumb: [{ ar: 'الرئيسية', href: 'index.html' }, { ar: st.ar }],
    body,
  });
}

export function gradePage(ctx, st, g) {
  const subs = SUBJECTS[st.id];
  const list = ctx.resources.filter((r) => r.stages.includes(st.id) && (!r.grades || r.grades.includes(g.id)) && (!r.subjects.length || r.subjects.some((s) => subs.some((x) => x.id === s))));
  const subCards = subs.map((s) => {
    const n = ctx.resources.filter((r) => r.stages.includes(st.id) && r.subjects.includes(s.id) && (!r.grades || r.grades.includes(g.id))).length;
    return `<a class="subcard" href="../subjects/${st.id}-${g.id}-${s.id}.html">
      <strong data-en="${esc(s.en)}">${esc(s.ar)}</strong>
      <span>${esc(s.en)}</span>
      <em${n ? ` data-en="${n} verified source${n > 1 ? 's' : ''}"` : ' data-en="Content pending"'}>${n ? mCountOk(n) : 'قيد التعبئة'}</em>
    </a>`;
  }).join('');

  const body = `
<section class="page-head">
  <div class="wrap">
    <h1 data-en="${esc(g.en)}">${esc(g.ar)}</h1>
    <p>صفحة مستقلة لهذا الصف: الكتب والمناهج، والشرح درسًا بدرس، والملخصات والمراجعة، والتدريبات والامتحانات، والوسائل التعليمية — كل نوع في مكانه.</p>
  </div>
</section>
<section class="block">
  <div class="wrap">
    <div class="sec-head"><div><h2>المواد</h2><p>لكل مادة صفحة مستقلة تحتوي أنواع المحتوى الاثني عشر.</p></div></div>
    <div class="grid-subs">${subCards}</div>
  </div>
</section>
<section class="block alt">
  <div class="wrap">
    <div class="sec-head"><div><h2>مصادر عامة تخدم هذا الصف</h2><p>${mCountOk(list.length)}. تظهر أيضًا داخل صفحات المواد التي تخدمها.</p></div></div>
    ${list.length ? `<div class="grid-cards">${list.slice(0, 9).map((r) => card(r, 1)).join('')}</div>` : emptyPanel('لا يوجد بعد مصدر موثق لهذا الصف', ['الصفحة مبنية، وتنتظر أول مصدر يُتحقق منه.'], 1)}
    ${list.length > 9 ? `<p class="more-line"><a class="more" href="../search/index.html?stage=${st.id}&grade=${g.id}">اعرض كل ما يخدم هذا الصف</a></p>` : ''}
  </div>
</section>`;

  return shell({
    title: `${g.ar} — ${st.ar} — ${SITE.ar}`,
    desc: `صفحة ${g.ar}: مواد وشرح وملخصات وتدريبات وامتحانات ووسائل تعليمية.`,
    page: `${st.id}/`, depth: 1,
    crumb: [{ ar: 'الرئيسية', href: 'index.html' }, { ar: st.ar, href: `${st.id}/index.html` }, { ar: g.ar }],
    body,
  });
}
