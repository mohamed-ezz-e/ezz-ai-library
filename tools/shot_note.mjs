import { chromium } from 'playwright';
const b = await chromium.launch();
const p = await (await b.newContext({ viewport: { width: 1280, height: 1100 }, locale: 'ar-EG' })).newPage();
await p.goto('https://mohamed-ezz-e.github.io/ezz-ai-library/assistants/laws.html', { waitUntil: 'domcontentloaded' });
await p.waitForTimeout(1200);
await p.screenshot({ path: '/downloads/assistant-laws-note.png' });
console.log('ok');
await b.close();
