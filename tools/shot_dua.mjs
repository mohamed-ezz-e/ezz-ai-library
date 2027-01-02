import { chromium } from 'playwright';
const b = await chromium.launch();
const p = await (await b.newContext({ viewport: { width: 1280, height: 1000 }, locale: 'ar-EG' })).newPage();
await p.goto('https://ezz-ai-library.surge.sh/islamic/dua.html', { waitUntil: 'domcontentloaded' });
await p.waitForTimeout(800);
await p.evaluate(() => document.querySelector('.src')?.scrollIntoView({ block: 'center' }));
await p.waitForTimeout(300);
await p.screenshot({ path: '/downloads/isl-dua-manual.png' });
// also a mobile shot of the index
const m = await (await b.newContext({ viewport: { width: 390, height: 844 }, locale: 'ar-EG' })).newPage();
await m.goto('https://ezz-ai-library.surge.sh/islamic/index.html', { waitUntil: 'domcontentloaded' });
await m.waitForTimeout(800);
await m.screenshot({ path: '/downloads/isl-index-m2.png' });
console.log('ok');
await b.close();
