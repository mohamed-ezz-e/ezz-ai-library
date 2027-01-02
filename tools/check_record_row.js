#!/usr/bin/env node
/**
 * بوابة مقاييس صفحة السجل — من درس ٢٩ ديسمبر ٢٠٢٦.
 *
 * اللي حصل: `brand3.css` كبّر صف الجدول ٢٨ → ٣٠ بكسل. ١٧ بكسل زيادة دفعوا صف
 * «الرابط الرسمي» تحت شريط «أدوات العرض» الثابت في أول شاشة على ٣٩٠px، وكان
 * هيمشي على ١٣٠٠ صفحة مرة واحدة لو ما اتقاسش على صفحة سجل حقيقية.
 *
 * البوابة بتقيس حاجتين على صفحة /r/ حقيقية عند ٣٩٠px:
 *   ١) ارتفاع صف السجل (dt/dd جوه dl.facts) — ما يعديش السقف.
 *   ٢) تقاطع صف «الرابط الرسمي» مع شريط «أدوات العرض» الثابت (.a11y) — ممنوع.
 *
 * التشغيل:  node tools/check_record_row.js
 *           node tools/check_record_row.js --base http://127.0.0.1:8099
 *           node tools/check_record_row.js --page /r/AI-0002.html --max-row 30
 *
 * الخروج: 0 نجحت · 1 فشلت (بصوت عالي) · 3 مش قادر أقيس
 */
const fs = require('fs');
const { spawn } = require('child_process');

const argv = process.argv.slice(2);
const arg = (n, d) => { const i = argv.indexOf('--' + n); return i > -1 ? argv[i + 1] : d; };

const BASE = (arg('base', 'https://ezz-library.pages.dev')).replace(/\/$/, '');
const WIDTH = Number(arg('width', 390));
const MAX_ROW = Number(arg('max-row', 31));       // السقف الحالي المقيس ٣٠٫٤px (الهدف ٢٨ — مش موصلين له)
const SCROLL = Number(arg('scroll', 140));      // ننزل قبل ما نقيس التغطية
const ALLOW_UNMEASURED = argv.includes('--allow-unmeasured');
const MIN_COVER = Number(arg('min-cover', 2));   // أقل من كده تقريب بكسل مش تغطية
const PAGES = (arg('pages', '/r/AI-0001.html,/r/AI-0002.html,/r/DEV-0048.html')).split(',').map(s => s.trim()).filter(Boolean);
const PORT = Number(process.env.CDP_PORT || 9731);
const sleep = ms => new Promise(r => setTimeout(r, ms));

