import { chromium } from 'playwright';
const BASE = 'https://mohamed-ezz-e.github.io/ezz-ai-library/';
const b = await chromium.launch();
const ctx = await b.newContext({ viewport: { width: 1280, height: 1000 }, locale: 'ar-EG' });
const p = await ctx.newPage();
const errs = []; p.on('pageerror', e => errs.push(String(e).slice(0,100)));
await p.goto(BASE + 'index.html', { waitUntil: 'domcontentloaded' });
await p.waitForTimeout(1500);
const cards = await p.$$eval('#sections .scard', els => els.map(e => ({ h: e.querySelector('h3').innerText.trim(), href: e.getAttribute('href') })));
const results = [];
for (const name of ['المكتبة الإسلامية', 'المكتبة القانونية', 'بوابة الفرص']) {
  const c = cards.find(x => x.h === name);
  const q = await ctx.newPage();
  const r = await q.goto(new URL(c.href, BASE).href, { waitUntil: 'domcontentloaded', timeout: 30000 });
  const title = await q.title();
  results.push({ name, href: c.href, status: r.status(), title: title.slice(0, 60) });
  await q.close();
}
await (await p.$('#sections .grid-sections--home')).screenshot({ path: '/downloads/home-grid-live.png' });
await p.screenshot({ path: '/downloads/home-page-live.png' });
console.log(JSON.stringify({ errs, count: cards.length, results }, null, 1));
await b.close();
