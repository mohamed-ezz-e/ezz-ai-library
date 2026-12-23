(function(){
  var grid=document.getElementById('litgrid'); if(!grid) return;
  var cards=[].slice.call(grid.querySelectorAll('.lcard'));
  var q=document.getElementById('lq'),fs=document.getElementById('fsub'),fc=document.getElementById('fc'),
      fl=document.getElementById('fl'),fr=document.getElementById('fr'),fa=document.getElementById('fa'),
      fd=document.getElementById('fd'),cnt=document.getElementById('lcount'),emp=document.getElementById('lempty'),
      reset=document.getElementById('freset');
  function apply(){
    var t=(q&&q.value||'').trim().toLowerCase(),n=0;
    cards.forEach(function(c){
      var ok=true;
      if(t && c.textContent.toLowerCase().indexOf(t)<0) ok=false;
      if(ok&&fs&&fs.value&&c.dataset.sub!==fs.value) ok=false;
      if(ok&&fc&&fc.value&&c.dataset.country!==fc.value) ok=false;
      if(ok&&fl&&fl.value&&c.dataset.lang!==fl.value) ok=false;
      if(ok&&fr&&fr.value&&c.dataset.rights!==fr.value) ok=false;
      if(ok&&fa&&fa.value&&c.dataset.aud!==fa.value) ok=false;
      if(ok&&fd&&fd.value){ var has=c.dataset.dl==='source'; if((fd.value==='yes')!==has) ok=false; }
      c.hidden=!ok; if(ok) n++;
    });
    var toAr=function(x){return String(x).replace(/[0-9]/g,function(d){return '٠١٢٣٤٥٦٧٨٩'[+d];});};
    if(cnt) cnt.textContent=toAr(n)+' من '+toAr(cards.length);
    if(emp) emp.hidden=n>0;
  }
  [q,fs,fc,fl,fr,fa,fd].forEach(function(el){ if(el) el.addEventListener(el.tagName==='SELECT'?'change':'input',apply); });
  if(reset) reset.addEventListener('click',function(){
    [q,fs,fc,fl,fr,fa,fd].forEach(function(el){ if(el) el.value=''; }); apply();
  });
  var p=new URLSearchParams(location.search);
  ['country:fc','lang:fl','rights:fr','sub:fs'].forEach(function(pair){
    var k=pair.split(':')[0], id=pair.split(':')[1], v=p.get(k), el=document.getElementById(id);
    if(v&&el){ el.value=v; }
  });
  apply();
})();
