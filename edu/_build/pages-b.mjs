import { SITE, STAGES, GRADES, SUBJECTS, CURRICULA, CONTENT_TYPES } from './structure.mjs';
import { UNITS } from './units.mjs';
import { esc, shell, card, href, emptyPanel, mCount, mCountOk } from './html.mjs';
import { icon } from './pages-a.mjs';

export function subjectPage(ctx, st, g, s) {
  const mine = ctx.resources.filter((r) => r.stages.includes(st.id) && r.subjects.includes(s.id) && (!r.grades || r.grades.includes(g.id)));
  const rows = CONTENT_TYPES.map((t) => {
    const hits = mine.filter((r) => r.types.includes(t.id));
    return `<div class="trow${hits.length ? '' : ' is-empty'}">
      <div class="trow-h"><strong data-en="${esc(t.en)}">${esc(t.ar)}</strong><span class="trow-en">${esc(t.en)}</span>
        <em class="trow-state" data-en="${hits.length ? hits.length + ' source' + (hits.length > 1 ? 's' : '') : 'Content pending'}">${hits.length ? mCount(hits.length) : 'قيد التعبئة'}</em></div>
      <p class="trow-note">${esc(t.note)}</p>
      ${hits.length ? `<ul class="trow-list">${hits.map((r) => `<li><a href="${esc(r.url)}" target="_blank" rel="noopener noreferrer">${esc(r.ar)}</a> <span class="tiny">(${r.free === 'free' ? 'مجاني' : 'مجاني محدود'})</span></li>`).join('')}</ul>` : ''}
    </div>`;
  }).join('');

  const key = (cur) => `${cur}|${st.id}|${g.id}|${s.id}|1`;
  const unitBlocks = CURRICULA.filter((c) => ['gov-ar', 'official-lang', 'official-distinguished', 'private-ar', 'private-en', 'private-fr', 'intl-british', 'intl-american', 'intl-ib', 'intl-french', 'intl-german'].includes(c.id)).slice(0, 1).map((c) => {
    const raw = UNITS[key(c.id)];
    const units = raw ? (raw.items || raw) : [];
    const unitWord = raw && raw.label ? raw.label : 'وحدة';
    if (!units.length) {
      return `<div class="units">
        <div class="units-head"><h2 data-en="${unitWord === 'فصل' ? 'Chapters' : 'Units and lessons'} — ${esc(s.en)}, ${esc(c.en)}">${unitWord === 'فصل' ? 'الفصول' : 'الوحدات والدروس'} — ${esc(s.ar)} · ${esc(c.ar)}</h2><span class="units-state" data-en="Content pending">قيد التعبئة</span></div>
        <p class="units-note">لم نستخرج فهرس هذا الكتاب بعد. الوحدات تُنقل من فهرس الكتاب نفسه، ولن نضع أسماء وحدات من عندنا.</p>
      </div>`;
    }
    return `<div class="units">
      <div class="units-head"><h2 data-en="${unitWord === 'فصل' ? 'Chapters' : 'Units and lessons'} — ${esc(s.en)}, ${esc(c.en)}">${unitWord === 'فصل' ? 'الفصول' : 'الوحدات والدروس'} — ${esc(s.ar)} · ${esc(c.ar)}</h2><span class="units-state ok" data-en="${units.length} ${unitWord === 'فصل' ? 'chapters' : 'units'}">${units.length} ${unitWord}</span></div>
      ${units.map((u) => `<div class="unit">
        <h3>${esc(u.u)}</h3>
        ${u.lessons && u.lessons.length ? `<ol>${u.lessons.map((l) => `<li>${esc(l)}</li>`).join('')}</ol>` : ''}
      </div>`).join('')}
    </div>`;
  }).join('');

  const aiBlock = `<section class="ai-help" id="aiHelp" data-grade="${esc(g.ar)}" data-subject="${esc(s.ar)}" data-stage="${esc(st.ar)}">
    <h2 data-en="Ask Ezz Library AI">اسأل مكتبة عز AI</h2>
    <p class="ai-sub" data-en="Write your question about a lesson in this subject. We prepare a complete prompt with your grade, subject and curriculum, and you copy it into any free AI tool you use.">اكتب سؤالك عن درس في ${esc(s.ar)} — ${esc(g.ar)}. نجهّز لك سؤالًا كاملًا بالصف والمادة والمنهج، وتنسخه وتلصقه في أي أداة ذكاء اصطناعي مجانية تستخدمها.</p>
    <label class="ai-field"><span data-en="Lesson or topic">الدرس أو الموضوع</span><input id="aiTopic" placeholder="مثال: جمع الكسور، أو الوحدة الأولى درس ٢"></label>
    <label class="ai-field"><span data-en="Your question">سؤالك</span><textarea id="aiQ" rows="3" placeholder="مثال: اشرح لي الدرس بمثال من الحياة، ثم اعطني ثلاثة أسئلة أتحقق بها من فهمي."></textarea></label>
    <div class="ai-actions"><button class="btn-primary" type="button" id="aiCopy" data-en="Copy the prompt">انسخ السؤال</button><span class="ai-msg" id="aiMsg" aria-live="polite"></span></div>
    <p class="ai-note" data-en="This tool sends nothing to any server and stores nothing: copying happens inside your browser only. Do not write your name, school or phone number. AI is a helper for understanding, not a replacement for studying or for the teacher.">هذه الأداة لا ترسل شيئًا إلى أي خادم ولا تحفظ سؤالك: النسخ يتم داخل متصفحك فقط. لا تكتب اسمك أو اسم مدرستك أو رقمك. والذكاء الاصطناعي مساعد للفهم، وليس بديلًا عن المذاكرة أو عن المعلم.</p>
  </section>`;

  const sibs = SUBJECTS[st.id].map((x) => `<a class="chip${x.id === s.id ? ' on' : ''}" href="${st.id}-${g.id}-${x.id}.html" data-en="${esc(x.en)}">${esc(x.ar)}</a>`).join('');

  const body = `
<section class="page-head">
  <div class="wrap">
    <h1 data-en="${esc(s.en)} — ${esc(g.en)}">${esc(s.ar)} — ${esc(g.ar)}</h1>
    <p>أنواع المحتوى الاثنا عشر لهذه المادة في هذا الصف. كل صف يقول بصراحة: هل يوجد مصدر موثق أم لا.</p>
    <div class="chips">${sibs}</div>
  </div>
</section>
<section class="block">
  <div class="wrap">
    ${unitBlocks}
    <div class="sec-head"><div><h2 data-en="Content types">أنواع المحتوى</h2><p>لكل وحدة ولكل درس، وما هو متاح منها الآن.</p></div></div>
    <div class="trows">${rows}</div>
  </div>
</section>
<section class="block alt"><div class="wrap">${aiBlock}</div></section>
<section class="block alt">
  <div class="wrap">
    <div class="sec-head"><div><h2>مصادر هذه المادة</h2><p>${mCountOk(mine.length)} يخدم ${esc(s.ar)} في ${esc(st.ar)}.</p></div></div>
    ${mine.length ? `<div class="grid-cards">${mine.map((r) => card(r, 1)).join('')}</div>`
      : emptyPanel('لا يوجد بعد مصدر موثق لهذه المادة في هذه المرحلة', [
        'المصادر العامة للمرحلة موجودة في صفحة الصف.',
        'الكتب المدرسية الرسمية لهذه المادة لم نتحقق من رابط رسمي لها بعد، ولن نضع رابطًا غير متحقق منه.',
      ], 1)}
  </div>
</section>`;

  return shell({
    title: `${s.ar} — ${g.ar} — ${SITE.ar}`,
    desc: `${s.ar} لـ${g.ar}: كتاب مدرسي وشرح وفيديو وملخصات وتدريبات وامتحانات ونماذج إجابات ووسائل تعليمية.`,
    page: `${st.id}/`, depth: 1,
    crumb: [
      { ar: 'الرئيسية', href: 'index.html' },
      { ar: st.ar, href: `${st.id}/index.html` },
      { ar: g.ar, href: `${st.id}/${g.id}.html` },
      { ar: s.ar },
    ],
    body,
  });
}

