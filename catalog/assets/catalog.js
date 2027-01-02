/* الفهرس الشامل — catalog.js */
(function(){
  var COST_STATE_AR = {A:'مجاني بالكامل', B:'مجاني بدون تسجيل', C:'مجاني مع تسجيل',
    D:'مجاني بحدود', E:'مفتوح المصدر', F:'مفتوح الوصول', G:'تجربة مجانية مؤقتة',
    H:'مدفوع', U:'السعر غير مؤكد — راجع الموقع'};
/* --- المشاركة: أزرار العلامات الرسمية (واتساب · تليجرام · إيميل) ---
   النسخة دي مكررة في app.js وcatalog/assets/catalog.js عن قصد: كل رينديرر بيشيل نسخته،
   زي باقي القوالب في المشروع، عشان أي أداة جديدة تاخد الأزرار أوتوماتيك من غير تعديل صفحات. */
var HAS_PAGE={};
var SHARE_BRAND = 'مكتبة عز للذكاء الاصطناعي';
function shareBlock(name, url) {
  var page; try { page = new URL(url || location.pathname, location.origin).href; } catch (e) { page = location.href; }
  var text = (name ? name + ' — ' : '') + SHARE_BRAND;
  var msg = text + '\n' + page;
  var wa = 'https://wa.me/?text=' + encodeURIComponent(msg);
  var tg = 'https://t.me/share/url?url=' + encodeURIComponent(page) + '&text=' + encodeURIComponent(text);
  var em = 'mailto:?subject=' + encodeURIComponent(text) + '&body=' + encodeURIComponent(msg);
  return '<div class="share">'
    + '<span class="share-h">شارك عبر</span>'
    + '<a class="share-btn wa" href="' + wa + '" target="_blank" rel="noopener noreferrer" aria-label="مشاركة على واتساب" title="واتساب">'
    + '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="currentColor" d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z"/></svg></a>'
    + '<a class="share-btn tg" href="' + tg + '" target="_blank" rel="noopener noreferrer" aria-label="مشاركة على تليجرام" title="تليجرام">'
    + '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="currentColor" d="M11.944 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0a12 12 0 0 0-.056 0zm4.962 7.224c.1-.002.321.023.465.14a.506.506 0 0 1 .171.325c.016.093.036.306.02.472-.18 1.898-.962 6.502-1.36 8.627-.168.9-.499 1.201-.82 1.23-.696.065-1.225-.46-1.9-.902-1.056-.693-1.653-1.124-2.678-1.8-1.185-.78-.417-1.21.258-1.91.177-.184 3.247-2.977 3.307-3.23.007-.032.014-.15-.056-.212s-.174-.041-.249-.024c-.106.024-1.793 1.14-5.061 3.345-.48.33-.913.49-1.302.48-.428-.008-1.252-.241-1.865-.44-.752-.245-1.349-.374-1.297-.789.027-.216.325-.437.893-.663 3.498-1.524 5.83-2.529 6.998-3.014 3.332-1.386 4.025-1.627 4.476-1.635z"/></svg></a>'
    + '<a class="share-btn em" href="' + em + '" aria-label="مشاركة عبر الإيميل" title="إيميل">'
    + '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><rect x="2.5" y="5" width="19" height="14" rx="2.5" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M3.2 6.4 12 13l8.8-6.6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg></a>'
    + '</div>';
}

  
function srcLabel(r){
  if(r.url_label) return r.url_label;

  var host=String(r.url||'').replace(/^https?:\/\//,'').split('/')[0].replace(/^www\./,'');
  if(HOST_LABELS[host]) return HOST_LABELS[host];
  if(/\.gov\.eg$/.test(host)) return r.provider || 'موقع حكومي مصري';
  return host;
}
var HOST_LABELS={'digital.gov.eg':'بوابة مصر الرقمية','moss.gov.eg':'وزارة التضامن الاجتماعي','moe.gov.eg':'وزارة التربية والتعليم','moj.gov.eg':'وزارة العدل','mfa.gov.eg':'وزارة الخارجية','moi.gov.eg':'وزارة الداخلية','labour.gov.eg':'وزارة العمل','egywork.labour.gov.eg':'وزارة العمل','media.mof.gov.eg':'وزارة المالية','maharatech.gov.eg':'منصة مهارات مصر','investinegypt.gov.eg':'الهيئة العامة للاستثمار والمناطق الحرة','gafi.gov.eg':'الهيئة العامة للاستثمار والمناطق الحرة','ncpd.gov.eg':'المجلس القومي للسكان','sis.gov.eg':'بوابة هيئة الاستعلامات','ar.wikisource.org':'ويكي مصدر','archive.org':'أرشيف الإنترنت','github.com':'GitHub','www.gutenberg.org':'مشروع جوتنبرج'};
var ROOT = document.body.getAttribute('data-root') || '.';
  var PAGE = document.body.getAttribute('data-page') || 'home';
  var SECKEY = document.body.getAttribute('data-section') || '';
  var DATA = null, RECS = [];

  var STATUS3 = {
    works:  {t:'يعمل', c:'pill-live'},
    review: {t:'يحتاج مراجعة', c:'pill-partial'},
    recheck:{t:'إعادة فحص', c:'pill-partial'},
    manual:{t:'متحقق يدويًا', c:'pill-partial'},
    blocked:{t:'محجوب آليًا — بيفتح في المتصفح', c:'pill-partial'},
    down:   {t:'متوقف', c:'pill-empty'}
  };
  // (١ يناير ٢٠٢٧، main) التير `verified` معناه إن الرابط بيفتح — مش إن حد راجع
  // السجل. الاسم القديم «متحقق» كان بيوعد بأكتر من اللي في البيانات، و«متحقق»
  // بقى للسجل اللي عنده رابط دليل + مقتطف + تاريخ فحص (ev_class = real).
  var TIER = {'link-ok':'رابط شغال', verified:'رابط شغال', 'legal-library':'نص كامل', checked:'رابط مفحوص'};
  var STATUS = {live:{t:'متاح',c:'pill-live'}, partial:{t:'روابط مفحوصة فقط',c:'pill-partial'}, empty:{t:'قيد التعبئة',c:'pill-empty'}};

  function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});}
  function el(id){return document.getElementById(id);}
  function fmt(n){return (n||0).toLocaleString('ar-EG');}
  function ad(x){return String(x==null?'':x).replace(/[0-9]/g,function(d){return '٠١٢٣٤٥٦٧٨٩'.charAt(+d);});}

  function load(cb){
    fetch(ROOT+'/data/catalog.json',{cache:'no-cache'}).then(function(r){
      if(!r.ok) throw new Error('HTTP '+r.status);
      return r.json();
    }).then(function(d){DATA=d;RECS=d.records;cb();}).catch(function(e){
      var m=el('recs')||el('secgrid');
      if(m) m.innerHTML='<div class="empty"><b>تعذر تحميل قاعدة البيانات</b>حدث خطأ في تحميل ملف البيانات. أعد تحميل الصفحة.</div>';
    });
  }

  function secByKey(k){for(var i=0;i<DATA.sections.length;i++){if(DATA.sections[i].key===k)return DATA.sections[i];}return null;}

  /* ---------- home ---------- */
  function renderHome(){
    var s=DATA.meta;
    if(el('statTotal')) el('statTotal').textContent=fmt((DATA.records||[]).length||s.total);
    if(el('statSections')) el('statSections').textContent=fmt(s.sections_live)+' / '+fmt((DATA.sections||[]).length||s.sections_total||26);
    if(el('statVerified')) el('statVerified').textContent=fmt(s.verified);
    if(el('statChecked')) el('statChecked').textContent=fmt(s.checked);
    var qi=el('qHome');
    if(qi){var mm=window.matchMedia('(max-width:480px)');
      var up=function(){qi.placeholder=mm.matches?'ابحث في الأقسام…':'ابحث في كل الأقسام: أداة، منحة، تشريع، خدمة…';};
      up(); if(mm.addEventListener) mm.addEventListener('change',up);}
    var g=el('secgrid'); if(!g) return;
    /* (٣١ ديسمبر ٢٠٢٦) الكروت بقت في الـHTML وقت البناء (tools/prerender_lists.py)،
       فمش بنعيد رسمها هنا: إعادة الرسم بعد التحميل كانت بتزوّد CLS على /catalog/
       لـ٠٫٣٣٣ (الميزانية ٠٫١) لأن المحتوى كله كان بينزلق. لو الحاوية فيها محتوى
       أصلًا، اللي في الـHTML هو الصح — بنكمل للجزء اللي بيعمل jumpHash بس. */
    var prerendered = g.children.length > 0;
    function secCard(x){
      var st=STATUS[x.status];
      var sub = x.count? ('<span class="cnt">'+fmt(x.count)+'</span> مصدرًا') : 'لا مصادر منشورة';
      return '<a class="sec-card" href="s/'+x.slug+'.html">'
        +'<span class="num">'+fmt(x.n)+'</span>'
        +'<h3>'+esc(x.title)+'</h3>'
        +'<p>'+esc(x.desc)+'</p>'
        +'<div class="foot">'+sub+'<span class="sep">·</span><span class="pill '+st.c+'">'+st.t+'</span></div>'
        +'</a>';
    }
    var P=(s.pillars||[]);
    var byNum={}; DATA.sections.forEach(function(x){byNum[x.n]=x;});
    if(prerendered){ /* مفيش رسم — الكروت موجودة */ }
    else if(!P.length){ g.innerHTML=DATA.sections.map(secCard).join(''); return; }
    if(!prerendered){
    g.className='pillarwrap';
    g.innerHTML=P.map(function(p){
      var tot=0, n=0;
      var cards=p.nums.map(function(k){var x=byNum[k]; if(!x) return ''; tot+=x.count; n++; return secCard(x);}).join('');
      return '<div class="pillar" id="'+p.id+'">'
        +'<div class="pillar-h"><h3>'+esc(p.title)+'</h3>'
        +'<span class="pillar-meta">'+fmt(n)+' أقسام · '+fmt(tot)+' مصدرًا</span></div>'
        +'<div class="secgrid">'+cards+'</div></div>';
    }).join('');
    }
    function jumpHash(){
      var h=(location.hash||'').slice(1); if(!h) return;
      var t=document.getElementById(h); if(t){t.scrollIntoView({block:'start',behavior:'instant'});}
    }
    setTimeout(jumpHash,0);setTimeout(jumpHash,120);
    if(!window.__hashBound){window.__hashBound=1;window.addEventListener('hashchange',jumpHash);}
  }

  function hashOpen(){
    var h=(location.hash||'').slice(1); if(!h) return;
    var t=document.getElementById(h); if(!t) return;
    var d=t.querySelector('details'); if(d) d.open=true;
    t.scrollIntoView({block:'start',behavior:'instant'});
  }

  if(!window.__hashRecBound){window.__hashRecBound=1;window.addEventListener('hashchange',function(){hashOpen();});}

  /* ---------- record card ---------- */
  // «عالمي / غير محدد» مش قيمة — بنشيل الحقل بدل ما نكتب نص بديل
  var PLACEHOLDERS={'غير محدد':1,'عالمي / غير محدد':1,'غير معروف':1,'unknown':1,'—':1,'-':1};
  function mng(x){
    var t=(x==null?'':String(x)).trim();
    if(!t) return '';
    if(PLACEHOLDERS[t] || t.indexOf('غير محدد')>-1 || t.indexOf('غير معروف')>-1) return '';
    return t;
  }
  function card(r,showSec){
    var lk=STATUS3[r.status3]||STATUS3.review;
    var sec=showSec? secByKey(r.sec):null;
    var meta=[];
    if(mng(r.provider)) meta.push('<b>'+esc(mng(r.provider))+'</b>');
    if(mng(r.type)) meta.push(esc(mng(r.type)));
    // (٢٩ ديسمبر) الشارة بتطلع من cost_state — نفس الحقل اللي بيغذّي البيانات،
    // مش من الحقل القديم. مصدرين للحقيقة على نفس البطاقة = تناقض.
    // (٣١ ديسمبر، main) قاعدة المخطط: ممنوع اعتبار مورد مجاني بدون تحقق.
    // ٦٩٤ سجل cost_state=A (مجاني بالكامل) بلا cost_evidence → البادج بيقول
    // «مجاني حسب المصدر» ولينك المصدر ظاهر في تفاصيل البطاقة. اللي عنده دليل
    // بيفضل «مجاني بالكامل».
    if(r.cost_state==='A' && !(r.cost_evidence||'').trim()){
      meta.push('مجاني حسب المصدر');
    }
    else if(r.cost_state && COST_STATE_AR[r.cost_state]) meta.push(esc(COST_STATE_AR[r.cost_state]));
    else if(r.cost && r.cost!=='unknown' && mng(r.cost_ar)) meta.push(esc(mng(r.cost_ar)));
    // (٣١ ديسمبر، main) التقييم من ١٠٠: محسوب من حقول مسجّلة بس. السجل اللي
    // معيار من الستة مالوش بيانات بيتعلّم «غير محسوب» — مفيش رقم ناقص.
    if(r.score_state==='computed' && typeof r.score==='number'){
      meta.push('<a href="'+ROOT+'/policies/score-100" title="طريقة التقييم">تقييم '+r.score+'/100'+(r.grade_ar? ' · '+esc(r.grade_ar):'')+'</a>');
    } else {
      meta.push('<a href="'+ROOT+'/policies/score-100" title="معيار من معايير التقييم مالوش بيانات لهذا السجل">غير محسوب</a>');
    }
    if(mng(r.country_ar)) meta.push(esc(mng(r.country_ar)));
    if(mng(r.lang_ar)) meta.push(esc(mng(r.lang_ar)));
    if(sec) meta.push('<a href="'+ROOT+'/s/'+sec.slug+'.html">'+esc(sec.title)+'</a>');
    if(r.peer_oa) meta.push('<span class="pill" title="محكم ومفتوح الوصول — متحقق من موقع المجلة">محكم مفتوح الوصول</span>');
    var linkHtml = r.url
      ? '<a href="'+esc(r.url)+'" target="_blank" rel="noopener nofollow" title="'+esc(r.url)+'">'+esc(srcLabel(r))+'</a>'
      : '<span>النص الكامل داخل المكتبة القانونية، بلا رابط خارجي</span>';
    var more=[];
    if(mng(r.provider)) more.push('<div><dt>الجهة المقدمة</dt><dd>'+esc(mng(r.provider))+'</dd></div>');
    if(r.accr) more.push('<div><dt>الجهة والاعتماد</dt><dd>'+esc(r.accr)+'</dd></div>');
    more.push('<div><dt>الوسوم</dt><dd>'+((r.tags&&r.tags.length)?r.tags.map(function(t){return '<span class="tag">'+esc(t)+'</span>';}).join(' '):'—')+'</dd></div>');
    // (٣١ ديسمبر) الترخيص وسبب تصنيف المجانية: يتعرضوا بس لما القيمة موجودة
    // ومعناها للزائر. قيم تقنية زي external-link / unrecorded / legacy مش ترخيص،
    // وعرضها سطر فاضي أو كود مش مفهوم — فالشارة تختفي والبطاقة تفضل متماسكة.
    var LIC_RE=/^(MIT|Apache-2\.0|GPL-3\.0|LGPL|AGPL|BSD|MPL|CC[ -]|proprietary-free)/i;
    if(r.license&&LIC_RE.test(String(r.license))) more.push('<div><dt>الترخيص</dt><dd>'+esc(r.license)+'</dd></div>');
    if(mng(r.cost_reason)) more.push('<div><dt>سبب تصنيف المجانية</dt><dd>'+esc(mng(r.cost_reason))+'</dd></div>');
    if(r.terms) more.push('<div><dt>التقديم والشروط</dt><dd>'+esc(r.terms)+'</dd></div>');
    if(r.rights) more.push('<div><dt>حقوق الاستخدام</dt><dd>'+esc(r.rights)+'</dd></div>');
    if(r.notes) more.push('<div><dt>ملاحظات</dt><dd>'+esc(r.notes)+'</dd></div>');
    if(r.title) more.push('<div><dt>عنوان الصفحة عند الفحص</dt><dd>'+esc(r.title)+'</dd></div>');
    if(r.sub) more.push('<div><dt>التصنيف الفرعي</dt><dd>'+esc(r.sub)+'</dd></div>');
    if(r.also&&r.also.length) more.push('<div><dt>أقسام أخرى</dt><dd>'+r.also.map(function(k){var s2=secByKey(k);return s2?('<a href="'+ROOT+'/s/'+s2.slug+'.html">'+esc(s2.title)+'</a>'):'';}).join(' · ')+'</dd></div>');
    if(r.studies_page) more.push('<div><dt>الصفحة الكاملة</dt><dd><a href="'+ROOT+'/studies/'+r.studies_page+'.html">'+esc(r.studies_title||'مكتبة الدراسات')+'</a></dd></div>');
    more.push('<div><dt>حالة البطاقة</dt><dd>'+esc(TIER[r.tier]||'')+' · آخر فحص للرابط '+esc(ad(r.checked||''))+'</dd></div>');
    return '<article class="rec" id="'+esc(r.id)+'" data-sec="'+esc(r.sec)+'">'
      +'<div class="rec-h"><span class="rec-id">'+esc(r.id)+'</span><h3>'+esc(r.name)+'</h3></div>'
      +(r.desc?'<p class="rec-desc">'+esc(r.desc)+'</p>':'')
      +((r.notes)?'<p class="rec-note">'+esc(r.notes)+'</p>':((r.status3&&r.status3!=='works'&&r.link_detail)?'<p class="rec-note">'+esc(r.link_detail)+'</p>':''))
      +'<div class="rec-meta">'+meta.join('<span class="sep">·</span>')
        +((r.ev_class==='no-evidence')?'<span class="sep">·</span><span class="pill pill-empty" title="'+esc(r.ev_reason||'مفيش دليل مسجّل')+'">بلا دليل</span>':'')
        +((r.ev_class==='shallow')?'<span class="sep">·</span><span class="pill pill-partial" title="'+esc(r.ev_reason||'')+'">دليل ناقص</span>':'')
        +'</div>'
      +((!r.ff&&r.terms)?'<div class="rec-ff"><b>الشروط المجانية الحقيقية:</b> '+esc(r.terms)+'</div>':'')
      +(r.ff?'<div class="rec-ff"><b>المجاني فعليًا:</b> '+esc(r.ff.free||'')
        +(r.ff.quality?' · <b>أقصى جودة/مدة:</b> '+esc(r.ff.quality):'')
        +' · <b>علامة مائية:</b> '+(r.ff.wm===true?'موجودة':r.ff.wm===false?'مفيش':'مش مذكورة')
        +' · <b>استخدام تجاري:</b> '+(r.ff.comm===true?'مسموح':r.ff.comm===false?'ممنوع':'مش مذكور')
        +(r.ff.src?' · <a href="'+esc(r.ff.src)+'" target="_blank" rel="noopener nofollow">المصدر</a>':'')
        +'</div>':'')
      +(r.alt_free?'<div class="rec-alt">'+(r.alt_free.kind==='cert'?'البديل المجاني للتعلم والتحضير: ':'البديل المجاني: ')+'<a href="'+esc(r.alt_free.u)+'" target="_blank" rel="noopener nofollow">'+esc(r.alt_free.n)+'</a>'+(r.alt_free.kind==='cert'?' — الشهادة نفسها برسوم':'')+'</div>':(r.alt_none?'<div class="rec-alt none">مفيش بديل مجاني مباشر</div>':''))
      +(r.evidence_url?'<div class="rec-arch ev"><a href="'+esc(r.evidence_url)+'" target="_blank" rel="noopener nofollow">دليل التحقق: نسخة مؤرشفة'+(r.evidence_date?' ('+esc(r.evidence_date)+')':'')+'</a> <small>بتاريخ النسخة — الأرشيف مش دليل إن الرابط شغال دلوقتي</small></div>':'')
      +(r.arch?'<div class="rec-arch"><a href="'+esc(r.arch)+'" target="_blank" rel="noopener nofollow">نسخة مؤرشفة'+(r.arch_at?' ('+esc(r.arch_at)+')':'')+'</a></div>':'')
      +'<div class="rec-foot">'+linkHtml+'<span class="sep">·</span><span>آخر فحص للرابط: '+esc(ad(r.checked||''))+'</span>'+((r.status3&&r.status3!=='works')?'<span class="pill '+(r.status3==='down'?'badge-down':(r.status3==='blocked'?'badge-review':(r.status3==='recheck'?'badge-recheck':(r.status3==='manual'?'badge-recheck':'badge-review'))))+'" title="'+esc(String(r.notes||r.link_detail||'').slice(0,160))+'" aria-label="'+(r.status3==='down'?'متوقف':(r.status3==='blocked'?'محجوب آليًا':(r.status3==='recheck'?'إعادة فحص':(r.status3==='manual'?'متحقق يدويًا':'قيد المراجعة'))))+': '+esc(String(r.notes||r.link_detail||'').slice(0,160))+'">'+(r.status3==='down'?'متوقف':(r.status3==='blocked'?'محجوب آليًا':(r.status3==='recheck'?'إعادة فحص':(r.status3==='manual'?'متحقق يدويًا':'قيد المراجعة'))))+'</span>':'')+(r.card_required==='yes'?'<span class="pill badge-card" title="بيطلب كارت بنكي عند التسجيل">بيطلب كارت</span>':'')+(r.card_required==='no'?'<span class="pill badge-nocard" title="مش بيطلب كارت">بلا كارت</span>':'')+(r.tier_kind==='trial'?'<span class="pill badge-trial" title="تجربة مش خطة مجانية دائمة">تجربة</span>':'')+(r.link_detail?'<span class="ldet">'+esc(r.link_detail)+'</span>':'')+'</div>'
      +'<details><summary>تفاصيل البطاقة</summary><dl class="more">'+more.join('')+'</dl></details>'
      +shareBlock(r.name, (HAS_PAGE[r.id] ? ('/r/' + r.id) : (ROOT + '/s/' + (sec?sec.slug:String(r.sec||'').toLowerCase()) + '.html#' + r.id)))
      +'</article>';
  }

  /* ---------- الفئة المستفيدة ----------
     كل فئة بتحوّل لمجموعة أقسام في الفهرس. الفلتر بيشتغل مع باقي الفلاتر
     (AND) ومش بيلغي أي واحد منها. */
  var AUD = {
    school:    {t:'طالب مدرسة',        sec:['EDU','CRS','ART','LANG','BOOK']},
    uni:       {t:'طالب جامعة',        sec:['UNI','EDU','GRAD','STAT','LANG','BOOK','SEC']},
    researcher:{t:'باحث',              sec:['SEC','BOOK','STAT','GRAD','UNI','LAW']},
    employee:  {t:'موظف',              sec:['MGT','GOV','FIN','CRS','LANG','DEV']},
    freelance: {t:'صاحب عمل حر',       sec:['MKT','SME','FIN','MEDIA','PROD','DEV','AI']},
    home:      {t:'ربة منزل',          sec:['HLTH','EDU','MKT','SME','FIN','ART']},
    senior:    {t:'كبير سن',           sec:['HLTH','GOV','DIS','LANG','BOOK']}
  };

  /* ---------- filters ---------- */
  function fillSelect(id,items,label){
    var s=el(id); if(!s) return;
    if(!label) label='كل الوسوم';
    s.innerHTML='<option value="">'+label+'</option>'+items.map(function(x){
      return '<option value="'+esc(x[0])+'">'+esc(x[1])+'</option>';
    }).join('');
  }
  function buildFilters(){
    var costs={},countries={},langs={};
    RECS.forEach(function(r){
      if(r.cost) costs[r.cost]=r.cost_ar||r.cost;
      if(r.country) countries[r.country]=r.country_ar||r.country;
      if(r.lang) langs[r.lang]=r.lang_ar||r.lang;
    });
    fillSelect('fCost',Object.keys(costs).map(function(k){return [k,costs[k]];}),'كل التكاليف');
    fillSelect('fCountry',Object.keys(countries).sort().map(function(k){return [k,countries[k]];}),'كل الدول');
    fillSelect('fLang',Object.keys(langs).map(function(k){return [k,langs[k]];}),'كل اللغات');
    var tags={};
    RECS.forEach(function(r){(r.tags||[]).forEach(function(t){tags[t]=(tags[t]||0)+1;});});
    var tl=Object.keys(tags).filter(function(t){return tags[t]>2;}).sort(function(a,b){return tags[b]-tags[a];}).slice(0,80);
    fillSelect('fTag',tl.map(function(t){return [t,t+' ('+fmt(tags[t])+')'];}));
    if(el('fSec')) fillSelect('fSec',DATA.sections.map(function(s){return [s.key,fmt(s.n)+'. '+s.title];}),'كل الأقسام');
    if(el('fAud')) fillSelect('fAud',Object.keys(AUD).map(function(k){return [k,AUD[k].t];}),'كل الفئات');
    // «محكم مفتوح الوصول»: الفلتر بيظهر بس لما يبقى فيه سجل متحقق واحد على الأقل
    var peerN=RECS.filter(function(r){return r.peer_oa && (!SECKEY || r.sec===SECKEY);}).length;
    var fb=document.querySelector('.filters');
    if(fb && peerN && !el('fPeer')){
      var sel=document.createElement('select');
      sel.id='fPeer'; sel.setAttribute('aria-label','محكم مفتوح الوصول');
      sel.innerHTML='<option value="">كل السجلات</option><option value="1">محكم مفتوح الوصول ('+fmt(peerN)+')</option>';
      var rst=el('fReset');
      if(rst && rst.parentNode===fb) fb.insertBefore(sel,rst); else fb.appendChild(sel);
    }
  }

  function currentFilters(){
    return {
      q:(el('fQ')||{}).value||'',
      sec:(el('fSec')||{}).value||'',
      cost:(el('fCost')||{}).value||'',
      country:(el('fCountry')||{}).value||'',
      lang:(el('fLang')||{}).value||'',
      tag:(el('fTag')||{}).value||'',
      aud:(el('fAud')||{}).value||'',
      peer:(el('fPeer')||{}).value||''
    };
  }
  function matches(r,f){
    if(SECKEY && r.sec!==SECKEY) return false;
    if(f.sec && r.sec!==f.sec) return false;
    if(f.cost && r.cost!==f.cost) return false;
    if(f.country && r.country!==f.country) return false;
    if(f.lang && r.lang!==f.lang) return false;
    if(f.tag && (r.tags||[]).indexOf(f.tag)===-1) return false;
    if(f.aud && AUD[f.aud] && AUD[f.aud].sec.indexOf(r.sec)===-1) return false;
    if(f.peer && !r.peer_oa) return false;
    if(f.q){
      var q=f.q.trim().toLowerCase();
      if(q){
        var hay=(r.name+' '+(r.en||'')+' '+(r.desc||'')+' '+(r.sub||'')+' '+(r.type||'')+' '+(r.id||'')+' '+(r.provider||'')+' '+(r.url||'')+' '+((r.tags||[]).join(' '))).toLowerCase();
        if(hay.indexOf(q)===-1) return false;
      }
    }
    return true;
  }
  function renderList(){
    var box=el('recs'); if(!box) return;
    var f=currentFilters();
    var list=RECS.filter(function(r){return matches(r,f);});
    var showSec = PAGE!=='section';
    var secEmpty = SECKEY && !RECS.some(function(r){return r.sec===SECKEY;});
    box.innerHTML = list.length
      ? list.map(function(r){return card(r,showSec);}).join('')
      : (secEmpty ? '' : '<div class="empty"><b>لا نتائج مطابقة</b>جرّب كلمة أعم أو أزل بعض الفلاتر.</div>');
    if(el('resCount')) el('resCount').textContent=fmt(list.length);
    if(PAGE==='search' && f.q && DATA.meta && DATA.meta.studies_pages){
      var qq=f.q.trim().toLowerCase();
      var sp=DATA.meta.studies_pages.filter(function(p){return (p.title+' '+p.desc).toLowerCase().indexOf(qq)>-1;});
      if(sp.length){
        box.innerHTML='<div class="spages"><b>صفحات في مكتبة الدراسات:</b> '+sp.map(function(p){
          return '<a href="'+ROOT+'/studies/'+p.slug+'.html">'+esc(p.title)+'</a>';}).join(' ')+'</div>'+box.innerHTML;
      }
    }
    setTimeout(hashOpen,0);
    if(el('resOf')) el('resOf').textContent=fmt(SECKEY? RECS.filter(function(r){return r.sec===SECKEY;}).length : RECS.length);
    if(SECKEY && el('resOf') && el('resCount') && el('resOf').textContent===el('resCount').textContent){
      var rl2=document.querySelector('.resline');
      if(rl2 && rl2.firstElementChild){ rl2.firstElementChild.innerHTML='كل الـ<b>'+el('resOf').textContent+'</b> مصدرًا في هذا القسم منشورون ومتحقَّقون'; }
    }
    if(PAGE==='search'){
      var p=new URLSearchParams();
      if(f.q)p.set('q',f.q); if(f.sec)p.set('sec',f.sec); if(f.cost)p.set('cost',f.cost);
      if(f.country)p.set('country',f.country); if(f.lang)p.set('lang',f.lang); if(f.tag)p.set('tag',f.tag); if(f.aud)p.set('aud',f.aud);
      var qs=p.toString();
      history.replaceState(null,'',qs?('?'+qs):location.pathname);
    }
  }

  function wire(){
    ['fQ','fSec','fCost','fCountry','fLang','fTag','fAud','fPeer'].forEach(function(id){
      var n=el(id); if(!n) return;
      n.addEventListener(id==='fQ'?'input':'change',renderList);
    });
    var b=el('fReset');
    if(b) b.addEventListener('click',function(){
      ['fQ','fSec','fCost','fCountry','fLang','fTag','fAud','fPeer'].forEach(function(id){var n=el(id); if(n) n.value='';});
      renderList();
    });
  }

  function renderSection(){
    var s=secByKey(SECKEY); if(!s) return;
    if(el('secTitle')) el('secTitle').textContent=s.title;
    if(el('secDesc')) el('secDesc').textContent=s.desc;
    // إجمالي الأقسام من البيانات أو من الصفحة نفسها — مش رقم مكتوب في الكود.
    // كان فيه رقم احتياطي ٢٥ مكتوب في الكود، فكان بيكدب على ٢٥ صفحة من ٢٦ (٢٩ ديسمبر ٢٠٢٦).
    var secEl=el('secNum');
    var totSec=(DATA.sections||[]).length || (secEl&&parseInt(secEl.getAttribute('data-total'),10)) || 0;
    if(secEl) secEl.textContent='القسم '+fmt(s.n)+(totSec?(' من '+fmt(totSec)):'');
    if(el('secStats')){
      var tiles='<div class="stat"><b>'+fmt(s.count)+'</b><span>مصدرًا منشورًا</span></div>'
        +'<div class="stat"><b>'+fmt(s.verified)+'</b><span>متحقق (بدليل: رابط + مقتطف + تاريخ)</span></div>';
      if(s.checked>0) tiles+='<div class="stat"><b>'+fmt(s.checked)+'</b><span>مصدر لم يُتحقق بعد</span></div>';
      if(s.pending>0) tiles+='<div class="stat"><b>'+fmt(s.pending)+'</b><span>رابط لم يُنشر بعد</span></div>';
      el('secStats').innerHTML=tiles;
    }
    if(s.key==='EDU' && DATA.meta.edu && el('secStats')){
      var e=DATA.meta.edu;
      el('secStats').innerHTML += '<div class="stat"><b>'+fmt(e.sources)+'</b><span>مصدرًا في المكتبة التعليمية</span></div>'
        + '<div class="stat"><b>'+fmt(e.books)+'</b><span>كتاب وزارة</span></div>';
    }
    var fb=document.querySelector('.filters'), rl=document.querySelector('.resline');
    if(fb) fb.hidden=(s.count===0);
    if(rl) rl.hidden=(s.count===0);
    var note=el('secNote');
    if(note){
      if(s.key==='EDU' && DATA.meta.edu){
        var e2=DATA.meta.edu;
        note.hidden=false; note.className='statusnote';
        note.innerHTML='<b>أرقام المكتبة التعليمية المنشورة:</b> '+fmt(e2.sources)+' مصدرًا و'+fmt(e2.books)+' كتاب وزارة (آخر تحديث '+esc(ad(e2.updated||''))+'). '
          +'صفحة الكتب الرسمية داخل المكتبة التعليمية تعرض '+fmt(e2.ministry_books)+' لأنها كتب الوزارة فقط، والرقم هنا كلي ويشمل كتبًا أخرى موثقة. '
          +'<a href="../edu/index.html" style="color:#1D4E89;font-weight:700">المكتبة التعليمية كاملة</a>';
        return;
      }
      if(s.status==='empty'){
        note.hidden=false; note.className='empty'; note.innerHTML='<b>هذا القسم قيد التعبئة</b>لم تُدرج فيه مصادر متحققة بعد. الوثيقة التأسيسية لا تتضمن قائمة مصادر لهذا القسم، وسيُبنى في مرحلة لاحقة بنفس القواعد: كل رابط يُفتح ويُسجَّل تاريخ فحصه قبل النشر.';
      } else if(s.pending){
        note.hidden=false; note.className='statusnote'; note.innerHTML='<b>'+fmt(s.pending)+'</b> رابطًا من الوثيقة لم يُنشر بعد لأن الفحص الآلي لم يؤكده (منع فحص أو انقطاع اتصال). تُراجع يدويًا قبل إضافتها.';
      } else { note.innerHTML=''; note.hidden=true; }
    }
  }

  load(function(){
    buildFilters();
    if(PAGE==='home') renderHome();
    if(PAGE==='section'){renderSection();}
    if(PAGE==='search'){
      var p=new URLSearchParams(location.search);
      if(el('fQ')&&p.get('q')) el('fQ').value=p.get('q');
      ['sec','cost','country','lang','tag','aud'].forEach(function(k){
        var id='f'+k.charAt(0).toUpperCase()+k.slice(1);
        if(el(id)&&p.get(k)) el(id).value=p.get(k);
      });
    }
    if(PAGE==='search'||PAGE==='section'){renderList();wire();}
  });

  /* صفحات /r/ الموجودة: نقرا المانيفست جوّه الـIIFE عشان HAS_PAGE وrenderList في النطاق */
  try{
    fetch('/r/manifest.json').then(function(r){return r.json();}).then(function(d){
      (d.records||[]).forEach(function(x){ HAS_PAGE[x.id]=true; });
      if(typeof renderList==='function') renderList();
    }).catch(function(){});
  }catch(e){}
})();
