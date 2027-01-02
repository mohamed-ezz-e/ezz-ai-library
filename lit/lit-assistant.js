(function(){
  var D = window.LITAI || {records:[], glossary:{}, modes:{}};
  var q = document.getElementById('aiq'), out = document.getElementById('aiout'),
      mode = 'discover', go = document.getElementById('aigo'), hint = document.getElementById('aihint');
  var chips = [].slice.call(document.querySelectorAll('.ai-mode'));
  var AR = '٠١٢٣٤٥٦٧٨٩';
  function toAr(n){ return String(n).replace(/[0-9]/g, function(d){ return AR[+d]; }); }
  function norm(s){ return (s||'').toLowerCase().replace(/[أإآ]/g,'ا').replace(/[ىي]/g,'ي').replace(/ة/g,'ه').replace(/[\u064B-\u0652]/g,''); }
  chips.forEach(function(c){
    c.addEventListener('click', function(){
      mode = c.getAttribute('data-mode');
      chips.forEach(function(x){ x.setAttribute('aria-pressed', String(x === c)); });
      q.placeholder = c.getAttribute('data-ph') || q.placeholder;
      q.focus();
    });
  });
  function score(r, terms){
    var hay = norm([r.n, r.a, r.g, r.d, r.s, r.c, r.l].join(' ')), n = 0;
    terms.forEach(function(t){ if(t && hay.indexOf(t) >= 0) n += (t.length > 3 ? 2 : 1); });
    return n;
  }
  function matchRecords(text){
    var terms = norm(text).split(/[\s،,.:;؟!()«»"']+/).filter(function(t){ return t.length > 1; });
    var scored = D.records.map(function(r){ return {r:r, s:score(r, terms)}; })
      .filter(function(x){ return x.s > 0; })
      .sort(function(a,b){ return b.s - a.s; });
    return scored.slice(0, 6).map(function(x){ return x.r; });
  }
  function card(r){
    return '<article class="lcard"><div class="lc-top"><h3>'+r.n+'</h3><p class="lc-en">'+r.e+'</p></div>'+
      '<p class="lc-author">'+r.a+'</p><div class="lc-meta"><span class="chip">'+r.c+'</span>'+
      '<span class="chip">'+r.l+'</span><span class="chip">'+r.g+'</span><span class="chip '+(r.rc==='pd'?'r-pd':r.rc==='licensed'?'r-lic':r.rc==='cc'?'r-cc':'r-read')+'">'+r.rt+'</span></div>'+
      '<p class="lc-desc">'+r.d+'</p><div class="lc-links"><a class="btn read" href="'+r.u+'" target="_blank" rel="noopener noreferrer">اقرأ على المصدر</a></div></article>';
  }
  function glossary(text){
    var t = norm(text), hits = [];
    Object.keys(D.glossary).forEach(function(k){
      if (t.indexOf(norm(k)) >= 0) hits.push([k, D.glossary[k]]);
    });
    return hits;
  }
  function render(html){ out.insertAdjacentHTML('beforeend', html); }
  function ask(){
    var text = (q.value || '').trim();
    if (!text) { q.focus(); return; }
    out.innerHTML = '';
    var gl = glossary(text);
    if (gl.length) {
      render('<div class="ai-answer"><b>مصطلح أدبي:</b>\n' + gl.map(function(g){ return g[0] + ': ' + g[1]; }).join('\n') + '</div>');
    }
    var found = matchRecords(text);
    var ctx = found.map(function(r){
      return '• ' + r.n + ' — ' + r.a + ' · ' + r.c + ' · ' + r.l + ' · ' + r.g + ' · ' + r.date +
             ' · الإتاحة: ' + r.rt + ' · الرابط: ' + r.u + '\n  ' + r.d;
    }).join('\n');
    var head = '<div class="ai-answer" id="aimodel">' +
      (found.length ? 'لقيت ' + toAr(found.length) + ' مصدرًا في القسم يناسب سؤالك:' : 'مفيش مصدر في القسم يطابق سؤالك ده. جرّب كلمة أعم أو اسم دولة أو لغة.') +
      '</div>';
    render(head);
    if (found.length) render(found.map(card).join(''));
    hint.textContent = 'الإجابات مبنية على بطاقات القسم نفسها فقط — مش على معرفة عامة.';
    if (!found.length) return;
    if (!window.fetch) return;
    var box = document.getElementById('aimodel');
    box.textContent += '\n\n(جاري سؤال المساعد الذكي على نفس المصادر…)';
    fetch(D.endpoint, {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({question: text, context: ctx, section: 'lit'})
    }).then(function(r){ return r.ok ? r.json() : null; }).then(function(d){
      if (d && d.answer) box.textContent = d.answer + '\n\n— المصادر المعروضة تحت مبنية على بطاقات القسم.';
      else box.textContent = box.textContent.replace('\n\n(جاري سؤال المساعد الذكي على نفس المصادر…)', '') +
        '\n\nالمساعد الذكي مش متاح دلوقتي؛ النتائج فوق من بيانات القسم مباشرة.';
    }).catch(function(){
      box.textContent = box.textContent.replace('\n\n(جاري سؤال المساعد الذكي على نفس المصادر…)', '') +
        '\n\nالمساعد الذكي مش متاح دلوقتي؛ النتائج فوق من بيانات القسم مباشرة.';
    });
  }
  if (go) go.addEventListener('click', ask);
  if (q) q.addEventListener('keydown', function(e){ if (e.key === 'Enter') { e.preventDefault(); ask(); } });
})();
