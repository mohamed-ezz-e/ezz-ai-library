import { SITE, PLATFORM_GROUPS, CONTENT_TYPES, STAGES } from './structure.mjs';
import { esc, shell, card, emptyPanel, FREE_LABEL, mCount, mCountOk } from './html.mjs';

export function platformsPage(ctx) {
  const groups = PLATFORM_GROUPS.map((g) => {
    const items = ctx.resources.filter((r) => r.grp === g.id);
    return `<section class="block${g.id === 'arabic' ? ' alt' : ''}" id="g-${g.id}">
      <div class="wrap">
        <div class="sec-head"><div><h2>${esc(g.ar)}</h2><p>${esc(g.en)} · ${mCount(items.length)}</p></div></div>
        ${items.length ? `<div class="grid-cards">${items.map((r) => card(r, 1)).join('')}</div>`
          : emptyPanel('لم نتحقق بعد من أي مصدر في هذه المجموعة', ['تُضاف المصادر بعد فتح كل رابط والتأكد من مجانيته.'], 1)}
      </div>
    </section>`;
  }).join('');

  const chips = PLATFORM_GROUPS.map((g) => `<a class="chip" href="#g-${g.id}">${esc(g.ar)}</a>`).join('');

  const body = `
<section class="page-head">
  <div class="wrap">
    <h1>دليل المنصات المجانية</h1>
    <p>مصادر مصرية وعربية ودولية، لا يدخل منها شيء قبل أن نفتحه ونتأكد أن فيه محتوى مجانيًا فعليًا يصلح للطلاب. حيث توجد طبقة مجانية محدودة نقولها، وحيث يحتاج تسجيل مجاني نقوله، وحيث المحتوى مدفوع لا نعرضه على أنه مجاني.</p>
    <div class="chips">${chips}</div>
  </div>
</section>
${groups}
<section class="block alt"><div class="wrap">
  <div class="sec-head"><div><h2>ما لم نتمكن من التحقق منه بعد</h2><p>نسمّيه بدلًا من أن نضع رابطًا لا نضمنه.</p></div></div>
  <ul class="prose-list">
    <li><strong>بنك المعرفة المصري</strong> — لم يُفتح الرابط من شبكتنا عند التحقق (تعذّر الوصول من خارج مصر). سيُراجع من داخل مصر قبل إضافته.</li>
    <li><strong>منصة نفهم</strong> — الموقع يردّ بخطأ اتصال من المصدر وقت التحقق. لن يُضاف حتى يعمل.</li>
    <li><strong>مواقع أخرى</strong> جرّبناها ولم تُفتح: منصة سكول عربيا، البوابة الوطنية للتعليم السعودية. لن تُضاف بلا تحقق.</li>
    <li><strong>الكتب المدرسية الرسمية المصرية (PDF)</strong> — لم نجد صفحة رسمية ثابتة تُنشر فيها. هذا أهم نقص في القسم، وهو أولوية المرحلة التالية.</li>
  </ul>
</div></section>`;

  return shell({
    title: `دليل المنصات المجانية — ${SITE.ar}`,
    desc: 'منصات تعليمية مجانية موثقة: مصرية وعربية ودولية، مفتوحة المصادر، رياضيات وعلوم وبرمجة واختبارات ومكتبات رقمية.',
    page: 'platforms/', depth: 1,
    crumb: [{ ar: 'الرئيسية', href: 'index.html' }, { ar: 'دليل المنصات المجانية' }],
    body,
  });
}

