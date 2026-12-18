import { chromium } from 'playwright';
const b = await chromium.launch();
const p = await (await b.newContext({ viewport: { width: 1280, height: 900 }, locale: 'ar-EG' })).newPage();
await p.goto('http://localhost:8089/index.html', { waitUntil: 'domcontentloaded' });
await p.waitForTimeout(800);
const out = await p.evaluate(() => {
  const w = document.documentElement.clientWidth;
  const bad = [];
  document.querySelectorAll('body *').forEach(e => {
    const r = e.getBoundingClientRect();
    if (r.width > 0 && (r.right > w + 1 || r.left < -1)) bad.push({ tag: e.tagName, cls: String(e.className).slice(0, 40), left: Math.round(r.left), right: Math.round(r.right) });
  });
  return bad.slice(0, 8);
});
console.log(JSON.stringify(out, null, 1));
await b.close();
