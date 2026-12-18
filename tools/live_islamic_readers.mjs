// Live end-to-end check of the three Islamic readers on the published site.
import { chromium } from 'playwright';

const BASE = process.argv[2] || 'https://ezz-ai-library.surge.sh';
const out = [];
const browser = await chromium.launch();
const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 }, locale: 'ar-EG' });

async function run(path, label, steps) {
  const page = await ctx.newPage();
  const errs = [];
  page.on('pageerror', (e) => errs.push(String(e).slice(0, 160)));
  const resp = await page.goto(BASE + path, { waitUntil: 'domcontentloaded', timeout: 45000 });
  const status = resp ? resp.status() : 0;
  await page.waitForTimeout(1200);
  const res = await steps(page);
  await page.screenshot({ path: `/downloads/isl-live-${label}.png`, fullPage: false });
  out.push({ label, status, errs, ...res });
  await page.close();
}

// 1. Quran reader: Al-Ikhlas (112)
await run('/islamic/quran.html', 'quran', async (page) => {
  await page.waitForFunction(() => document.querySelectorAll('#surah option').length > 100, { timeout: 25000 });
  await page.selectOption('#surah', '112');
  await page.click('#qgo');
  await page.waitForFunction(() => {
    const t = document.getElementById('qout').innerText;
    return t && !t.includes('جارٍ') && !t.includes('تعذّر') && t.length > 80;
  }, { timeout: 30000 });
  const text = (await page.innerText('#qout')).replace(/\s+/g, ' ').trim();
  return { chars: text.length, sample: text.slice(0, 140) };
});

// 2. Tafsir reader: Al-Fatiha verse 1 (Muyassar)
await run('/islamic/tafsir.html', 'tafsir', async (page) => {
  await page.waitForFunction(() => document.querySelectorAll('#ts option').length > 100, { timeout: 25000 });
  await page.selectOption('#ts', '1');
  await page.fill('#ta', '1');
  await page.click('#tgo');
  await page.waitForFunction(() => {
    const t = document.getElementById('tout').innerText;
    return t && !t.includes('جارٍ') && !t.includes('تعذّر') && t.length > 80;
  }, { timeout: 30000 });
  const text = (await page.innerText('#tout')).replace(/\s+/g, ' ').trim();
  return { chars: text.length, sample: text.slice(0, 140) };
});

// 3. Hadith reader: first book, hadith 1
await run('/islamic/hadith.html', 'hadith', async (page) => {
  await page.waitForFunction(() => document.querySelectorAll('#hb option').length > 3, { timeout: 25000 });
  await page.fill('#hn', '1');
  await page.click('#hgo');
  await page.waitForFunction(() => {
    const t = document.getElementById('hout').innerText;
    return t && !t.includes('جارٍ') && !t.includes('تعذّر') && t.length > 80;
  }, { timeout: 30000 });
  const text = (await page.innerText('#hout')).replace(/\s+/g, ' ').trim();
  const book = await page.$eval('#hb', (el) => el.options[el.selectedIndex].textContent);
  return { chars: text.length, book: book.slice(0, 60), sample: text.slice(0, 140) };
});

await browser.close();
console.log(JSON.stringify(out, null, 1));
