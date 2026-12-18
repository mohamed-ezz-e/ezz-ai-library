import { chromium } from 'playwright';
const BASE = 'https://mohamed-ezz-e.github.io/ezz-ai-library/';
const b = await chromium.launch();
for (const w of [1440, 390]) {
  const p = await (await b.newContext({ viewport: { width: w, height: 1000 }, locale: 'ar-EG' })).newPage();
  await p.goto(BASE + 'index.html', { waitUntil: 'domcontentloaded' });
  await p.waitForTimeout(1400);
  const m = await p.evaluate(() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }));
  const el = await p.$('#sections .grid-sections--home');
  await el.screenshot({ path: `/downloads/home-grid-${w}.png` });
  console.log(w, JSON.stringify(m));
  await p.close();
}
await b.close();
