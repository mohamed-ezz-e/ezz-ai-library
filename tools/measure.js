#!/usr/bin/env node
/**
 * مكتبة عز — أداة قياس التصميم (Design gate)
 *
 * بتفتح الصفحات في Chrome بلا واجهة على مقاسات محدّدة، وبتقيس:
 *   - مقاس خط المتن (هل فيه p/li/td تحت ١٦px)
 *   - أحجام الخطوط المستخدمة (هل خرجت عن سلّم ١٢/١٤/١٦/١٨/٢٠/٢٤/٣٢/٤٠)
 *   - عدد الألوان المختلفة على الصفحة
 *   - فشل التباين (WCAG 2.1 AA)
 *   - عناصر التحكم أقل من ٤٤px
 *   - التمرير الأفقي
 *   - ارتفاع الهيدر
 *
 * الاستخدام:
 *   node tools/measure.js                                  # الصفحات الافتراضية على الموقع الحي
 *   node tools/measure.js --base http://127.0.0.1:8099     # نسخة محلية
 *   node tools/measure.js --widths 375,1024,1265
 *   node tools/measure.js --pages tools/pages.txt          # صفحة في كل سطر
 *   node tools/measure.js --gate                           # يفشل (exit 1) لو البوابة اتكسرت
 *
 * البوابة (--gate):
 *   - أي عنصر تحكم أقل من ٤٤px            = فشل
 *   - تمرير أفقي                          = فشل
 *   - أي `.prose p` أو `.prose li` تحت ١٦px = فشل (متن المقالات)
 *   - أي نص تاني تحت ١٦px                = تحذير بس (لافتات، ترجمة، سطور وصف)
 *   - أي حجم خط خارج السلّم               = تحذير (مش فشل)
 *   - فشل التباين                         = بيُبلَّغ بس، مش بوابة:
 *       الفاحص بيتجاهل خلفيات التدرجات فيقيس النص على خلفية الأب = إنذار كاذب.
 *       راجع العنصر بعينك قبل ما تصلّحه.
 *
 * المخرجات: /tmp/measure/<slug>__<width>.json  +  /tmp/shots/<slug>__<width>.png
 * بيتطلب Chrome على المسار /usr/bin/google-chrome (أو $CHROME_PATH). مفيش أي مكتبة خارجية.
 */

const fs = require('fs');
const { spawn } = require('child_process');

const argv = process.argv.slice(2);
const arg = (name, def) => {
  const i = argv.indexOf('--' + name);
  return i > -1 ? argv[i + 1] : def;
};
const flag = (name) => argv.includes('--' + name);

const CHROME = process.env.CHROME_PATH || '/usr/bin/google-chrome';
const PORT = Number(process.env.CDP_PORT || 9337);
const BASE = (arg('base', 'https://ezz-library.pages.dev')).replace(/\/$/, '');
// عدّاد الزيارات: كل تشغيل بيفتح عشرات الصفحات، فبنمنع الزيارات الكاذبة على مواقعنا.
const OUR_HOSTS = /(^|\.)(ezz-library\.pages\.dev|mohamed-ezz-e\.github\.io|127\.0\.0\.1|localhost)$/;
const withNocount = (u) => {
  try {
    const x = new URL(u);
    if (!OUR_HOSTS.test(x.hostname)) return u;
    x.searchParams.set('nocount', '1');
    return x.toString();
  } catch (e) { return u; }
};
const WIDTHS = (arg('widths', '390,1200')).split(',').map(Number);
const GATE = flag('gate');
const SCALE = [12, 14, 16, 18, 20, 24, 32, 40];
// (٣١ ديسمبر) قياس الوضع الليلي: --theme dark بيحط data-theme قبل القياس،
// عشان أي رقم تباين يبقى على الثيم المطلوب مش على الفاتح بالغلط.
const THEME = arg('theme', '');

const DEFAULT_PAGES = [
  '/', '/team.html', '/downloads/', '/about.html', '/earn.html', '/compare.html',
  '/catalog/', '/edu/', '/islamic/', '/law/', '/lit/', '/life/', '/opps/', '/studies/',
];

const pagesFile = arg('pages', null);
const PAGES = pagesFile
  ? fs.readFileSync(pagesFile, 'utf8').split('\n').map((l) => l.trim()).filter(Boolean)
  : DEFAULT_PAGES;

