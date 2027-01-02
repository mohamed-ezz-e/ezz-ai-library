// يقيس التباين في وضع التباين العالي/الليلي. usage: node mode-audit.js --base URL --mode hc|dark --pages f --widths 390,1200 --min 7
const fs=require('fs');const {spawn}=require('child_process');
const argv=process.argv.slice(2);const arg=(n,d)=>{const i=argv.indexOf('--'+n);return i>-1?argv[i+1]:d};
const PORT=Number(process.env.CDP_PORT||9391);
const BASE=(arg('base','https://ezz-library.pages.dev')).replace(/\/$/,'');
const MODE=arg('mode','hc'), MIN=Number(arg('min',7));
// (١ يناير ٢٠٢٧، main) سقف واحد كان بيخلط «فاشل حسب المعيار» بـ«ناجح بس مش مريح».
// fail = أقل من AA (4.5) وده اللي يوقف · warn = 4.5 لحد السقف الأعلى · pass = فوقه.
const FAIL_BELOW=Number(arg('fail-below',4.5));
const WIDTHS=(arg('widths','390,1200')).split(',').map(Number);
const PAGES=fs.readFileSync(arg('pages','/workspace/monitor-pages.txt'),'utf8').split('\n').map(s=>s.trim()).filter(Boolean);

