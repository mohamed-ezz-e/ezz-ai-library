import { chromium } from 'playwright';
const BASE = process.argv[2];
const b = await chromium.launch();
const p = await (await b.newContext({ viewport: { width: 1280, height: 1100 }, locale: 'ar-EG' })).newPage();
const errs = []; p.on('pageerror', e => errs.push(String(e).slice(0,140)));
const res = {};
await p.goto(BASE + '/islamic/assistant.html', { waitUntil: 'domcontentloaded' });
const ask = async (q, wait=6000) => {
  await p.fill('#aq', q); await p.click('#ago');
  await p.waitForFunction(() => { const t = document.getElementById('aout').innerText; return t && !t.includes('جارٍ البحث'); }, { timeout: wait });
  return (await p.innerText('#aout')).replace(/\s+/g,' ').slice(0, 260);
};
res.queries = {};
for (const q of ['الصلاة', 'آيات عن الصبر', 'البخاري 1', 'ززززز']) {
  try { res.queries[q] = await ask(q); } catch (e) { res.queries[q] = 'TIMEOUT/ERR ' + String(e).slice(0,80); }
}
await p.fill('#aq', 'الصبر'); await p.click('#ago'); await p.waitForTimeout(5000);
await p.screenshot({ path: '/downloads/isl-assistant.png' });
res.errs = errs;
console.log(JSON.stringify(res, null, 1));
await b.close();