export function curriculaIndex(ctx) {
  const groups = [
    { id: 'egypt', ar: 'أنواع المدارس داخل مصر', en: 'School types in Egypt' },
    { id: 'intl', ar: 'المناهج الدولية', en: 'International curricula' },
  ];
  const section = (gr) => {
    const items = CURRICULA.filter((c) => c.group === gr.id).map((c) => {
      const n = ctx.resources.filter((r) => r.curric.includes(c.id)).length;
      return `<a class="ccard" href="${c.id}.html">
        <span class="ccard-flag">${c.group === 'intl' ? 'دولي' : 'مصري'}</span>
        <strong>${esc(c.ar)}</strong>
        <span class="ccard-en">${esc(c.en)}</span>
        <p>${esc(c.authority)}</p>
        <em>${n ? mCountOk(n) : 'قيد التعبئة'}</em>
      </a>`;
    }).join('');
    return `<div class="sec-head"><div><h2>${esc(gr.ar)}</h2><p>${esc(gr.en)}</p></div></div>
      <div class="grid-cur">${items}</div>`;
  };

  const body = `
<section class="page-head">
  <div class="wrap">
    <h1>أنواع المدارس والمناهج</h1>
    <p>المكتبة لا تفترض أن كل الطلاب في مدارس حكومية، ولا أن الكتب وترتيب الدروس واحد. اختر النظام التعليمي لتصل إلى صفحته: الجهة المانحة، والمراحل والصفوف والمواد، ولغة التدريس، والمصادر المتاحة، وتاريخ آخر تحديث.</p>
  </div>
</section>
<section class="block"><div class="wrap">${section(groups[0])}</div></section>
<section class="block alt"><div class="wrap">${section(groups[1])}</div></section>
<section class="block"><div class="wrap">
  <div class="sec-head"><div><h2>إضافة منهج جديد لاحقًا</h2></div></div>
  <p class="prose">كل منهج ملف بيانات واحد في <code>edu/data/edu.json</code> وصفحة تُبنى منه. إضافة منهج كندي أو سعودي أو إماراتي لاحقًا لا تحتاج تغييرًا في بنية الموقع: تُضاف البيانات، وتُبنى الصفحة، وتظهر في هذه القائمة تلقائيًا.</p>
</div></section>`;

  return shell({
    title: `أنواع المدارس والمناهج — ${SITE.ar}`,
    desc: 'حكومي عربي، مدارس لغات رسمية، رسمي متميز، خاص عربي وإنجليزي وفرنسي، ودولي بريطاني وأمريكي وIB وفرنسي وألماني.',
    page: 'curricula/', depth: 1,
    crumb: [{ ar: 'الرئيسية', href: 'index.html' }, { ar: 'أنواع المدارس والمناهج' }],
    body,
  });
}

