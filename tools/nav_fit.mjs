import { chromium } from 'playwright';
const b = await chromium.launch();
for (const w of [1008, 1024, 1180, 1240, 1280, 1366, 1440]) {
  const p = await (await b.newContext({ viewport: { width: w, height: 900 }, locale: 'ar-EG' })).newPage();
  await p.goto('http://localhost:8086/index.html', { waitUntil: 'domcontentloaded' });
  await p.waitForTimeout(500);
  const m = await p.evaluate(() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, nav: [...document.querySelectorAll('.nav a')].map(a => a.innerText.trim()) }));
  console.log(w, JSON.stringify({ sw: m.sw, cw: m.cw, ok: m.sw <= m.cw, navCount: m.nav.length, nav: w === 1280 ? m.nav : undefined }));
  await p.close();
}
await b.close();
