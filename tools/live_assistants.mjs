import { chromium } from 'playwright';
const BASE = 'https://mohamed-ezz-e.github.io/ezz-ai-library';
const b = await chromium.launch();
const p = await (await b.newContext({ viewport: { width: 1280, height: 1000 }, locale: 'ar-EG' })).newPage();
const errs=[]; p.on('pageerror', e=>errs.push(String(e).slice(0,120)));
await p.goto(BASE + '/assistants/index.html', { waitUntil: 'domcontentloaded' });
await p.waitForTimeout(1200);
const cards = await p.$$eval('.isl-card h3', els => els.map(e => e.innerText.trim()));
await p.screenshot({ path: '/downloads/assistants-hub.png' });
const res = {};
for (const [f, q] of [['islamic','آيات عن الصبر'], ['laws','قانون العمل'], ['opps','منح']]) {
  await p.goto(BASE + '/assistants/' + f + '.html', { waitUntil: 'domcontentloaded' });
  await p.waitForTimeout(400);
  await p.fill('#aq', q); await p.click('#ago'); await p.waitForTimeout(1200);
  res[f] = { sources: await p.$$eval('#aout .src', e => e.length), aiBox: await p.$$eval('.ai-box', e => e.length) };
}
console.log(JSON.stringify({ errs, count: cards.length, cards, res }, null, 1));
await b.close();