export function curriculumPage(ctx, c) {
  const mine = ctx.resources.filter((r) => r.curric.includes(c.id));
  const stageNames = c.stages.split(',').map((id) => (STAGES.find((s) => s.id === id) || {}).ar).filter(Boolean);
  const row = (k, v) => `<div class="kv"><dt>${esc(k)}</dt><dd>${v}</dd></div>`;

  const body = `
<section class="page-head">
  <div class="wrap">
    <h1>${esc(c.ar)}</h1>
    <p>${esc(c.en)} · ${esc(c.country)}</p>
  </div>
</section>
<section class="block">
  <div class="wrap">
    <dl class="kv-list">
      ${row('الاسم', esc(c.ar))}
      ${row('الجهة المانحة', esc(c.authority))}
      ${row('البلد أو المرجع', esc(c.country))}
      ${row('المراحل', esc(stageNames.join(' · ')))}
      ${row('الصفوف', esc('لكل مرحلة صفحات صفوف مستقلة داخل هذا القسم'))}
      ${row('المواد', esc('تُحدد حسب المرحلة والصف؛ افتح صفحة الصف لعرض المواد'))}
      ${row('لغة التدريس', esc(c.lang))}
      ${row('آخر تحديث لهذه الصفحة', SITE.verified)}
    </dl>
    <div class="notice">
      <strong>تنبيه مهم:</strong> ${esc(c.note)}
    </div>
  </div>
</section>
<section class="block alt">
  <div class="wrap">
    <div class="sec-head"><div><h2>كتب ومصادر هذا النظام</h2><p>${mCountOk(mine.length)} مرتبطًا بهذا المنهج.</p></div></div>
    ${mine.length ? `<div class="grid-cards">${mine.map((r) => card(r, 1)).join('')}</div>`
      : emptyPanel('لا يوجد بعد مصدر موثق خاص بهذا النظام', [
        'الكتب الرسمية لهذا النظام تُشترى أو تُوزع من الجهة المانحة أو المدرسة، وليست منشورة مجانًا في الأغلب.',
        'لن نضع هنا نسخة غير مرخصة من أي كتاب.',
      ], 1)}
  </div>
</section>
<section class="block">
  <div class="wrap">
    <div class="sec-head"><div><h2>الشرح والتقييم والامتحانات</h2></div></div>
    <div class="grid-types">
      <div class="tcard"><strong>الشرح</strong><span>يُبنى على وحدات المنهج كما تعلنها المدرسة، لا على ترتيب منهج آخر.</span></div>
      <div class="tcard"><strong>التقييم</strong><span>نماذج التقييم الرسمية تُطلب من الجهة المانحة أو المدرسة.</span></div>
      <div class="tcard"><strong>الامتحانات</strong><span>أوراق سابقة تُضاف فقط إذا كان إعادة نشرها مسموحًا.</span></div>
    </div>
  </div>
</section>`;

  return shell({
    title: `${c.ar} — ${SITE.ar}`,
    desc: `${c.ar} (${c.en}): الجهة المانحة والمراحل ولغة التدريس والمصادر المتاحة.`,
    page: 'curricula/', depth: 1,
    crumb: [{ ar: 'الرئيسية', href: 'index.html' }, { ar: 'أنواع المدارس والمناهج', href: 'curricula/index.html' }, { ar: c.ar }],
    body,
  });
}