const LIB_TYPES = {
  'official-books': { ar: 'الكتب المدرسية الرسمية', en: 'Official textbooks', types: ['book'], grp: 'egypt',
    desc: 'كتب وزارة التربية والتعليم المصرية للفصل الدراسي الأول 2026/2027، على خادم الوزارة الرسمي. كل بطاقة تفتح ملف PDF كامل راجعنا غلافه.' },
  books: { ar: 'مكتبة الكتب والملخصات', en: 'Books & summaries', types: ['book', 'ebook', 'summary', 'notes'],
    desc: 'كتب رسمية ومفتوحة، وملخصات ومراجعات. الكتب المحمية لا تُستضاف هنا، ويُربط بها إلى مصدرها الرسمي فقط.' },
  videos: { ar: 'مكتبة الفيديوهات والشرح', en: 'Videos & explanation', types: ['video', 'explain'],
    desc: 'قنوات ومنصات فيديو مجانية، وشرح مرتب على الوحدات والدروس.' },
  exams: { ar: 'بنك التدريبات والامتحانات', en: 'Drills & exams bank', types: ['exam', 'drill', 'answers'],
    desc: 'تدريبات وامتحانات ونماذج إجابات. الامتحانات السابقة تُضاف فقط إذا كان إعادة نشرها مسموحًا.' },
  aids: { ar: 'مكتبة الوسائل التعليمية', en: 'Teaching aids library', types: ['aids', 'game'],
    desc: 'أوراق عمل وبطاقات وألعاب ومحاكاة ووسائل للفصل والبيت.' },
};

export function libraryHub(ctx) {
  const cards = Object.entries(LIB_TYPES).map(([id, v]) => {
    const n = ctx.resources.filter((r) => r.types.some((t) => v.types.includes(t)) && (!v.grp || r.grp === v.grp)).length;
    return `<a class="scard" href="${id}.html">
      <h3>${esc(v.ar)}</h3><p>${esc(v.desc)}</p>
      <span class="cnt">${mCountOk(n)}</span></a>`;
  }).join('');

  const body = `
<section class="page-head"><div class="wrap">
  <h1>المكتبات</h1>
  <p>المحتوى نفسه مرتبًا بنوعه بدلًا من الصف: كتب وملخصات، فيديوهات وشرح، تدريبات وامتحانات، وسائل تعليمية.</p>
</div></section>
<section class="block"><div class="wrap"><div class="grid-sections">${cards}</div></div></section>`;

  return shell({
    title: `المكتبات — ${SITE.ar}`,
    desc: 'مكتبة الكتب والملخصات، ومكتبة الفيديوهات والشرح، وبنك التدريبات والامتحانات، ومكتبة الوسائل التعليمية.',
    page: 'library/', depth: 1,
    crumb: [{ ar: 'الرئيسية', href: 'index.html' }, { ar: 'المكتبات' }],
    body,
  });
}

export function libraryPage(ctx, id) {
  const v = LIB_TYPES[id];
  const items = ctx.resources.filter((r) => r.types.some((t) => v.types.includes(t)) && (!v.grp || r.grp === v.grp));
  const body = `
<section class="page-head"><div class="wrap">
  <h1 data-en="${esc(v.en)}">${esc(v.ar)}</h1>
  <p>${esc(v.desc)}</p>
</div></section>
<section class="block"><div class="wrap">
  <div class="sec-head"><div><h2>المصادر</h2><p>${mCountOk(items.length)} في هذه المكتبة.</p></div>
    <div class="filters" data-filter="free">
      <button class="chip on" data-v="">الكل</button>
      <button class="chip" data-v="free">مجاني بالكامل</button>
      <button class="chip" data-v="limited">مجاني محدود</button>
    </div></div>
  ${items.length ? `<div class="grid-cards" id="cards">${items.map((r) => card(r, 1)).join('')}</div>` : emptyPanel('المكتبة جاهزة وتنتظر أول مصدر', [], 1)}
  <p class="prose" style="margin-top:1.4rem">ملاحظة على الحقوق: لا نستضيف كتبًا أو مذكرات أو فيديوهات محمية. كل بطاقة هنا تفتح المصدر الأصلي عند صاحبه.</p>
</div></section>`;

  return shell({
    title: `${v.ar} — ${SITE.ar}`, desc: v.desc,
    page: 'library/', depth: 1,
    crumb: [{ ar: 'الرئيسية', href: 'index.html' }, { ar: 'المكتبات', href: 'library/index.html' }, { ar: v.ar }],
    body,
  });
}

