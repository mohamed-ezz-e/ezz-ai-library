/* Visit counter for pages that don't load app.js (adawat, search-all, tasks).
   Same keys as the counter inside app.js: total, dYYYY-MM-DD, p-<page>, c-report.
   No cookies, no visitor IDs, no personal data. Add ?nocount=1 to skip counting.
   A page load only counts when the page is visible and the visitor stayed DWELL_MS (3000ms). */
(function(){try{
  if(window.__ezzCount)return;
  window.__ezzCount=1;
  if(!window.fetch)return;
  if(/(?:^|[?&])nocount=1(?:&|$)/.test(location.search))return;
  // فحوصاتنا الآلية (Lighthouse / axe / متصفح بيشتغل من غير واجهة) مش زوار.
  if(navigator.webdriver)return;
  /* مفتاحين منفصلين: h- إنسان و b- بوت (قرار main ٢٩ ديسمبر). المفتاح بيتحدد
     من user agent قبل الضربة، فمفيش رقم ملخبط بيخلط الاتنين. مفيش كوكيز ولا
     معرّف زائر ولا بيانات بتطلع بره اللي كان بيطلع أصلاً. */
  var BOT_RE=/bot|crawl|spider|slurp|headless|phantom|puppeteer|playwright|lighthouse|pingdom|gtmetrix|curl|wget|python-requests|facebookexternalhit|whatsapp|telegrambot|preview|uptime|monitor|scrap/i;
  var PREFIX=(BOT_RE.test(navigator.userAgent||"")||navigator.webdriver)?"b-":"h-";
  var b="https://abacus.jasoncameron.dev/hit/ezz-ai-library/",d=new Date(),p=function(n){return(n<10?"0":"")+n},
      k="d"+d.getFullYear()+"-"+p(d.getMonth()+1)+"-"+p(d.getDate()),
      hit=function(x){try{fetch(b+x,{cache:"no-store"});}catch(e){}};
  /* إعداد الفلتر: التحميل مايتحسبش غير لو الصفحة ظاهرة والزائر قعد DWELL_MS على الأقل.
     السبب: الفحوصات بمتصفح حقيقي وإعادة التحميل السريعة كانت بتتحسب «تحميل صفحة» وهي مش زيارة. */
  var DWELL_MS=3000;
  var countNow=function(){
    if(document.visibilityState!=="visible")return;
    hit(PREFIX+"total");hit(PREFIX+k);
    var slug=location.pathname.replace(/^.*\/ezz-ai-library\//,"").replace(/index\.html$/,"")
               .replace(/\.html$/,"").replace(/[^A-Za-z0-9]+/g,"-").replace(/^-+|-+$/g,"").toLowerCase()||"home";
    hit(PREFIX+"p-"+slug);
  };
  setTimeout(countNow,DWELL_MS);
  document.addEventListener("click",function(ev){
    var t=ev.target;
    while(t&&t!==document){
      if(t.tagName==="A"){
        var h=(t.getAttribute("href")||"").split("?")[0].split("#")[0];
        if(/(^|\/)report(\.html)?$/.test(h)){hit(PREFIX+"c-report");return;}
      }
      t=t.parentNode;
    }
  },true);
}catch(e){}})();
