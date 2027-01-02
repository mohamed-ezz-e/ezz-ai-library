import { chromium } from 'playwright';
const b = await chromium.launch();
const p = await (await b.newContext({ viewport: { width: 1280, height: 900 }, locale: 'ar-EG' })).newPage();
await p.goto('http://localhost:8088/index.html', { waitUntil: 'domcontentloaded' });
await p.waitForTimeout(800);
const before = await p.evaluate(() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }));
const after = await p.evaluate(() => {
  const a = [...document.querySelectorAll('.nav a')].find(x => (x.getAttribute('href')||'').includes('islamic/index.html'));
  if (a) a.remove();
  return { sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, navCount: document.querySelectorAll('.nav a').length };
});
console.log(JSON.stringify({ before, after }));
await b.close();
