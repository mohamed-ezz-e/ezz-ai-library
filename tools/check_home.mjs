import { chromium } from 'playwright';
const b = await chromium.launch();
for (const w of [1280, 390]) {
  const p = await (await b.newContext({ viewport: { width: w, height: 900 }, locale: 'ar-EG' })).newPage();
  await p.goto('http://localhost:8090/index.html', { waitUntil: 'domcontentloaded' });
  await p.waitForTimeout(900);
  const m = await p.evaluate(() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, gridW: document.querySelector('#sections .grid-sections--home').getBoundingClientRect().width }));
  console.log(w, JSON.stringify(m));
  await p.screenshot({ path: `/downloads/home-${w}.png`, fullPage: false });
  await p.close();
}
await b.close();
