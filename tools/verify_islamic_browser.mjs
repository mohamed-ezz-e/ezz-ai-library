// Verify the Islamic-section candidates in a real browser (Chromium via playwright).
// Some of these sites answer 403 to plain HTTP clients; loading them in a browser is
// the only honest way to say "this link works today".
//
//   node tools/verify_islamic_browser.mjs            -> data/islamic_browser.json
//   node tools/verify_islamic_browser.mjs --only quran
//
// Then: python3 tools/check_islamic_sources.py --merge-browser
import { chromium } from 'playwright';
import fs from 'fs';

const CAND = 'data/islamic_candidates.json';
const OUT = 'data/islamic_browser.json';
const args = process.argv.slice(2);
const only = args.includes('--only') ? args[args.indexOf('--only') + 1] : null;

const cand = JSON.parse(fs.readFileSync(CAND, 'utf8'));
let items = cand.sources;
if (only) items = items.filter((s) => s.sub === only);

const UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 ' +
  '(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36';

const browser = await chromium.launch();
const ctx = await browser.newContext({
  userAgent: UA, locale: 'ar-EG',
  viewport: { width: 1280, height: 900 },
  extraHTTPHeaders: { 'Accept-Language': 'ar,en;q=0.8' },
});
const results = [];

async function check(item) {
  const page = await ctx.newPage();
  let status = 0, finalUrl = item.url, title = '', err = '';
  try {
    const resp = await page.goto(item.url, { waitUntil: 'domcontentloaded', timeout: 30000 });
    status = resp ? resp.status() : 0;
    finalUrl = page.url();
    await page.waitForTimeout(700);
    title = (await page.title()).replace(/\s+/g, ' ').trim().slice(0, 160);
    if (!title) {
      title = (await page.evaluate(() => (document.body ? document.body.innerText : '')
        .replace(/\s+/g, ' ').trim().slice(0, 120))) || '';
    }
  } catch (e) {
    err = String(e).slice(0, 120);
  }
  await page.close();
  return { id: item.id, sub: item.sub, url: item.url, status, final_url: finalUrl, title, error: err };
}

const queue = items.slice();
const workers = Array.from({ length: 4 }, async () => {
  while (queue.length) {
    const it = queue.shift();
    const r = await check(it);
    results.push(r);
    console.log(`${r.status} ${r.id} ${r.url.slice(0, 55)} ${r.title.slice(0, 40)}`);
  }
});
await Promise.all(workers);
await browser.close();
fs.writeFileSync(OUT, JSON.stringify({ checked: new Date().toISOString().slice(0, 10), results }, null, 1));
const ok = results.filter((r) => r.status === 200 && r.title).length;
console.log(`\n${ok}/${results.length} loaded in the browser`);
