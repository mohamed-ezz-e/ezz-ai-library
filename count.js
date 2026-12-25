/* Visit counter for pages that don't load app.js (adawat, search-all, tasks).
   Same keys as the counter inside app.js: total, dYYYY-MM-DD, p-<page>, c-report.
   No cookies, no visitor IDs, no personal data. Add ?nocount=1 to skip counting. */
(function(){try{
  if(window.__ezzCount)return;
  window.__ezzCount=1;
  if(!window.fetch)return;
  if(/(?:^|[?&])nocount=1(?:&|$)/.test(location.search))return;
  // فحوصاتنا الآلية (Lighthouse / axe / متصفح بيشتغل من غير واجهة) مش زوار.
  if(navigator.webdriver)return;
  var b="https://abacus.jasoncameron.dev/hit/ezz-ai-library/",d=new Date(),p=function(n){return(n<10?"0":"")+n},
      k="d"+d.getFullYear()+"-"+p(d.getMonth()+1)+"-"+p(d.getDate()),
      hit=function(x){try{fetch(b+x,{cache:"no-store"});}catch(e){}};
  hit("total");hit(k);
  var slug=location.pathname.replace(/^.*\/ezz-ai-library\//,"").replace(/index\.html$/,"")
             .replace(/\.html$/,"").replace(/[^A-Za-z0-9]+/g,"-").replace(/^-+|-+$/g,"").toLowerCase()||"home";
  hit("p-"+slug);
  document.addEventListener("click",function(ev){
    var t=ev.target;
    while(t&&t!==document){
      if(t.tagName==="A"){
        var h=(t.getAttribute("href")||"").split("?")[0].split("#")[0];
        if(/(^|\/)report(\.html)?$/.test(h)){hit("c-report");return;}
      }
      t=t.parentNode;
    }
  },true);
}catch(e){}})();
