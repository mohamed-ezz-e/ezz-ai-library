import { chromium } from 'playwright';
const BASE = 'http://localhost:8077';
const b = await chromium.launch();
const p = await (await b.newContext({ viewport: { width: 1280, height: 1000 }, locale: 'ar-EG' })).newPage();
const errs = []; p.on('pageerror', e => errs.push(String(e).slice(0,120)));
const res = {};
for (const [file, q] of [['islamic','الصلاة'], ['laws','قانون العمل'], ['opps','منح دراسية'], ['dev','python']]) {
  await p.goto(BASE + '/assistants/' + file + '.html', { waitUntil: 'domcontentloaded' });
  await p.waitForTimeout(400);
  await p.fill('#aq', q);
  await p.click('#ago');
  await p.waitForTimeout(1200);
  const txt = (await p.innerText('#aout')).replace(/\s+/g,' ').slice(0, 150);
  const n = await p.$$eval('#aout .src', e => e.length);
  res[file] = { q, sources: n, head: txt };
}
await p.goto(BASE + '/assistants/index.html', { waitUntil: 'domcontentloaded' });
await p.waitForTimeout(400);
res.hub = { cards: await p.$$eval('.isl-card', e => e.length) };
console.log(JSON.stringify({ errs, res }, null, 1));
await b.close();