// ── صدق الرقم (١ يناير ٢٠٢٧، main): الجولة اللي بتقطع ما تطلعش نسبة.
// ١) الصفحات اللي اتلمست في آخر ٢٤ ساعة تتفضّل، عشان لو الجولة قطعت تكون اتقاست.
// ٢) أي جولة تنتهي قبل آخر صف بتكتب partial=true وبتخرج بكود ٣.
// ٣) النتيجة بتتكتب في --out كاملة (overwrite)، مفيش ضمّ مع جولة أقدم.
const OUT=arg('out','');
const path=require('path');
const REPO=path.resolve(__dirname,'..');
function recentFiles(){try{const r=require('child_process').execSync("git log --since=24.hours --name-only --pretty=format: -- '*.html' '*.css'",{cwd:REPO,encoding:'utf8',stdio:['ignore','pipe','ignore']});return new Set(r.split('\n').map(x=>x.trim()).filter(Boolean))}catch(e){return new Set()}}
const RECENT=recentFiles();
const pgFile=pg=>pg.replace(/^\//,'').split('?')[0].split('#')[0];
PAGES.sort((a,b)=>{const A=RECENT.has(pgFile(a))?0:1,B=RECENT.has(pgFile(b))?0:1;return A-B});
const TOTAL=PAGES.length*WIDTHS.length;
const results=[];const started=new Date().toISOString();let done=false;
const measured=()=>results.filter(r=>typeof r.fails==='number').length;
function flush(partial){if(!OUT)return;try{fs.writeFileSync(OUT,JSON.stringify({mode:MODE,base:BASE,started,finished:new Date().toISOString(),widths:WIDTHS,total:TOTAL,measured:measured(),partial,recent:[...RECENT].slice(0,40),rows:results}))}catch(e){console.error('out write fail '+e.message)}}
function bail(sig){if(done)return;done=true;flush(true);console.log(`SUMMARY mode=${MODE} measured=${measured()}/${TOTAL} partial=yes (${sig}) recent_pages=${PAGES.filter(p=>RECENT.has(pgFile(p))).length}`);process.exit(3)}
process.on('SIGTERM',()=>bail('SIGTERM'));process.on('SIGINT',()=>bail('SIGINT'));
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const slug=u=>u.replace(/^https?:\/\//,'').replace(/[^a-z0-9]+/gi,'_');
const JS=`(()=>{const rgb=s=>{const m=(s||'').match(/rgba?\\(([^)]+)\\)/);if(!m)return null;const p=m[1].split(',').map(Number);return{r:p[0],g:p[1],b:p[2],a:p.length>3?p[3]:1}};
 const lum=c=>{const f=v=>{v/=255;return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4)};return 0.2126*f(c.r)+0.7152*f(c.g)+0.0722*f(c.b)};
 const cr=(a,b)=>{const L1=lum(a),L2=lum(b),hi=Math.max(L1,L2),lo=Math.min(L1,L2);return +((hi+0.05)/(lo+0.05)).toFixed(2)};
 const vis=e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>0&&r.height>0&&s.visibility!=='hidden'&&s.display!=='none'};
 const bgOf=el=>{let n=el;while(n&&n!==document.documentElement){const st=getComputedStyle(n);if(st.backgroundImage&&st.backgroundImage!=='none')return null;const c=rgb(st.backgroundColor);if(c&&c.a>0.5)return c;n=n.parentElement}const b=rgb(getComputedStyle(document.body).backgroundColor);return b&&b.a>0.5?b:{r:255,g:255,b:255}};
 const out=[];document.querySelectorAll('body *').forEach(e=>{if(e.children.length)return;const t=(e.textContent||'').trim();if(!t)return;if(!vis(e))return;const s=getComputedStyle(e);const fg=rgb(s.color);const bg=bgOf(e);if(!fg||!bg)return;const v=cr(fg,bg);if(v<${MIN})out.push({t:t.slice(0,24),cls:(e.className||'').toString().slice(0,24),fs:s.fontSize,fg:s.color,bg:'rgb('+bg.r+','+bg.g+','+bg.b+')',r:v,level:v<${FAIL_BELOW}?'fail':'warn'})});
 const ph=[];document.querySelectorAll('input,textarea').forEach(e=>{if(!vis(e))return;const st=getComputedStyle(e,'::placeholder');const fg=rgb(st.color);const bg=bgOf(e);if(!fg||!bg)return;const v=cr(fg,bg);if(v<${MIN})ph.push({ph:true,t:(e.placeholder||'').slice(0,20),fg:st.color,bg:'rgb('+bg.r+','+bg.g+','+bg.b+')',r:v,level:v<${FAIL_BELOW}?'fail':'warn'})});
 const all=out.concat(ph);const f=all.filter(x=>x.level==='fail').length;
 return JSON.stringify({fails:f,warns:all.length-f,items:out.slice(0,6),placeholders:ph.slice(0,3),bodyBg:getComputedStyle(document.body).backgroundColor})})()`;
(async()=>{
 const ch=spawn('/usr/bin/google-chrome',['--headless=new',`--remote-debugging-port=${PORT}`,'--disable-gpu','--no-sandbox','--hide-scrollbars',`--user-data-dir=/tmp/m${PORT}-${Date.now()}`,'about:blank'],{stdio:'ignore'});
 let v=null;for(let i=0;i<60;i++){try{v=await (await fetch(`http://127.0.0.1:${PORT}/json/version`)).json();break}catch(e){await sleep(250)}}
 if(!v){console.error('chrome fail');process.exit(2)}
 const ws=new WebSocket(v.webSocketDebuggerUrl);await new Promise(r=>ws.addEventListener('open',r));
 let id=0;const p=new Map();const ls=[];
 ws.addEventListener('message',e=>{const m=JSON.parse(e.data);if(m.id&&p.has(m.id)){p.get(m.id)(m.result);p.delete(m.id)}else if(m.method)ls.forEach(f=>f(m))});
 const send=(method,params={},sessionId)=>new Promise(r=>{const i=++id;p.set(i,r);ws.send(JSON.stringify({id:i,method,params,sessionId}))});
 const {targetId}=await send('Target.createTarget',{url:'about:blank'});
 const {sessionId}=await send('Target.attachToTarget',{targetId,flatten:true});
 const S=(m,pp)=>send(m,pp,sessionId);await S('Page.enable');await S('Runtime.enable');
 fs.mkdirSync('/tmp/modeshots',{recursive:true});
 for(const pg of PAGES){const url=/^https?:/.test(pg)?pg:BASE+pg;
  for(const w of WIDTHS){
   await S('Emulation.setDeviceMetricsOverride',{width:w,height:900,deviceScaleFactor:1,mobile:w<=600});
   const loaded=new Promise(r=>{const f=m=>{if(m.method==='Page.loadEventFired'){ls.splice(ls.indexOf(f),1);r()}};ls.push(f)});
   // نضبط الوضع زي المستخدم بالظبط: localStorage + إعادة تحميل، فيمر على paint() بتاعة a11y.js
   await S('Page.navigate',{url:url+(url.includes('?')?'&':'?')+'nocount=1'});
   await Promise.race([loaded,sleep(15000)]);await sleep(600);
   const key=MODE==='hc'?'hc':'theme', val=MODE==='hc'?'1':'dark';
   await S('Runtime.evaluate',{expression:`localStorage.setItem('ezz.a11y',JSON.stringify({${'fs:""'},theme:'${MODE==='hc'?'':'dark'}',hc:'${MODE==='hc'?'1':''}'}))`});
   const loaded2=new Promise(r=>{const f=m=>{if(m.method==='Page.loadEventFired'){ls.splice(ls.indexOf(f),1);r()}};ls.push(f)});
   await S('Page.reload',{});await Promise.race([loaded2,sleep(15000)]);await sleep(900);
   const st=await S('Runtime.evaluate',{expression:`document.documentElement.getAttribute('data-${key}')||'none'`,returnByValue:true});
   if(st.result.value!==val)console.log('   ⚠ الوضع ما اتفعّلش: '+st.result.value);
   const r=await S('Runtime.evaluate',{expression:JS,returnByValue:true});
   let d={};try{d=JSON.parse(r.result.value)}catch(e){d={error:r.result.value}}
   console.log(`${pg} @${w} [${MODE}] fails=${d.fails} bg=${d.bodyBg}`+(d.items&&d.items.length?'\n   '+d.items.map(i=>`${i.cls||i.t} ${i.fs} ${i.fg}→${i.bg} ${i.r}:1`).join('\n   '):''));
   if(d.placeholders&&d.placeholders.length)console.log('   placeholder: '+d.placeholders.map(x=>`${x.t} ${x.fg}→${x.bg} ${x.r}:1`).join(' | '));
   results.push({page:pg,width:w,mode:MODE,fails:(typeof d.fails==='number'?d.fails:null),warns:(typeof d.warns==='number'?d.warns:null),bg:d.bodyBg||null,items:(d.items||[]).slice(0,6)});
   if(w===390){const shot=await S('Page.captureScreenshot',{format:'png'});fs.writeFileSync(`/tmp/modeshots/${slug(url)}__${MODE}__${w}.png`,Buffer.from(shot.data,'base64'))}
  }}
 done=true;flush(false);
 const partial=measured()<TOTAL;
 const fails=results.reduce((a,r)=>a+(r.fails||0),0), warns=results.reduce((a,r)=>a+(r.warns||0),0);
 console.log(`SUMMARY mode=${MODE} measured=${measured()}/${TOTAL} partial=${partial?'yes':'no'} fail=${fails} warn=${warns} pass=${measured()-results.filter(r=>((r.fails||0)+(r.warns||0))>0).length} recent_pages=${PAGES.filter(p=>RECENT.has(pgFile(p))).length}`);
 ws.close();ch.kill('SIGKILL');process.exit(partial?3:0);
})();