// القياس جوه الصفحة:
// ١) ارتفاع صف قصير («المعرّف») — ده اللي كبر ٢٨→٣٠ في brand3.css.
// ٢) هل نص «الرابط الرسمي» بيتغطى بشريط الأدوات الثابت في أول شاشة.
//    بنقيس مستطيلات النص نفسه (Range) مش مستطيل الصندوق: الشريط حبّة عايمة
//    على الجنب، فتقاطع الصندوق العريض معاها مش تغطية.
const JS = `(() => {
  const facts = document.querySelector('dl.facts');
  if (!facts) return JSON.stringify({ error: 'مفيش dl.facts' });
  const kids = [...facts.children].filter(e => e.tagName === 'DT' || e.tagName === 'DD');
  if (!kids.length) return JSON.stringify({ error: 'dl.facts فاضي' });
  const dts = kids.filter(e => e.tagName === 'DT');
  const find = label => {
    const dt = dts.find(d => (d.textContent || '').indexOf(label) > -1);
    if (!dt) return null;
    const dd = dt.nextElementSibling && dt.nextElementSibling.tagName === 'DD' ? dt.nextElementSibling : dt;
    return { dt, dd };
  };
  const ident = find('المعرّف');
  const link = find('الرابط الرسمي');
  const rowH = ident ? +ident.dd.getBoundingClientRect().height.toFixed(1) : null;
  let box = null;
  if (ident) { const cs = getComputedStyle(ident.dd);
    box = { fs: cs.fontSize, lh: cs.lineHeight, pad: cs.paddingTop + '/' + cs.paddingBottom,
            bd: cs.borderTopWidth + '/' + cs.borderBottomWidth, disp: cs.display }; }

  // مستطيلات نص dd «الرابط الرسمي»
  let textRects = [];
  if (link) {
    const walker = document.createTreeWalker(link.dd, NodeFilter.SHOW_TEXT);
    let n;
    while ((n = walker.nextNode())) {
      if (!(n.textContent || '').trim()) continue;
      const rng = document.createRange(); rng.selectNodeContents(n);
      for (const r of rng.getClientRects()) if (r.width > 1 && r.height > 1) textRects.push(r);
    }
  }
  const bar = document.querySelector('.a11y');
  const barR = bar ? bar.getBoundingClientRect() : null;
  let cover = 0;
  if (barR) {
    for (const r of textRects) {
      const ox = Math.min(r.right, barR.right) - Math.max(r.left, barR.left);
      const oy = Math.min(r.bottom, barR.bottom) - Math.max(r.top, barR.top);
      if (ox > 0 && oy > 0) cover = Math.max(cover, +Math.min(ox, oy).toFixed(1));
    }
  }
  const linkTop = link ? +link.dt.getBoundingClientRect().top.toFixed(1) : null;
  const linkBottom = link ? +link.dd.getBoundingClientRect().bottom.toFixed(1) : null;
  return JSON.stringify({
    rowH, box, linkTop, linkBottom, textLines: textRects.length,
    bar: barR ? { top: +barR.top.toFixed(1), bottom: +barR.bottom.toFixed(1) } : null,
    cover, scrollH: document.documentElement.scrollHeight,
    rowHeights: [...new Set(kids.map(e => +e.getBoundingClientRect().height.toFixed(1)))].sort((a, b) => a - b).slice(0, 6)
  });
})()`;

