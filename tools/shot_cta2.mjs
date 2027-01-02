import { chromium } from 'playwright';
const b = await chromium.launch();
const c = await b.newContext({ viewport: { width: 390, height: 844 }, locale: 'ar-EG', isMobile: true, hasTouch: true });
const p = await c.newPage();
await p.goto('http://localhost:8092/islamic/index.html', { waitUntil: 'domcontentloaded' });
await p.waitForTimeout(600);
await (await p.$('.isl-cta')).screenshot({ path: '/downloads/isl-cta-m.png' });
console.log('ok');
await b.close();
