import { chromium } from 'playwright';
const b = await chromium.launch();
for (const w of [1280, 1180, 1440]) {
  const p = await (await b.newContext({ viewport: { width: w, height: 900 }, locale: 'ar-EG' })).newPage();
  await p.goto('https://mohamed-ezz-e.github.io/ezz-ai-library/index.html', { waitUntil: 'domcontentloaded' });
  await p.waitForTimeout(1200);
  const m = await p.evaluate(() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, nav: [...document.querySelectorAll('.nav a')].map(a=>a.innerText.trim()).length }));
  console.log(w, JSON.stringify(m), m.sw <= m.cw ? 'OK' : 'OVERFLOW');
  await p.close();
}
await b.close();