const MEASURE = `(() => {
  const cs = e => getComputedStyle(e), px = v => Math.round(parseFloat(v) * 100) / 100;
  const rgb = s => { const m = (s || '').match(/rgba?\\(([^)]+)\\)/); if (!m) return null;
    const p = m[1].split(',').map(Number); return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 }; };
  const lum = c => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
    return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b); };
  const ratio = (a, b) => { if (!a || !b) return null; const L1 = lum(a), L2 = lum(b), hi = Math.max(L1, L2), lo = Math.min(L1, L2);
    return +((hi + 0.05) / (lo + 0.05)).toFixed(2); };
  const vis = e => { const r = e.getBoundingClientRect(), s = cs(e);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' && parseFloat(s.opacity) > 0.05; };

  const out = { url: location.pathname, w: innerWidth };
  out.overflowX = document.documentElement.scrollWidth > innerWidth + 1;
  out.scrollH = document.documentElement.scrollHeight;
  out.theme = document.documentElement.getAttribute('data-theme') || 'light';
  out.scrollW = document.documentElement.scrollWidth;
  out.bodyFont = px(cs(document.body).fontSize);
  const hd = document.querySelector('.hdr');
  out.hdrH = hd ? Math.round(hd.getBoundingClientRect().height) : null;

  const textEls = [...document.querySelectorAll('p,li,td,h1,h2,h3,h4,h5,small,span,a,button,label,div,strong,b')]
    .filter(e => vis(e) && [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length > 1));
  const fsz = {};
  textEls.forEach(e => { const f = px(cs(e).fontSize); fsz[f] = (fsz[f] || 0) + 1; });
  out.fontSizes = fsz;
  out.offScale = Object.keys(fsz).map(Number).filter(f => !${JSON.stringify(SCALE)}.includes(f));

  // بوابة المتن: المقالات بس (.prose). الباقي (لافتات، ترجمة إنجليزي، سطور وصف) تحذير.
  const prose = [...document.querySelectorAll('.prose p,.prose li')].filter(vis);
  out.prose = { count: prose.length, under16: prose.filter(e => px(cs(e).fontSize) < 16).length };
  const bodyish = [...document.querySelectorAll('p,li,td,dd,blockquote')].filter(vis);
  out.bodyish = {
    count: bodyish.length,
    under16: bodyish.filter(e => px(cs(e).fontSize) < 16).length,
    samples: bodyish.filter(e => px(cs(e).fontSize) < 16).slice(0, 4)
      .map(e => ({ t: (e.textContent || '').trim().slice(0, 24), fs: px(cs(e).fontSize), cls: (e.className || '').toString().slice(0, 24) })),
  };

  const colors = {}, bgs = {}, borders = {};
  [...document.querySelectorAll('body,body *')].filter(vis).forEach(e => {
    const s = cs(e);
    const c = rgb(s.color); if (c && c.a > 0.3) colors[s.color] = (colors[s.color] || 0) + 1;
    const b = rgb(s.backgroundColor); if (b && b.a > 0.5) bgs[s.backgroundColor] = (bgs[s.backgroundColor] || 0) + 1;
    const bd = rgb(s.borderTopColor); if (bd && bd.a > 0.3 && parseFloat(s.borderTopWidth) > 0) borders[s.borderTopColor] = (borders[s.borderTopColor] || 0) + 1;
  });
  out.colors = colors; out.bgs = bgs; out.borders = borders;
  out.colorCount = Object.keys(colors).length + Object.keys(bgs).length + Object.keys(borders).length;

  // منطقة اللمس الفعلية = مقاس العنصر + أي مستطيل مخفي بيكبّره (::after بـinset سالب).
  // ده بيخلّي الزرار الصغير شكليًا بس كبير فعليًا مايتحسبش مخالفة.
  const hitBox = e => {
    // (٣١ ديسمبر) الشيك بوكس جوه <label> مساحة اللمس بتاعته هي الصف كله مش
    // المربع ١٣px. بنقيس الصف، وإلا كل قايمة فلاتر تطلع «٤١٢ عنصر صغير» غلط.
    let box = e;
    if (e.tagName === 'INPUT') { const lab = e.closest('label'); if (lab) box = lab; }
    const r = box.getBoundingClientRect(); let w = r.width, h = r.height;
    try { const af = getComputedStyle(e, '::after');
      if (af && af.content && af.content !== 'none' && af.position === 'absolute') {
        const t = parseFloat(af.top), b = parseFloat(af.bottom), l = parseFloat(af.left), rt = parseFloat(af.right);
        if (!isNaN(t) && !isNaN(b)) h = Math.max(h, r.height - t - b);
        if (!isNaN(l) && !isNaN(rt)) w = Math.max(w, r.width - l - rt);
      } } catch (err) {}
    return { w, h }; };
  const ctrl = [...document.querySelectorAll('button,input,select,textarea,[role="button"],.btn,.icon-btn,.chip,a.soc-b')].filter(vis);
  const small = ctrl.filter(e => { const b = hitBox(e); return b.w < 44 || b.h < 44; });
  const small24 = ctrl.filter(e => { const b = hitBox(e); return b.w < 24 || b.h < 24; });
  out.targets = {
    controls: ctrl.length, small: small.length, small24: small24.length,
    samples: small.slice(0, 6).map(e => { const b = hitBox(e);
      return { t: (e.textContent || e.value || '').trim().slice(0, 18), w: Math.round(b.w), h: Math.round(b.h), cls: (e.className || '').toString().slice(0, 30) }; }),
  };

  const bgOf = el => { let n = el;
    while (n && n !== document.documentElement) { const st = cs(n);
      if (st.backgroundImage && st.backgroundImage !== 'none') return null;
      const c = rgb(st.backgroundColor); if (c && c.a > 0.5) return c; n = n.parentElement; }
    return { r: 255, g: 255, b: 255, a: 1 }; };
  const fails = [];
  textEls.forEach(e => {
    const s = cs(e); if (parseFloat(s.opacity) < 0.9) return;
    const fg = rgb(s.color); if (!fg || fg.a < 0.5) return;
    const bg = bgOf(e); if (!bg) return;
    const r = ratio(fg, bg);
    const big = px(s.fontSize) >= 24 || (px(s.fontSize) >= 18.66 && parseInt(s.fontWeight) >= 700);
    if (r && r < (big ? 3 : 4.5))
      fails.push({ t: (e.textContent || '').trim().slice(0, 26), fs: px(s.fontSize), fg: s.color,
        bg: 'rgb(' + bg.r + ',' + bg.g + ',' + bg.b + ')', r, cls: (e.className || '').toString().slice(0, 26) });
  });
  out.contrast = { checked: textEls.length, fails: fails.length,
    unique: [...new Map(fails.map(f => [f.fg + f.bg + f.fs, f])).values()].slice(0, 8) };

  out.radii = [...new Set([...document.querySelectorAll('body *')].filter(vis).map(e => cs(e).borderRadius).filter(r => r && r !== '0px'))].slice(0, 14);
  return out;
})()`;

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const slug = (u) => u.replace(/^https?:\/\//, '').replace(/[^a-z0-9]+/gi, '_').replace(/^_|_$/g, '') || 'root';

(async () => {
  fs.mkdirSync('/tmp/measure', { recursive: true });
  fs.mkdirSync('/tmp/shots', { recursive: true });
  const chrome = spawn(CHROME, ['--headless=new', `--remote-debugging-port=${PORT}`, '--disable-gpu', '--no-sandbox',
    '--hide-scrollbars', `--user-data-dir=/tmp/cdp-profile-${PORT}-${Date.now()}`, '--force-device-scale-factor=1', 'about:blank'],
    { stdio: 'ignore' });

  let ver = null;
  for (let i = 0; i < 60; i++) {
    try { ver = await (await fetch(`http://127.0.0.1:${PORT}/json/version`)).json(); break; }
    catch (e) { await sleep(250); }
  }
  if (!ver) { console.error('Chrome لم يبدأ'); process.exit(2); }

  const ws = new WebSocket(ver.webSocketDebuggerUrl);
  await new Promise((r) => ws.addEventListener('open', r));
  let id = 0; const pending = new Map(); const listeners = [];
  ws.addEventListener('message', (ev) => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) { const { res, rej } = pending.get(m.id); pending.delete(m.id); m.error ? rej(new Error(JSON.stringify(m.error))) : res(m.result); }
    else if (m.method) listeners.forEach((f) => f(m));
  });
  const send = (method, params = {}, sessionId) => new Promise((res, rej) => { const i = ++id; pending.set(i, { res, rej }); ws.send(JSON.stringify({ id: i, method, params, sessionId })); });
  const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true });
  const S = (m, p) => send(m, p, sessionId);
  await S('Page.enable'); await S('Runtime.enable');

  const failures = [];
  for (const p of PAGES) {
    const url = /^https?:/.test(p) ? p : BASE + p;
    for (const w of WIDTHS) {
      await S('Emulation.setDeviceMetricsOverride', { width: w, height: 900, deviceScaleFactor: 1, mobile: w <= 600 });
      const loaded = new Promise((r) => { const f = (m) => { if (m.method === 'Page.loadEventFired') { listeners.splice(listeners.indexOf(f), 1); r(); } }; listeners.push(f); });
      await S('Page.navigate', { url: withNocount(url) });
      await Promise.race([loaded, sleep(15000)]);
      await sleep(700);
      // (٣١ ديسمبر) القياس كان بيقيس قبل ما الـCSS يتحمّل: نفس الصفحة طلعت
      // «٤١٢ عنصر <٤٤px و٦٢ فشل تباين» مرة، وصفر مرة تانية. بنستنى لحد ما
      // الورقة الخارجية تتحمّل فعلًا + الخطوط، وبعدها بنقيس.
      for (let i = 0; i < 25; i++) {
        const ready = await S('Runtime.evaluate', { expression:
          `(function(){var ok=false;try{for (var k=0;k<document.styleSheets.length;k++){var ss=document.styleSheets[k];if(ss.href&&ss.cssRules&&ss.cssRules.length>5){ok=true;break;}}}catch(e){}
           var b=getComputedStyle(document.body);var styled=b.fontFamily&&b.fontFamily!=='Times New Roman'&&b.backgroundColor!=='rgba(0, 0, 0, 0)';
           return (ok&&styled&&document.fonts.status==='loaded')?1:0;})()`, returnByValue: true });
        if (ready && ready.result && ready.result.value === 1) break;
        await sleep(200);
      }
      if (THEME) {
        await S('Runtime.evaluate', { expression:
          `document.documentElement.setAttribute('data-theme','${THEME}');` +
          `try{localStorage.setItem('ezz.theme','${THEME}')}catch(e){}` });
        await sleep(400);
      }
      try {
        const r = await S('Runtime.evaluate', { expression: MEASURE, returnByValue: true, awaitPromise: true });
        const data = r.result.value || { error: r.exceptionDetails };
        fs.writeFileSync(`/tmp/measure/${slug(url)}__${w}.json`, JSON.stringify(data, null, 1));
        const shot = await S('Page.captureScreenshot', { format: 'png' });
        fs.writeFileSync(`/tmp/shots/${slug(url)}__${w}.png`, Buffer.from(shot.data, 'base64'));

        const flags = [];
        if (data.overflowX) flags.push('تمرير-أفقي');
        if (data.targets && data.targets.small > 0) flags.push(`أهداف<44:${data.targets.small}`);
        if (data.targets && data.targets.small24 > 0) flags.push(`أهداف<24:${data.targets.small24}`);
        if (data.prose && data.prose.under16 > 0) flags.push(`متن-المقال<16:${data.prose.under16}`);
        if (data.bodyish && data.bodyish.under16 > 0) flags.push(`تحذير-نص<16:${data.bodyish.under16}`);
        if (data.offScale && data.offScale.length) flags.push(`خارج-السلّم:${data.offScale.length}`);
        if (GATE && (data.overflowX || (data.targets && data.targets.small > 0) || (data.prose && data.prose.under16 > 0))) failures.push(`${url} @${w}`);

        console.log(`${url} @${w}${THEME ? ' [' + THEME + ']' : ''}  h=${data.scrollH}  hdr=${data.hdrH}  fonts=${Object.keys(data.fontSizes || {}).length}` +
          `  colors=${data.colorCount}  cfails=${data.contrast && data.contrast.fails}` +
          `  small=${data.targets && data.targets.small}` +
          (flags.length ? '  ⚠ ' + flags.join(' ') : ''));
      } catch (e) { console.log(`${url} @${w} خطأ: ${e.message}`); }
    }
  }
  ws.close(); chrome.kill('SIGKILL');
  if (GATE && failures.length) { console.error('\nالبوابة اتكسرت في:\n' + failures.join('\n')); process.exit(1); }
  if (GATE) console.log('\nالبوابة عدّت: صفر تمرير أفقي، صفر عنصر <٤٤px، صفر متن <١٦px.');
  process.exit(0);
})();
