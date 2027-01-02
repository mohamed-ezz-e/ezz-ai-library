import fs from 'node:fs';
import path from 'node:path';
import { SITE, STAGES, GRADES, SUBJECTS, CURRICULA, CONTENT_TYPES, LIBRARIES } from './structure.mjs';
import { RESOURCES_A } from './resources-a.mjs';
import { RESOURCES_B } from './resources-b.mjs';
import { RESOURCES_C } from './resources-c.mjs';
import { RESOURCES_BOOKS } from './resources-books.mjs';
import { landing, stagePage, gradePage } from './pages-a.mjs';
import { subjectPage, curriculaIndex, curriculumPage } from './pages-b.mjs';
import { platformsPage, libraryHub, libraryPage, searchPage } from './pages-c.mjs';
import { parentsPage, teachersPage } from './pages-d.mjs';
import { aiPage, qualityPage, adminPage } from './pages-e.mjs';
import { aiPathPage, pathsIndexPage } from './paths.mjs';
import { toolsPage } from './tools.mjs';

// Output directory: the /edu folder that contains this _build folder, unless
// EDU_OUT says otherwise. Keeps the generator usable from anywhere.
const OUT = process.env.EDU_OUT || path.resolve(import.meta.dirname, '..');
const RESOURCES = [...RESOURCES_BOOKS, ...RESOURCES_A, ...RESOURCES_B, ...RESOURCES_C];
const grades = [];
for (const st of STAGES) for (const g of GRADES[st.id]) grades.push({ ...g, stage: st.id });

const pages = [];
function write(rel, html) {
  const full = path.join(OUT, rel);
  fs.mkdirSync(path.dirname(full), { recursive: true });
  fs.writeFileSync(full, html);
  pages.push(rel);
}

const gaps = [
  `كتب الفصل الدراسي الثاني: الوزارة لم تنشرها بعد على خادمها لهذا العام (ديسمبر ٢٠٢٦)، وستُضاف تلقائيًا في المراجعة اليومية حين تظهر.`,
  `صفوف ومواد لم نتحقق من كتابها الرسمي بعد: بقي من الفصل الأول ما لم نراجع غلافه بصريًا، ولم يُنشر.`,
  `الامتحانات السابقة المصرية ونماذج الإجابات: لا مصدر مسموح بإعادة نشره تم التحقق منه بعد. بنك التدريبات يعمل بالمصادر العامة فقط حاليًا.`,
  `الملخصات والمذكرات المرتبطة بوحدات المنهج المصري: لا مورد موثق بعد، والمذكرات المحمية بحقوق لا تُستضاف.`,
  `بنك المعرفة المصري ومنصة نفهم: تعذّر التحقق من الرابطين وقت البناء (خطأ اتصال من المصدر). لن يُضافا قبل أن يُفتحا.`,
  `المناهج الدولية: صفحة مستقلة لكل نظام موجودة، لكن الكتب الرسمية لهذه الأنظمة تُشترى من الجهة المانحة ولا تُنشر مجانًا، فالمحتوى فيها مساند فقط.`,
  `صفحات المواد (${grades.length} صفًا × موادّها): مبنية كلها، ومعظمها ينتظر أول مصدر موثق خاص بالمادة نفسها.`,
];

const ctx = {
  resources: RESOURCES,
  grades,
  subjects: SUBJECTS,
  curricula: CURRICULA,
  gradeCount: grades.length,
  pageCount: 0,
  gaps,
};

// ---------- landing ----------
ctx.pageCount = 0;
write('index.html', landing(ctx));

// ---------- stages & grades ----------
for (const st of STAGES) {
  write(`${st.id}/index.html`, stagePage(ctx, st));
  for (const g of GRADES[st.id]) write(`${st.id}/${g.id}.html`, gradePage(ctx, st, g));
}

// ---------- subject pages ----------
for (const st of STAGES) {
  for (const g of GRADES[st.id]) {
    for (const s of SUBJECTS[st.id]) {
      write(`subjects/${st.id}-${g.id}-${s.id}.html`, subjectPage(ctx, st, g, s));
    }
  }
}

// ---------- curricula ----------
write('curricula/index.html', curriculaIndex(ctx));
for (const c of CURRICULA) write(`curricula/${c.id}.html`, curriculumPage(ctx, c));

// ---------- platforms & libraries ----------
write('platforms/index.html', platformsPage(ctx));
write('library/index.html', libraryHub(ctx));
for (const id of ['official-books', 'books', 'videos', 'exams', 'aids']) write(`library/${id}.html`, libraryPage(ctx, id));

// ---------- sections ----------
write('parents/index.html', parentsPage(ctx));
write('teachers/index.html', teachersPage(ctx));
write('ai/index.html', aiPage(ctx));
write('quality/index.html', qualityPage(ctx));
write('admin/index.html', adminPage(ctx));
write('search/index.html', searchPage(ctx));

// ---------- data ----------
const data = {
  meta: {
    title: SITE.ar, en: SITE.en, version: '1.0', updated: SITE.verified,
    count: RESOURCES.length, pages: pages.length, grades: grades.length, curricula: CURRICULA.length,
    note: 'كل مورد هنا فُتح وتحقّق منه في تاريخ آخر مراجعة. لا تُضاف روابط غير متحقق منها.',
  },
  stages: STAGES.map((s) => ({ id: s.id, ar: s.ar, en: s.en, grades: GRADES[s.id].length, subjects: SUBJECTS[s.id].length })),
  curricula: CURRICULA.map((c) => ({ id: c.id, ar: c.ar, en: c.en, group: c.group, authority: c.authority, lang: c.lang })),
  contentTypes: CONTENT_TYPES,
  resources: RESOURCES.map((r) => ({
    id: r.id, ar: r.ar, en: r.en, url: r.url, group: r.grp, types: r.types,
    stages: r.stages, subjects: r.subjects, curricula: r.curric,
    lang: r.lang, free: r.free, registration: r.reg, desc: r.desc, note: r.note,
    verified: SITE.verified, evidence: r.ev,
  })),
};
fs.mkdirSync(path.join(OUT, 'data'), { recursive: true });
fs.writeFileSync(path.join(OUT, 'data', 'edu.json'), JSON.stringify(data, null, 1));

// ---------- learning paths ----------
write('paths/index.html', pathsIndexPage());
write('paths/ai-engineer.html', aiPathPage());
write('paths/tools.html', toolsPage());

// rebuild landing now that pageCount is known
const total = pages.length + 1;
ctx.pageCount = total;
write('index.html', landing(ctx));

console.log(JSON.stringify({
  resources: RESOURCES.length, pages: total, grades: grades.length,
  curricula: CURRICULA.length,
  byGroup: Object.fromEntries([...new Set(RESOURCES.map((r) => r.grp))].map((g) => [g, RESOURCES.filter((r) => r.grp === g).length])),
  free: Object.fromEntries(['free', 'limited'].map((f) => [f, RESOURCES.filter((r) => r.free === f).length])),
}, null, 1));