export function searchPage(ctx) {
  const idx = ctx.resources.map((r) => ({
    i: r.id, a: r.ar, e: r.en, u: r.url, s: r.stages, b: r.subjects, c: r.curric,
    t: r.types, f: r.free, l: r.lang, g: r.grp, d: r.desc, n: r.note || '', rg: r.reg,
  }));
  const gradeOpts = STAGES.map((st) => `<optgroup label="${esc(st.ar)}">${ctx.grades.filter((g) => g.stage === st.id).map((g) => `<option value="${g.id}">${esc(g.ar)}</option>`).join('')}</optgroup>`).join('');
  const subjOpts = STAGES.map((st) => `<optgroup label="${esc(st.ar)}">${ctx.subjects[st.id].map((s) => `<option value="${s.id}">${esc(s.ar)}</option>`).join('')}</optgroup>`).join('');

  const body = `
<section class="page-head"><div class="wrap">
  <h1>البحث في القسم التعليمي</h1>
  <p>بحث بالعربية والإنجليزية في الاسم والوصف والمنهج والمادة والصف ونوع المحتوى، مع ترتيب وفلترة.</p>
</div></section>
<section class="block"><div class="wrap">
  <form class="searchform" id="searchForm" role="search">
    <input type="search" name="q" id="q" placeholder="اكتب مادة أو صفًا أو منهجًا أو عنوان درس أو اسم منصة…" aria-label="كلمة البحث">
    <button type="submit" class="btn-primary">ابحث</button>
  </form>
  <div class="search-filters">
    <label>المرحلة<select id="fStage"><option value="">الكل</option>${STAGES.map((s) => `<option value="${s.id}">${esc(s.ar)}</option>`).join('')}</select></label>
    <label>الصف<select id="fGrade"><option value="">الكل</option>${gradeOpts}</select></label>
    <label>المنهج<select id="fCur"><option value="">الكل</option>${ctx.curricula.map((c) => `<option value="${c.id}">${esc(c.ar)}</option>`).join('')}</select></label>
    <label>المادة<select id="fSubject"><option value="">الكل</option>${subjOpts}</select></label>
    <label>نوع المحتوى<select id="fType"><option value="">الكل</option>${CONTENT_TYPES.map((t) => `<option value="${t.id}">${esc(t.ar)}</option>`).join('')}</select></label>
    <label>المجانية<select id="fFree"><option value="">الكل</option><option value="free">مجاني بالكامل</option><option value="limited">مجاني محدود</option></select></label>
    <label>اللغة<select id="fLang"><option value="">الكل</option><option value="ar">عربي</option><option value="en">إنجليزي</option></select></label>
    <label>الترتيب<select id="fSort"><option value="rel">الأقرب للبحث</option><option value="stage">المرحلة</option><option value="free">المجانية أولًا</option><option value="name">الاسم</option></select></label>
  </div>
  <p class="result-count" id="count" aria-live="polite"></p>
  <div class="grid-cards" id="results"></div>
  <div class="empty" id="noRes" hidden><h3>لا نتيجة مطابقة</h3><p>جرّب كلمة أقصر أو أزل بعض الفلاتر. القسم ينمو تدريجيًا، وليس كل تقاطع بين صف ومادة ونوع محتوى مملوءًا بعد.</p></div>
</div></section>
<script type="application/json" id="idx">${JSON.stringify(idx)}</script>`;

  return shell({
    title: `البحث — ${SITE.ar}`,
    desc: 'بحث شامل في المصادر التعليمية الموثقة بالمادة والصف والمنهج ونوع المحتوى واللغة والمجانية.',
    page: 'search/', depth: 1,
    crumb: [{ ar: 'الرئيسية', href: 'index.html' }, { ar: 'البحث' }],
    body,
  });
}
