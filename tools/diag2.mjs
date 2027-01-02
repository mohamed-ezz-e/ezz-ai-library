import { chromium } from 'playwright';
const b = await chromium.launch();
const p = await (await b.newContext()).newPage();
await p.goto('https://ezz-ai-library.surge.sh/islamic/hadith.html', { waitUntil: 'domcontentloaded' });
const r = await p.evaluate(async () => {
  const out = {};
  try { const a = await fetch('https://api.quran.com/api/v4/search?q=' + encodeURIComponent('الصبر') + '&size=3&page=1'); out.qStatus = a.status; const t = await a.text(); out.qLen = t.length; out.qHead = t.slice(0,120); } catch(e) { out.qErr = String(e).slice(0,120); }
  try { const a = await fetch('https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/bukhari/1.min.json'); out.hStatus = a.status; const t = await a.text(); out.hLen = t.length; out.hHead = t.slice(0,100); } catch(e) { out.hErr = String(e).slice(0,120); }
  return out;
});
console.log(JSON.stringify(r));
await b.close();
