/* الفهرس الشامل — catalog.js */
(function(){
  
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
    blocked:{t:'محجوب آليًا — بيفتح في المتصفح', c:'pill-partial'},
    down:   {t:'متوقف', c:'pill-empty'}
  };
  var TIER = {verified:'متحقق', 'legal-library':'نص كامل', checked:'رابط مفحوص'};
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
    if(!P.length){ g.innerHTML=DATA.sections.map(secCard).join(''); return; }
    g.className='pillarwrap';
    g.innerHTML=P.map(function(p){
      var tot=0, n=0;
      var cards=p.nums.map(function(k){var x=byNum[k]; if(!x) return ''; tot+=x.count; n++; return secCard(x);}).join('');
      return '<div class="pillar" id="'+p.id+'">'
        +'<div class="pillar-h"><h3>'+esc(p.title)+'</h3>'
        +'<span class="pillar-meta">'+fmt(n)+' أقسام · '+fmt(tot)+' مصدرًا</span></div>'
        +'<div class="secgrid">'+cards+'</div></div>';
    }).join('');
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
  function card(r,showSec){
    var lk=STATUS3[r.status3]||STATUS3.review;
    var sec=showSec? secByKey(r.sec):null;
    var meta=[];
    if(r.provider) meta.push('<b>'+esc(r.provider)+'</b>');
    if(r.type) meta.push(esc(r.type));
    if(r.cost && r.cost!=='unknown') meta.push(esc(r.cost_ar));
    if(r.country_ar) meta.push(esc(r.country_ar));
    if(r.lang) meta.push(esc(r.lang_ar));
    if(sec) meta.push('<a href="'+ROOT+'/s/'+sec.slug+'.html">'+esc(sec.title)+'</a>');
    var linkHtml = r.url
      ? '<a href="'+esc(r.url)+'" target="_blank" rel="noopener nofollow" title="'+esc(r.url)+'">'+esc(srcLabel(r))+'</a>'
      : '<span>النص الكامل داخل المكتبة القانونية، بلا رابط خارجي</span>';
    var more=[];
    more.push('<div><dt>الجهة المقدمة</dt><dd>'+(r.provider?esc(r.provider):'<span style="color:var(--text-gold)">لم تُسجَّل بعد</span>')+'</dd></div>');
    if(r.accr) more.push('<div><dt>الجهة والاعتماد</dt><dd>'+esc(r.accr)+'</dd></div>');
    more.push('<div><dt>الوسوم</dt><dd>'+((r.tags&&r.tags.length)?r.tags.map(function(t){return '<span class="tag">'+esc(t)+'</span>';}).join(' '):'—')+'</dd></div>');
    if(r.terms) more.push('<div><dt>التقديم والشروط</dt><dd>'+esc(r.terms)+'</dd></div>');
    if(r.rights) more.push('<div><dt>حقوق الاستخدام</dt><dd>'+esc(r.rights)+'</dd></div>');
    if(r.notes) more.push('<div><dt>ملاحظات</dt><dd>'+esc(r.notes)+'</dd></div>');
    if(r.title) more.push('<div><dt>عنوان الصفحة عند الفحص</dt><dd>'+esc(r.title)+'</dd></div>');
    if(r.sub) more.push('<div><dt>التصنيف الفرعي</dt><dd>'+esc(r.sub)+'</dd></div>');
    if(r.also&&r.also.length) more.push('<div><dt>أقسام أخرى</dt><dd>'+r.also.map(function(k){var s2=secByKey(k);return s2?('<a href="'+ROOT+'/s/'+s2.slug+'.html">'+esc(s2.title)+'</a>'):'';}).join(' · ')+'</dd></div>');
    if(r.studies_page) more.push('<div><dt>الصفحة الكاملة</dt><dd><a href="'+ROOT+'/studies/'+r.studies_page+'.html">'+esc(r.studies_title||'مكتبة الدراسات')+'</a></dd></div>');
    more.push('<div><dt>حالة البطاقة</dt><dd>'+esc(TIER[r.tier]||'')+' · آخر تحقق '+esc(ad(r.checked||''))+'</dd></div>');
    return '<article class="rec" id="'+esc(r.id)+'" data-sec="'+esc(r.sec)+'">'
      +'<div class="rec-h"><span class="rec-id">'+esc(r.id)+'</span><h3>'+esc(r.name)+'</h3></div>'
      +(r.desc?'<p class="rec-desc">'+esc(r.desc)+'</p>':'')
      +((r.notes)?'<p class="rec-note">'+esc(r.notes)+'</p>':((r.status3&&r.status3!=='works'&&r.link_detail)?'<p class="rec-note">'+esc(r.link_detail)+'</p>':''))
      +'<div class="rec-meta">'+meta.join('<span class="sep">·</span>')+'</div>'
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
      +'<div class="rec-foot">'+linkHtml+'<span class="sep">·</span><span>آخر تحقق: '+esc(ad(r.checked||''))+'</span>'+((r.status3&&r.status3!=='works')?'<span class="pill '+(r.status3==='down'?'badge-down':(r.status3==='blocked'?'badge-review':(r.status3==='recheck'?'badge-recheck':'badge-review')))+'" title="'+esc(String(r.notes||r.link_detail||'').slice(0,160))+'" aria-label="'+(r.status3==='down'?'متوقف':(r.status3==='blocked'?'محجوب آليًا':(r.status3==='recheck'?'إعادة فحص':'قيد المراجعة')))+': '+esc(String(r.notes||r.link_detail||'').slice(0,160))+'">'+(r.status3==='down'?'متوقف':(r.status3==='blocked'?'محجوب آليًا':(r.status3==='recheck'?'إعادة فحص':'قيد المراجعة')))+'</span>':'')+(r.card_required==='yes'?'<span class="pill badge-card" title="بيطلب كارت بنكي عند التسجيل">بيطلب كارت</span>':'')+(r.card_required==='no'?'<span class="pill badge-nocard" title="مش بيطلب كارت">بلا كارت</span>':'')+(r.tier_kind==='trial'?'<span class="pill badge-trial" title="تجربة مش خطة مجانية دائمة">تجربة</span>':'')+(r.link_detail?'<span class="ldet">'+esc(r.link_detail)+'</span>':'')+'</div>'
      +'<details><summary>تفاصيل البطاقة</summary><dl class="more">'+more.join('')+'</dl></details>'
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
  }

  function currentFilters(){
    return {
      q:(el('fQ')||{}).value||'',
      sec:(el('fSec')||{}).value||'',
      cost:(el('fCost')||{}).value||'',
      country:(el('fCountry')||{}).value||'',
      lang:(el('fLang')||{}).value||'',
      tag:(el('fTag')||{}).value||'',
      aud:(el('fAud')||{}).value||''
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
    ['fQ','fSec','fCost','fCountry','fLang','fTag','fAud'].forEach(function(id){
      var n=el(id); if(!n) return;
      n.addEventListener(id==='fQ'?'input':'change',renderList);
    });
    var b=el('fReset');
    if(b) b.addEventListener('click',function(){
      ['fQ','fSec','fCost','fCountry','fLang','fTag','fAud'].forEach(function(id){var n=el(id); if(n) n.value='';});
      renderList();
    });
  }

  function renderSection(){
    var s=secByKey(SECKEY); if(!s) return;
    if(el('secTitle')) el('secTitle').textContent=s.title;
    if(el('secDesc')) el('secDesc').textContent=s.desc;
    var totSec=(DATA.sections||[]).length||25;
    if(el('secNum')) el('secNum').textContent='القسم '+fmt(s.n)+' من '+fmt(totSec);
    if(el('secStats')){
      var tiles='<div class="stat"><b>'+fmt(s.count)+'</b><span>مصدرًا منشورًا</span></div>'
        +'<div class="stat"><b>'+fmt(s.verified)+'</b><span>متحقق في المكتبة</span></div>';
      if(s.checked>0) tiles+='<div class="stat"><b>'+fmt(s.checked)+'</b><span>رابط مفحوص اليوم</span></div>';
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
})();
