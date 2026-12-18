import { chromium } from 'playwright';
const b = await chromium.launch();
const p = await (await b.newContext({ viewport: { width: 1280, height: 900 }, locale: 'ar-EG' })).newPage();
for (const path of ['/index.html', '/studies/index.html', '/laws/index.html', '/islamic/index.html']) {
  await p.goto('http://localhost:8085' + path, { waitUntil: 'domcontentloaded' });
  await p.waitForTimeout(500);
  const m = await p.evaluate(() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }));
  console.log(path, JSON.stringify(m), m.sw <= m.cw ? 'OK' : 'OVERFLOW');
}
await b.close();