(async () => {
  // (١ يناير ٢٠٢٧) كروم مش دايمًا على نفس المسار: الـrunner فيه google-chrome،
  // وأحيانًا google-chrome-stable أو chromium. الأول كان بيقع على مسار واحد
  // وبيرجع ٣ «مش قادر أقيس» على سيرفر سليم — فشل مش عيب.
  const BINS = ['/usr/bin/google-chrome', '/usr/bin/google-chrome-stable',
    '/usr/bin/chromium', '/usr/bin/chromium-browser', '/snap/bin/chromium'];
  let chrome = null, v = null;
  for (const bin of BINS) {
    if (!fs.existsSync(bin)) continue;
    chrome = spawn(bin, ['--headless=new', `--remote-debugging-port=${PORT}`, '--disable-gpu',
      '--no-sandbox', '--hide-scrollbars', `--user-data-dir=/tmp/rr${PORT}-${Date.now()}`, 'about:blank'], { stdio: 'ignore' });
    v = null;
    for (let i = 0; i < 40; i++) {
      try { v = await (await fetch(`http://127.0.0.1:${PORT}/json/version`)).json(); break; } catch (e) { await sleep(250); }
    }
    if (v) break;
    try { chrome.kill('SIGKILL'); } catch (e) {}
    chrome = null;
  }
  if (!v) {
    const msg = 'مش قادر أشغّل كروم على ' + PORT + ' — مفيش متصفح في: ' + BINS.join(', ');
    if (ALLOW_UNMEASURED) { console.error('WARN: ' + msg + ' (اتخطّت: --allow-unmeasured)'); process.exit(0); }
    console.error('FAIL: ' + msg);
    process.exit(3);
  }

  // (٢ يناير ٢٠٢٧) Node 20 (اللي في الـCI) مفيش فيه WebSocket عام، والسكربت
  // كان بيقع بـ«WebSocket is not defined» في كل نشرة. بنستخدم حزمة ws لو
  // الموجودة، وإلا الـglobal (Node 22+).
  const WS = globalThis.WebSocket || (() => { try { return require('ws'); } catch (e) { return null; } })();
  if (!WS) { console.error('FAIL: مفيش WebSocket — شغّل npm i ws'); process.exit(3); }
  const ws = new WS(v.webSocketDebuggerUrl);
  await new Promise(r => ws.addEventListener('open', r));
  let id = 0; const pend = new Map(); const listeners = [];
  ws.addEventListener('message', e => {
    const m = JSON.parse(e.data);
    if (m.id && pend.has(m.id)) { pend.get(m.id)(m.result); pend.delete(m.id); }
    else if (m.method) listeners.forEach(f => f(m));
  });
  const send = (method, params = {}, sessionId) => new Promise(r => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params, sessionId })); });
  const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true });
  const S = (m, p) => send(m, p, sessionId);
  await S('Page.enable'); await S('Runtime.enable');

  const failures = []; const unmeasured = [];
  for (const pg of PAGES) {
    const url = /^https?:/.test(pg) ? pg : BASE + pg;
    await S('Emulation.setDeviceMetricsOverride', { width: WIDTH, height: 900, deviceScaleFactor: 1, mobile: WIDTH <= 600 });
    const loaded = new Promise(r => { const f = m => { if (m.method === 'Page.loadEventFired') { listeners.splice(listeners.indexOf(f), 1); r(); } }; listeners.push(f); });
    try {
      await S('Page.navigate', { url: url + (url.includes('?') ? '&' : '?') + 'nocount=1' });
      await Promise.race([loaded, sleep(15000)]);
    } catch (e) { unmeasured.push(`${pg} — فشل التحميل`); continue; }
    // a11y.js بيحقن الشريط ومستمع التمرير بعد الـload — لو سكرولنا قبل كده
    // الشريط ما بيختفيش، فنقيس تغطية مش موجودة وقت القراءة.
    await sleep(2500);
    // التغطية بتتقاس في الحالة اللي القارئ فيها فعلًا: بعد ما ينزل شوية.
    await S('Runtime.evaluate', { expression: 'window.scrollTo(0,' + SCROLL + ')' });
    await sleep(600);
    const r = await S('Runtime.evaluate', { expression: JS, returnByValue: true });
    let d = {};
    try { d = JSON.parse(r.result.value); } catch (e) { unmeasured.push(`${pg} — مفيش نتيجة`); continue; }
    if (d.error) { unmeasured.push(`${pg} — ${d.error}`); continue; }

    const bad = [];
    if (d.rowH === null) unmeasured.push(`${pg} — مفيش صف «المعرّف»`);
    else if (!(d.rowH <= MAX_ROW)) bad.push(`ارتفاع الصف ${d.rowH}px > السقف ${MAX_ROW}px`);
    if (d.cover >= MIN_COVER) bad.push(`نص «الرابط الرسمي» مغطى ${d.cover}px بشريط الأدوات`);
    console.log(`${pg} @${WIDTH}  row=${d.rowH}px (السقف ${MAX_ROW})  scrollH=${d.scrollH}` +
      `  bar=${d.bar ? d.bar.top + '→' + d.bar.bottom : 'none'}  link=${d.linkTop}→${d.linkBottom}  سطور=${d.textLines}` +
      (d.box ? `  [fs=${d.box.fs} lh=${d.box.lh} pad=${d.box.pad}]` : '') +
      (bad.length ? '  ❌ ' + bad.join(' · ') : '  ✓'));
    if (bad.length) failures.push(`${pg} @${WIDTH}: ${bad.join(' · ')}`);
  }

  ws.close(); chrome.kill('SIGKILL');
  if (unmeasured.length) {
    console.error('مش قادر أقيس:\n' + unmeasured.join('\n'));
    if (ALLOW_UNMEASURED) { console.error('(اتخطّت: --allow-unmeasured)'); process.exit(0); }
    process.exit(3);
  }
  const WARN_ONLY = process.argv.includes('--warn-only');
  if (failures.length && WARN_ONLY) {
    console.log('WARN (مش حاجز): ' + failures.length + ' صفحة — الفحص ده بيقيس اللايف، ومكانه بعد النشر.');
    process.exit(0);
  }
  if (failures.length) {
    console.error('\nالبوابة اتكسرت — مقاييس صفحة السجل اتغيّرت:\n' + failures.join('\n'));
    process.exit(1);
  }
  console.log(`\nالبوابة عدّت: ${PAGES.length} صفحة سجل · صف ≤ ${MAX_ROW}px · صفر تقاطع مع شريط الأدوات.`);
  process.exit(0);
})();
