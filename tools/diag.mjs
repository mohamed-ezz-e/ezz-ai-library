import { chromium } from 'playwright';
const b = await chromium.launch();
const p = await (await b.newContext()).newPage();
await p.goto('https://ezz-ai-library.surge.sh/islamic/quran.html', { waitUntil: 'domcontentloaded' });
const r = await p.evaluate(async () => {
  const out = {};
  try { const a = await fetch('https://api.quran.com/api/v4/search?q=' + encodeURIComponent('الصلاة') + '&size=3&page=1&language=ar'); out.search = a.status; const j = await a.json(); out.n = (j.search&&j.search.results||[]).length; out.first = (j.search.results[0]||{}).verse_key; } catch(e) { out.searchErr = String(e).slice(0,100); }
  try { const c = await fetch('https://api.quran.com/api/v4/chapters?language=ar'); const cj = await c.json(); out.chapters = (cj.chapters||[]).length; } catch(e) { out.chErr = String(e).slice(0,100); }
  return out;
});
console.log(JSON.stringify(r));
await b.close();
