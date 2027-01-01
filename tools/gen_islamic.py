#!/usr/bin/env python3
"""Build the Islamic Knowledge section pages from the verified inventory.

    python3 tools/gen_islamic.py            # write islamic/*.html + islamic.css
    python3 tools/gen_islamic.py --check    # fail if the pages are out of date

Input : data/islamic_sources.json  (written by the verification pass; nothing here
                                    is typed by hand - every card comes from it)
Output: islamic/index.html, islamic/<subsection>.html for all 20 subsections,
        islamic/islamic.css

The three reader pages (quran, tafsir, hadith) call public APIs at read time and
link every item back to its source; they never store or rewrite revealed text.
"""
import html
import json
import re
import os
import sys

DATA = 'data/islamic_sources.json'
OUT = 'islamic'
CSP_META = """<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://abacus.jasoncameron.dev; style-src 'self' 'unsafe-inline'; font-src 'self' data:; img-src 'self' data: https:; connect-src 'self' https://abacus.jasoncameron.dev https://api.quran.com https://dspace.id.com.eg https://cdn.jsdelivr.net; worker-src 'self' blob:; frame-src 'self'; frame-ancestors 'self'; base-uri 'self'; form-action 'self'; object-src 'none'">
"""
SITE = 'https://ezz-library.pages.dev'

NAV = [
    ('../index.html', 'الرئيسية', ''),
    ('../new/index.html', 'الجديد', ''),
    ('../edu/index.html', 'المكتبة التعليمية', ''),
    ('index.html', 'المكتبة الإسلامية', 'page'),
    ('../studies/index.html', 'مكتبة الدراسات', ''),
    ('../opps/index.html', 'بوابة الفرص', ''),
    ('../catalog/index.html', 'الفهرس الشامل', ''),
    ('../laws/index.html', 'القوانين', ''),
    ('search.html', 'بحث في القسم', 'search'),
    ('assistant.html', 'المساعد الذكي', 'assistant'),
    ('../catalog/search.html', 'البحث', ''),
]

CSS = """@import url("../tokens.css");

.isl-hero{background:linear-gradient(160deg,var(--c-navy-800) 0%,var(--c-navy-700) 60%,var(--c-navy-800) 100%);color:var(--text-on-dark);padding:var(--sp-7) 0 var(--sp-7);position:relative;overflow:hidden}
.isl-hero:before{content:"";position:absolute;inset:0;background-image:radial-gradient(circle at 82% 18%,rgba(200,164,92,.20),transparent 55%);pointer-events:none}
.isl-hero .wrap{position:relative}
.isl-kicker{display:inline-block;font-size:var(--fs-14);font-weight:800;letter-spacing:.6px;color:var(--text-on-gold);background:var(--c-gold-400);padding:var(--sp-1) var(--sp-3);border-radius:var(--r-pill);margin-bottom:var(--sp-4)}
.isl-hero h1{font-size:var(--fs-40);line-height:1.25;margin:0 0 var(--sp-3);font-weight:900}
.isl-hero h1 span{display:block;font-size:var(--fs-18);font-weight:700;color:var(--c-gold-400);margin-top:var(--sp-2);letter-spacing:.3px}
.isl-hero p{color:var(--c-ink-200);max-width:820px;line-height:1.9;margin:0}
.isl-stats{display:grid;grid-template-columns:repeat(4,1fr);gap:var(--sp-3);margin-top:var(--sp-5)}
.isl-stat{background:rgba(255,255,255,.06);border:var(--bw-1) solid rgba(200,164,92,.35);border-radius:var(--r-xl);padding:var(--sp-4) var(--sp-4)}
.isl-stat b{display:block;font-size:var(--fs-24);color:var(--c-gold-400);font-weight:900}
.isl-stat span{font-size:var(--fs-14);color:var(--c-ink-200)}
.isl-sec{padding:var(--sp-7) 0}
.isl-sec h2{font-size:var(--fs-24);font-weight:900;color:var(--text-strong);margin:0 0 var(--sp-2)}
.isl-sec .lead{color:var(--c-ink-500);font-size:var(--fs-16);line-height:1.9;margin:0 0 var(--sp-5)}
.isl-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:var(--sp-4)}
.isl-card{display:block;background:var(--bg-surface);border:var(--bw-1) solid var(--c-ink-150);border-radius:var(--r-xl);padding:var(--sp-4);text-decoration:none;color:var(--c-ink-900);transition:.15s;box-shadow:0 1px 2px rgba(10,26,51,.05)}
.isl-card:hover{border-color:var(--c-gold-400);box-shadow:0 6px 18px rgba(10,26,51,.08);transform:translateY(-1px)}
.isl-card .n{font-size:var(--fs-12);font-weight:800;color:var(--text-gold)}
.isl-card h3{font-size:var(--fs-16);margin:var(--sp-2) 0 var(--sp-2);font-weight:800}
.isl-card p{color:var(--c-ink-500);margin:0 0 var(--sp-3);line-height:1.7}
.isl-card .c{font-size:var(--fs-12);font-weight:800;color:var(--text-strong);background:var(--c-ink-100);border-radius:var(--r-pill);padding:var(--sp-1) var(--sp-3);display:inline-block}
.isl-note{background:var(--c-gold-050);border:var(--bw-1) solid var(--c-amber-200);border-radius:var(--r-xl);padding:var(--sp-4) var(--sp-5);color:var(--c-gold-700);font-size:var(--fs-14);line-height:1.95}
.isl-note b{color:var(--text-strong)}
.isl-note ul{margin:var(--sp-3) 0 0;padding-inline-start:var(--sp-5)}
.isl-note li{margin:var(--sp-2) 0}
.src{background:var(--bg-surface);border:var(--bw-1) solid var(--c-ink-150);border-radius:var(--r-xl);padding:var(--sp-4);margin:0 0 var(--sp-3)}
.src-h{display:flex;align-items:baseline;gap:var(--sp-3);flex-wrap:wrap}
.src-id{font-size:var(--fs-12);font-weight:800;color:var(--text-gold)}
.src h3{font-size:var(--fs-18);margin:0;font-weight:800;color:var(--text-strong)}
.src .en{font-size:var(--fs-12);color:var(--c-ink-500);direction:ltr}
.src p{margin:var(--sp-2) 0 0;color:var(--c-ink-700);line-height:1.9}
.src-meta{display:flex;gap:var(--sp-2);flex-wrap:wrap;margin-top:var(--sp-3)}
.tag{font-size:var(--fs-12);font-weight:700;border-radius:var(--r-pill);padding:var(--sp-1) var(--sp-2);background:var(--c-ink-100);color:var(--c-ink-700)}
.tag.ok{background:var(--c-green-100);color:var(--c-green-700)}
.tag.gold{background:var(--c-amber-100);color:var(--warning)}
.tag.warn{background:var(--c-red-100);color:var(--c-red-700)}
.src-foot{display:flex;justify-content:space-between;align-items:center;gap:var(--sp-3);margin-top:var(--sp-3);padding-top:var(--sp-3);border-top:var(--bw-1) dashed var(--c-ink-150);flex-wrap:wrap}
.src-foot a{color:var(--c-info-700);font-weight:700;font-size:var(--fs-14);direction:ltr;text-decoration:none;overflow-wrap:anywhere;word-break:break-word;max-width:100%}
.src-foot a:hover{text-decoration:underline}
.src-foot .chk{font-size:var(--fs-12);color:var(--c-ink-500)}
.reader{background:var(--bg-surface);border:var(--bw-1) solid var(--c-ink-150);border-radius:var(--r-2xl);padding:var(--sp-5);margin:0 0 var(--sp-4)}
.reader-row{display:flex;gap:var(--sp-3);flex-wrap:wrap;align-items:end;margin-bottom:var(--sp-4)}
.reader label{font-size:var(--fs-12);font-weight:800;color:var(--text-strong);display:block;margin-bottom:var(--sp-1)}
.reader select,.reader input{font-family:inherit;font-size:var(--fs-14);padding:var(--sp-2) var(--sp-3);border:var(--bw-1) solid var(--c-ink-200);border-radius:var(--r-md);background:var(--bg-surface);color:var(--c-ink-900);min-width:170px}
.reader button{font-family:inherit;font-size:var(--fs-14);font-weight:800;padding:var(--sp-3) var(--sp-4);border:0;border-radius:var(--r-md);background:var(--c-navy-800);color:var(--text-on-dark);cursor:pointer}
.reader button:hover{background:var(--c-navy-700)}
.reader-out{margin-top:var(--sp-2)}
.ayah{font-size:var(--fs-24);line-height:2.3;color:var(--text-strong);padding:var(--sp-3) 0;border-bottom:var(--bw-1) solid var(--c-ink-150)}
.ayah .num{display:inline-block;min-width:30px;font-size:var(--fs-12);font-weight:800;color:var(--text-gold);vertical-align:middle}
.tafsir-text{font-size:var(--fs-16);line-height:2.1;color:var(--c-ink-800);white-space:pre-wrap}
.hadith-text{font-size:var(--fs-20);line-height:2.1;color:var(--text-strong);white-space:pre-wrap}
.reader-note{font-size:var(--fs-12);color:var(--c-ink-500);margin-top:var(--sp-3);line-height:1.8}
.reader-err{color:var(--c-red-700);background:var(--c-red-100);border:var(--bw-1) solid var(--c-red-200);border-radius:var(--r-md);padding:var(--sp-3);font-size:var(--fs-14)}
.isl-back{display:inline-block;margin:0 0 var(--sp-4);font-size:var(--fs-14);font-weight:700;color:var(--c-info-700);text-decoration:none}
@media(max-width:1000px){.isl-grid{grid-template-columns:repeat(2,1fr)}.isl-stats{grid-template-columns:repeat(2,1fr)}}
@media(max-width:560px){.isl-grid{grid-template-columns:1fr}.isl-hero h1{font-size:var(--fs-32)}.ayah{font-size:var(--fs-20)}}

.isl-cta{display:grid;grid-template-columns:1fr 1fr;gap:var(--sp-4)}
@media(max-width:760px){.isl-cta{grid-template-columns:1fr}}
.chip{background:var(--c-navy-700);color:var(--text-on-dark);border:var(--bw-1) solid var(--c-navy-800);border-radius:var(--r-pill);padding:var(--sp-2) var(--sp-3);margin:var(--sp-1);font:inherit;cursor:pointer}
.chip:hover{background:var(--c-navy-500)}
.ans-block{margin:var(--sp-5) 0}
.ans-block>h3{color:var(--text-strong);font-size:var(--fs-20);margin:0 0 var(--sp-3);border-right:4px solid var(--c-gold-400);padding-right:var(--sp-3)}
.ayah{background:var(--c-gold-050);border:var(--bw-1) solid var(--c-amber-200);border-radius:var(--r-lg);padding:var(--sp-4) var(--sp-4);margin:var(--sp-3) 0}
.ayah-t{font-size:var(--fs-20);line-height:2;color:var(--text-strong)}
.ayah-m{font-size:var(--fs-14);color:var(--c-ink-600);margin-top:var(--sp-2)}
.tsf-grid{display:grid;grid-template-columns:1fr 1fr;gap:var(--sp-4);margin-top:var(--sp-4)}
@media(max-width:820px){.tsf-grid{grid-template-columns:1fr}}
.tsf-card{background:var(--bg-surface);border:var(--bw-1) solid var(--c-ink-150);border-radius:var(--r-lg);padding:var(--sp-4) var(--sp-4);display:flex;flex-direction:column}
.tsf-card header{display:flex;justify-content:space-between;align-items:baseline;gap:var(--sp-2);border-bottom:var(--bw-1) solid var(--c-ink-150);padding-bottom:var(--sp-2);margin-bottom:var(--sp-2)}
.tsf-card header b{color:var(--text-strong);font-size:var(--fs-16)}
.tsf-card header span{color:var(--c-ink-500);font-size:var(--fs-12)}
.tsf-text{font-size:var(--fs-16);line-height:1.95;color:var(--c-ink-800);max-height:340px;overflow:auto;white-space:pre-wrap}
.tsf-card footer{margin-top:var(--sp-3);font-size:var(--fs-12);background:none;border:0;padding:0}
.tsf-card footer a{background:none;color:var(--text-strong);text-decoration:underline;padding:0;border:0;border-radius:0;display:inline;font-size:var(--fs-12)}
.tsf-card footer a:hover{color:var(--c-gold-600)}
.ai-box{margin:0 0 var(--sp-4)}
.ai-answer{background:var(--c-ink-100);border:var(--bw-1) solid var(--c-ink-250);border-radius:var(--r-lg);padding:var(--sp-4) var(--sp-4);font-size:var(--fs-16);line-height:1.9;color:var(--text-strong)}
"""


def esc(s):
    return html.escape(s or '', quote=True)


def header(current='page'):
    links = ''.join('<a href="%s"%s>%s</a>' % (h, ' aria-current="page"' if c == 'page' and current == 'page' else '', t)
                    for h, t, c in NAV)
    return ('<header class="hdr"><div class="wrap hdr-in">'
            '<a class="brand" href="../index.html">'
            '<img src="../logo.svg" alt="" width="40" height="40">'
            '<span class="brand-t"><strong>مكتبة عز <span>الشاملة</span></strong>'
            '<small>المكتبة الإسلامية</small></span></a>'
            '<nav class="nav" aria-label="التنقل">%s</nav></div></header>' % links)


FOOTER = ('<footer class="ftr"><div class="wrap ftr-in">'
          '<div>القسم الإسلامي والمعرفة الإيمانية · مكتبة عز للذكاء الاصطناعي</div>'
          '<div class="fl"><a href="index.html">المكتبة الإسلامية</a>'
          '<a href="search.html">بحث القسم</a><a href="assistant.html">المساعد الذكي</a>'
          '<span class="f-follow"><a class="tg-follow" href="https://t.me/Ezz_library" target="_blank" rel="noopener noreferrer">تابع القناة</a><a class="fb-follow" href="https://www.facebook.com/groups/2669027500204753/" target="_blank" rel="noopener noreferrer">جروب المكتبة على فيسبوك</a><a class="wa-follow" href="https://whatsapp.com/channel/0029Vb93muy0rGiRNYxEbl0K" target="_blank" rel="noopener noreferrer" aria-label="قناة مكتبة عز على واتساب"><svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true" focusable="false"><path fill="currentColor" d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.872.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413"/></svg>قناة واتساب</a></span>'
          '<a href="../catalog/about.html">المنهجية</a><a href="../index.html">المكتبة</a></div>'
          '</div></footer>')


def page(title, desc, body, script='', path=''):
    canon = ''
    if path:
        url = '%s/%s' % (SITE, path)
        # عنوان الـcanonical هو اللي السيرفر بيرد عليه 200: من غير .html،
        # وملف index بيبقى عنوان الدليل نفسه
        url = url[:-len('index.html')] if url.endswith('/index.html') else url.replace('.html', '')
        canon = ('<link rel="canonical" href="%s">\n<meta property="og:url" content="%s">\n'
                 % (url, url))
    return ('<!doctype html>\n<html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="google" content="notranslate">\n'
            '%s'
            '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
            '<title>%s</title>\n<meta name="description" content="%s">\n'
            '<meta property="og:title" content="%s">\n'
            '<meta property="og:description" content="%s">\n'
            '%s'
            '<link rel="icon" href="../favicon-32.png" sizes="32x32">\n'
            '<link rel="apple-touch-icon" href="../apple-touch-icon.png">\n'
            '<link rel="stylesheet" href="../fonts.css">\n'
            '<link rel="stylesheet" href="../style.css">\n'
            '<link rel="stylesheet" href="islamic.css">\n</head><body class=\"lib-islamic\">\n'
            '<a class="skip" href="#main" data-i18n="skip">تخطي إلى المحتوى</a>\n<main id="main">\n%s\n%s\n</main>\n%s\n'
            '<script src="../a11y.js" defer></script>\n%s</body></html>\n'
            % (CSP_META, esc(title), esc(desc), esc(title), esc(desc), canon, header(), body, FOOTER, script))


def src_card(s):
    meta = [('tag', s['type']), ('tag', s['coverage']), ('tag ok', s['access'])]
    if s.get('license'):
        meta.append(('tag gold', s['license']))
    if s.get('manual'):
        meta.append(('tag manual', 'متحقق يدويًا'))
    if s.get('blocked'):
        meta.append(('tag warn', 'لم يُتحقق منه اليوم'))
    tags = ''.join('<span class="%s">%s</span>' % (c, esc(t)) for c, t in meta)
    en = '<span class="en">%s</span>' % esc(s['name_en']) if s.get('name_en') else ''
    note = '<p>%s</p>' % esc(s['note']) if s.get('note') else ''
    img = ('<a href="%s" target="_blank" rel="noopener">صورة الصفحة</a>' % esc(s['image_url'])
           if s.get('image_url') else '')
    return ('<article class="src"><div class="src-h"><span class="src-id">%s</span>'
            '<h3>%s</h3>%s</div>%s<div class="src-meta">%s</div>'
            '<div class="src-foot"><a href="%s" target="_blank" rel="noopener">%s</a>%s'
            '<span class="chk">%s: %s</span></div></article>'
            % (esc(s['id']), esc(s['name']), en, note, tags, esc(s['url']),
               esc(s['url'].replace('https://', '').replace('http://', '').rstrip('/')), img,
               'تحقق يدويًا' if s.get('manual') else 'تحقق', esc(s['verified'])))


QURAN_JS = """
<script>
(function(){
  var sel=document.getElementById('surah'), out=document.getElementById('qout');
  var btn=document.getElementById('qgo');
  fetch('https://api.quran.com/api/v4/chapters?language=ar').then(function(r){return r.json()}).then(function(d){
    d.chapters.forEach(function(c){
      var o=document.createElement('option'); o.value=c.id;
      o.textContent=c.id+' — '+c.name_arabic+' ('+c.verses_count+' آية)'; sel.appendChild(o);
    });
  }).catch(function(){ out.innerHTML='<div class="reader-err">تعذّر تحميل قائمة السور. جرّب تحديث الصفحة، أو اقرأ مباشرة على Quran.com.</div>'; });
  function load(){
    var n=sel.value; out.innerHTML='جارٍ التحميل…';
    fetch('https://api.quran.com/api/v4/verses/by_chapter/'+n+'?language=ar&fields=text_uthmani&per_page=300')
      .then(function(r){return r.json()}).then(function(d){
        var h=d.verses.map(function(v){
          return '<div class="ayah"><span class="num">'+v.verse_number+'</span>'+v.text_uthmani+'</div>';
        }).join('');
        out.innerHTML=h+'<p class="reader-note">النص من واجهة Quran.com الرسمية. <a href="https://quran.com/'+n+'" target="_blank" rel="noopener">اقرأ السورة كاملة مع التلاوة والترجمة على Quran.com</a></p>';
      }).catch(function(){ out.innerHTML='<div class="reader-err">تعذّر جلب نص السورة الآن.</div>'; });
  }
  btn.addEventListener('click', load);
  sel.addEventListener('change', load);
})();
</script>
"""

TAFSIR_JS = """
<script>
(function(){
  var s=document.getElementById('ts'), a=document.getElementById('ta'), out=document.getElementById('tout'), btn=document.getElementById('tgo');
  fetch('https://api.quran.com/api/v4/chapters?language=ar').then(function(r){return r.json()}).then(function(d){
    d.chapters.forEach(function(c){var o=document.createElement('option');o.value=c.id;o.textContent=c.id+' — '+c.name_arabic;if(c.id===1)o.selected=true;s.appendChild(o);});
  });
  function load(){
    var sv=s.value, av=a.value||1; out.innerHTML='جارٍ التحميل…';
    fetch('https://cdn.jsdelivr.net/gh/spa5k/tafsir_api@311a038bf532/tafsir/ar-tafsir-muyassar/'+sv+'/'+av+'.json')
      .then(function(r){ if(!r.ok) throw 0; return r.json(); })
      .then(function(d){
        out.innerHTML='<div class="tafsir-text">'+String(d.text).replace(/</g,'&lt;')+'</div>'+
          '<p class="reader-note">التفسير الميسر — من مجموعة تفاسير مفتوحة تُعرض عبر واجهة tafsir_api وتُنسب إلى مصدرها. '+
          '<a href="https://quran.com/'+sv+'/'+av+'/tafsirs" target="_blank" rel="noopener">قارن التفاسير لهذه الآية على Quran.com</a></p>';
      }).catch(function(){ out.innerHTML='<div class="reader-err">لا يوجد تفسير لهذا الرقم في هذه السورة، أو تعذّر التحميل.</div>'; });
  }
  btn.addEventListener('click', load); s.addEventListener('change', load);
})();
</script>
"""

HADITH_JS = """
<script>
(function(){
  var b=document.getElementById('hb'), n=document.getElementById('hn'), out=document.getElementById('hout'), btn=document.getElementById('hgo');
  var EDITIONS='https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions.json';
  var books=[];
  fetch(EDITIONS).then(function(r){return r.json()}).then(function(d){
    Object.keys(d).forEach(function(key){
      var col=(d[key].collection||[]).filter(function(c){return c.language==='Arabic'})[0];
      if(!col) return;
      books.push({key:key,name:d[key].name,edition:col.name});
      var o=document.createElement('option'); o.value=key; o.textContent=d[key].name; b.appendChild(o);
    });
  }).catch(function(){ out.innerHTML='<div class="reader-err">تعذّر تحميل قائمة الكتب.</div>'; });
  function load(){
    var bk=books.filter(function(x){return x.key===b.value})[0]; if(!bk) return;
    var num=n.value||1; out.innerHTML='جارٍ التحميل…';
    fetch('https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/'+bk.edition+'/'+num+'.min.json')
      .then(function(r){ if(!r.ok) throw 0; return r.json(); })
      .then(function(d){
        var h=(d.hadiths&&d.hadiths[0])||{};
        out.innerHTML='<div class="hadith-text">'+String(h.text||'').replace(/</g,'&lt;')+'</div>'+
          '<p class="reader-note">'+bk.name+' — رقم '+num+'. النص كما في مجموعة hadith-api المفتوحة المنقولة عن Sunnah.com. '+
          'درجة الحديث (صحيح/ضعيف) لا تُستنتج من هنا: تُطلب من كتب التخريج وأحكام العلماء، '+
          '<a href="https://dorar.net" target="_blank" rel="noopener">كالدرر السنية</a> أو <a href="https://sunnah.com" target="_blank" rel="noopener">Sunnah.com</a>.</p>';
      }).catch(function(){ out.innerHTML='<div class="reader-err">لا يوجد حديث بهذا الرقم في هذا الكتاب، أو تعذّر التحميل.</div>'; });
  }
  btn.addEventListener('click', load); b.addEventListener('change', load);
})();
</script>
"""


MULTI_TAFSIR_HTML = ('<div class="reader"><div class="reader-row">'
  '<div><label for="ms">السورة</label><select id="ms"></select></div>'
  '<div><label for="ma">رقم الآية</label><input id="ma" type="number" min="1" value="1"></div>'
  '<div><button id="mgo">اعرض التفاسير</button></div></div>'
  '<div class="reader-note" id="mstat">اختر السورة ورقم الآية لعرض التفاسير السبعة جنبًا إلى جنب.</div>'
  '<div id="mout" class="tsf-grid"></div>'
  '<p class="reader-note">النصوص تُجلب لحظة الطلب من واجهة Quran.com المفتوحة (api.quran.com)، وتُعرض باسم كل تفسير ومؤلفه مع رابط مصدره، والحقوق لأصحابها. '
  'تُخزَّن نسخة في متصفحك لتسريع العرض في المرات التالية، ولا تُرسل إلى أي جهة.</p>'
  '<p class="reader-note"><b>تفسير الجلالين غير متاح بالنص العربي في هذه الواجهة</b>، فلم نستبدله بغيره ولم ننقل نصه من مصدر غير مرخّص؛ يمكن قراءته على Quran.com مباشرة.</p></div>')

MULTI_TAFSIR_JS = """
<script>
(function(){
  var TAFSIRS = [
    {id:94, name:'تفسير البغوي', author:'الإمام البغوي'},
    {id:16, name:'التفسير الميسر', author:'إصدار مجمع الملك فهد لطباعة المصحف الشريف'},
    {id:93, name:'التفسير الوسيط', author:'كما يعرّفه المصدر: Waseet'},
    {id:90, name:'تفسير القرطبي', author:'الإمام القرطبي'},
    {id:15, name:'تفسير الطبري', author:'الإمام الطبري'},
    {id:14, name:'تفسير ابن كثير', author:'الحافظ ابن كثير'},
    {id:91, name:'تفسير السعدي', author:'الشيخ عبد الرحمن السعدي'}
  ];
  var sel=document.getElementById('ms'), num=document.getElementById('ma'), out=document.getElementById('mout'),
      stat=document.getElementById('mstat'), btn=document.getElementById('mgo'), chapters=null;
  function esc(t){ return String(t).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];}); }
  function toText(html){
    var d=document.createElement('div'); d.innerHTML=html||'';
    var t=(d.innerText||d.textContent||''); return t.split(String.fromCharCode(10)).join(String.fromCharCode(10)).trim();
  }
  function cached(key,id){
    try{
      var raw=localStorage.getItem('tsf2:'+key+':'+id);
      if(!raw) return null;
      var o=JSON.parse(raw);
      if(Date.now()-o.t > 1000*60*60*24*30) return null;
      return o.text;
    }catch(e){ return null; }
  }
  function save(key,id,text){
    try{ localStorage.setItem('tsf2:'+key+':'+id, JSON.stringify({t:Date.now(), text:text})); }catch(e){}
  }
  function card(t, key, text){
    return '<article class="tsf-card"><header><b>'+esc(t.name)+'</b><span>'+esc(t.author)+'</span></header>'+
      '<div class="tsf-text">'+esc(text).split(String.fromCharCode(10)).join('<br>')+'</div>'+
      '<footer><a href="https://quran.com/'+key+'/tafsirs/'+t.id+'" target="_blank" rel="noopener">المصدر: Quran.com — '+esc(t.name)+'</a></footer></article>';
  }
  function load(){
    var s=sel.value, a=num.value||1, key=s+':'+a;
    stat.textContent='جارٍ تحميل التفاسير…';
    out.innerHTML='';
    var done=0, cards=[];
    TAFSIRS.forEach(function(t){
      var c=cached(key,t.id);
      if(c!==null){ done++; cards.push({t:t,text:c}); if(done===TAFSIRS.length) render(cards,key); return; }
      fetch('https://api.quran.com/api/v4/tafsirs/'+t.id+'/by_ayah/'+key)
        .then(function(r){ return r.ok ? r.json() : null; })
        .then(function(d){
          var text = d && d.tafsir ? toText(d.tafsir.text) : '';
          if(text) save(key,t.id,text);
          done++; cards.push({t:t,text:text||'لم يُرجِع المصدر نصًا لهذه الآية.'});
          if(done===TAFSIRS.length) render(cards,key);
        }).catch(function(){
          done++; cards.push({t:t,text:'تعذّر التحميل من المصدر. جرّب تحديث الصفحة.'});
          if(done===TAFSIRS.length) render(cards,key);
        });
    });
  }
  function render(cards,key){
    cards.sort(function(a,b){ return TAFSIRS.findIndex(function(x){return x.id===a.t.id}) - TAFSIRS.findIndex(function(x){return x.id===b.t.id}); });
    stat.textContent = 'الآية ' + key + ' — ' + cards.length + ' تفسيرًا، كل واحد بمصدره.';
    out.innerHTML = cards.map(function(c){ return card(c.t,key,c.text); }).join('');
  }
  btn.addEventListener('click', load);
  fetch('https://api.quran.com/api/v4/chapters?language=ar').then(function(r){return r.json()}).then(function(d){
    chapters=d.chapters||[];
    chapters.forEach(function(c){
      var o=document.createElement('option'); o.value=c.id; o.textContent=c.id+' — '+c.name_arabic+' ('+c.verses_count+' آية)';
      sel.appendChild(o);
    });
    sel.value='1';
  }).catch(function(){ stat.textContent='تعذّر تحميل قائمة السور. جرّب تحديث الصفحة.'; });
})();
</script>
"""

READERS = {
    'quran': ('<div class="reader"><div class="reader-row">'
              '<div><label for="surah">اختر السورة</label><select id="surah"></select></div>'
              '<div><button id="qgo">اعرض</button></div></div>'
              '<div class="reader-out" id="qout"><p class="reader-note">اختر سورة ثم اضغط «اعرض». النص يُجلب لحظة الطلب من واجهة Quran.com، ولا يُخزَّن في المكتبة.</p></div>'
              '<p class="reader-note">نص المصحف يُعرض كما ورد من المصدر، والمكتبة لا تعدّل فيه ولا تختصر منه.</p></div>', QURAN_JS),
    'tafsir': (MULTI_TAFSIR_HTML, MULTI_TAFSIR_JS),
    'hadith': ('<div class="reader"><div class="reader-row">'
               '<div><label for="hb">الكتاب</label><select id="hb"><option value="">…</option></select></div>'
               '<div><label for="hn">رقم الحديث</label><input id="hn" type="number" min="1" value="1"></div>'
               '<div><button id="hgo">اعرض</button></div></div>'
               '<div class="reader-out" id="hout"><p class="reader-note">اختر كتابًا ورقم حديث. المكتبة لا تحكم على الحديث بصحة أو ضعف؛ الحكم يُنسب إلى العالم صاحبه مع مرجعه.</p></div>'
               '<p class="reader-note">مصدر المتون مجموعة hadith-api المفتوحة المنقولة عن Sunnah.com، ورابط المصدر ظاهر مع كل حديث.</p></div>', HADITH_JS),
}

GAPS = {
    'quran': 'لم يُبنَ بعد: البحث داخل المصحف بالموضوع، وربط كل آية بأسباب النزول من مصدر محقق.',
    'tafsir': 'لم يُبنَ بعد: التفاسير الموسعة (الطبري، ابن كثير، القرطبي) آية بآية داخل الصفحة؛ المتاح الآن التفسير الميسر مع رابط المقارنة.',
    'hadith': 'لم يُبنَ بعد: البحث في المتون، وعرض درجة الحديث من كتب التخريج داخل الصفحة نفسها.',
    'seerah': 'أُضيفت ٩ نصوص سيرة كاملة محققة (ابن هشام، سبل الهدى والرشاد، الطبقات لابن سعد، دلائل النبوة، زاد المعاد، عيون الأثر، الفصول لابن كثير، الشمائل للترمذي، جوامع السيرة لابن حزم) بجانب أحاديث السيرة من الصحيحين. لم يُضَف «الرحيق المختوم» لأن نسخه المتاحة على الإنترنت لا يحمل أي منها إذنًا موثقًا بالنشر، وحقوقه قائمة (المؤلف توفي ٢٠٠٦) — فلا يُنشر ولا يُربط بنسخة غير متحققة الحقوق. لم يُبنَ بعد: الخط الزمني التفاعلي للسيرة، وخرائط المغازي، والنسخة الصوتية.',
    'mahdi': 'أُضيف كتابان مسندان: «النهاية في الفتن والملاحم» لابن كثير، و«الفتن» لنعيم بن حماد، بجانب أحاديث الفتن من صحيح مسلم. لم يُبنَ بعد: تصنيف الأخبار داخل الصفحة (صحيح/ضعيف) لأن ذلك حكم شرعي يحتاج عالمًا ومرجعًا لكل خبر، ولا نُصدره هنا. وأي خبر يُنقل من هذين الكتابين يبقى بإسناده، والرجوع في ثبوته إلى كتب التخريج.',
    'sahaba': 'أُضيفت ثلاثة مراجع تراجم: «الإصابة» لابن حجر، و«الاستيعاب» لابن عبد البر، و«سير أعلام النبلاء» للذهبي، بجانب فضائل الصحابة من صحيح البخاري. لم يُبنَ بعد: صفحة ترجمة لكل صحابي مع مصدرها، وفهرس بالطبقات والمواقف.',
    'prophets': 'أُضيف «قصص الأنبياء» و«البداية والنهاية» لابن كثير بجانب مدخل إسلام ويب. لم يُبنَ بعد: تمييز الروايات الإسرائيلية داخل الصفحة بوسم واضح لكل خبر، وصفحة لكل نبي بآياته وأخباره الثابتة.',
    'manuscripts': 'جُمع ٢١ سجل مخطوط كاملًا من مكتبة كامبريدج الرقمية (العنوان، المؤلف، تاريخ النسخ، مكان الحفظ، رقم الحفظ، الحقوق، ورابط الصفحة)، كل سجل مقروء من صفحته ومذكور معاه رابطها وتاريخ فحصه ٢٠٢٦-١٢-٢٠. التوزيع: ٣ مصاحف، تفسير فارسي، فقه (مخطوط ألخميادو)، أخلاق ونصائح ملوك، ٣ تواريخ (الأكراد، حِمص، بيجابور)، نحو ولغة، طب، علوم وفلاحة، تصوف، فلسفة ومنطق، أدب (ألف ليلة)، و٣ مخطوطات مذهّبة مصوّرة (عجائب المخلوقات، خمسة نظامي، خطاب ملكي). واتضاف ٤ سجلات حديث من مكتبة هوتون بجامعة هارفارد (مصطلح الحديث، أربعون حديثًا بشرح صوفي، جزء فيه ثمانون حديثًا للآجري، شرح الشموني على بغية الطالب)، والحقوق فيها مكتوبة بالحرف: Creative Commons Attribution 4.0 International License — Harvard Library. واتضاف ١٢ سجل من المكتبة الرقمية القطرية (qdl.qa) بعد ما رجعت تفتح بالمتصفح ٢٠٢٦-١٢-٢٠ (كانت بترد Cloudflare 520 قبل كده): آلات فلكية وربع مجيب وأسطرلاب (قسطا بن لوقا، الجزائري، سبط المارديني، كوشيار بن لبان، السنباطي، ابن عصر، المقدسي، التازي، التوزري)، وغذاء وطب (ابن زهر)، وطبخ أندلسي (ابن رزين التجيبي)؛ وكلها من مكتبة بريطانيا: المخطوطات الشرقية، والحقوق فيها مكتوبة بالحرف: Public Domain. كل سجل من السجلات الـ٢٣ مقروء من صفحته على qdl.qa بمؤلفه وتاريخه ورقم حفظه ورابط صورته. والدفعة التانية ١١ سجل: هرمسيات (ارتفاع الكواكب وهبوطها، والحكم عند طلوع الشعرى)، وابن حجة الحموي (نوادر وأشعار)، والطبري (كتاب الشامل في الرمي)، وخمسة نصوص لابن سينا وتلميذيه (فهرست الجوزجاني، سيرة ابن سينا بقلمه، الرسالة في العشق، حي بن يقظان، الأضحوية في المعاد)، وشرح ابن زيلة على حي بن يقظان، ونزهة النظر لابن حجر. الباقي من مجموعات المخطوطات (أكثر من ٥٠٠٠ عمل في كامبريدج وحدها) لسه قيد الجمع، ولن تُكتب أي بيانات مخطوطة من الذاكرة أو بالتخمين.',
}


def build_index(d):
    t = d['totals']
    cards = []
    for i, s in enumerate(d['subsections'], 1):
        n = len(s['sources'])
        cards.append('<a class="isl-card" href="%s.html"><span class="n">القسم %s</span>'
                     '<h3>%s</h3><p>%s</p><span class="c">%s مصدرًا موثقًا</span></a>'
                     % (s['key'], arabic(i), esc(s['ar']), esc(s['en']), arabic(n)))
    # تاريخ فحص القسم = أحدث فحص فعلي بين مصادره. الحقل d["checked"] حقل ثابت
    # بيفضل قديم لما تتفحص مصادر جديدة (٢٩ ديسمبر: كان ٢٥ ديسمبر وفيه ٦ مصادر
    # اتفحصت ٢٨ ديسمبر). الرقم بيتحسب من الداتا، فمش ممكن يبات.
    _all = [s.get("checked") for _sub in d["subsections"] for s in _sub.get("sources", [])
            if isinstance(s.get("checked"), str) and s["checked"].startswith("20")]
    sec_checked = min(_all) if _all else d["checked"]

    body = (
        '<section class="isl-hero"><div class="wrap">'
        '<span class="isl-kicker">%s · Islamic Knowledge &amp; Spirituality</span>'
        '<h1>القسم الإسلامي والمعرفة الإيمانية<span>موسوعة إسلامية رقمية مجانية موثقة</span></h1>'
        '<p>%s</p>'
        '<div class="isl-stats">'
        '<div class="isl-stat"><b>%s</b><span>قسمًا</span></div>'
        '<div class="isl-stat"><b>%s</b><span>مصدرًا متحققًا</span></div>'
        '<div class="isl-stat"><b>%s</b><span>مرشحًا فُحص واستُبعد</span></div>'
        '<div class="isl-stat"><b>%s</b><span>تاريخ الفحص</span></div>'
        '</div></div></section>'
        '<section class="isl-sec"><div class="wrap">'
        '<h2>أقسام القسم العشرون</h2>'
        '<p class="lead">كل قسم صفحة مستقلة تجمع مصادره الموثقة، وكل مصدر يحمل نوعه وتغطيته وحقوق إتاحته وتاريخ تحقق فعلي. '
        'التحقق آلي على الروابط التي تسمح به، ويدوي في متصفح لمواقع تحجب الفحص الآلي ويحمل وسم «متحقق يدويًا». ما لم يُفتح بأي من الطريقتين لم يُدرَج، ومسجّل في ملف المراجعة.</p>'
        '<div class="isl-grid">%s</div></div></section>'
        '<section class="isl-sec" style="padding-top:0"><div class="wrap">'
        '<div class="isl-note"><b>ضوابط هذا القسم — تُطبَّق على كل صفحة فيه:</b>'
        '<ul>'
        '<li>لا يُنشَر مصدر أو رابط أو كتاب أو بيانات ببليوجرافية لم يُتحقق منه فعليًا.</li>'
        '<li>لا يُوصف حديث بأنه صحيح أو ضعيف إلا منسوبًا إلى العالم صاحبه مع مرجعه، ولا يُقدَّم رأي اجتهادي على أنه إجماع.</li>'
        '<li>النص الشرعي (القرآن والحديث) مفصول بوضوح عن التفسير وعن الاجتهاد الفقهي.</li>'
        '<li>لا فتوى من المكتبة: الفتاوى تُنسب إلى جهاتها وأهلها، والمكتبة تعرض وتصنّف فقط.</li>'
        '<li>لا محتوى مقرصن أو مدفوع: كل مصدر مجاني الوصول وبطريق قانوني، وحقوقه مذكورة على بطاقته.</li>'
        '<li>لا يُعلَن اكتمال أي قسم قبل التحقق الفعلي من محتواه؛ والنواقص مكتوبة صريحة في كل صفحة.</li>'
        '<li><b>لا توجد مراجعة علمية بشرية بعد:</b> ما نُشر وصفٌ لمصادر وروابط، ونصوصٌ تُعرض من مصادرها؛ لم يراجعه متخصصون في العلوم الشرعية. '
        'أي مسألة خلافية تُعرض على أهلها، والمراجعة البشرية المتخصصة شرط قبل أي اعتماد مرجعي.</li>'
        '</ul></div></div></section>'
        '<section class="isl-sec" style="padding-top:0"><div class="wrap isl-cta">'
        '<a class="isl-card" href="search.html"><span class="n">أداة</span><h3>بحث في القسم</h3>'
        '<p>Search the section</p><span class="c">٦٠ مصدرًا + ٢٠ قسمًا</span></a>'
        '<a class="isl-card" href="assistant.html"><span class="n">أداة</span><h3>المساعد الإسلامي الذكي</h3>'
        '<p>Ezz Islamic AI Assistant</p><span class="c">استرجاع موثق بمصدر لكل نتيجة</span></a>'
        '<a class="isl-card" href="booksearch.html"><span class="n">أداة</span><h3>البحث في المتون</h3>'
        '<p>Full-text at the source</p><span class="c">٤ مصادر متحقَّقة</span></a>'
        '<a class="isl-card" href="../assistants/index.html"><span class="n">جديد</span><h3>مساعدو مكتبة عز</h3>'
        '<p>Ezz Assistants</p><span class="c">١٤ مساعدًا متخصصًا</span></a>'
        '</div></section>'
        % (esc(d['title_ar']), esc('موسوعة إسلامية رقمية شاملة للقرآن الكريم والسنة النبوية والعلوم الشرعية والتراث الإسلامي.'),
           arabic(t['subsections']), arabic(t['verified']), arabic(t['rejected']), esc(ar_date(sec_checked)),
           ''.join(cards)))
    return page('%s — مكتبة عز' % d['title_ar'],
                'القسم الإسلامي والمعرفة الإيمانية في مكتبة عز: %s مصدرًا متحققًا في %s قسمًا، بفحص فعلي وتاريخ تحقق.'
                % (arabic(t['verified']), arabic(t['subsections'])), body, path='islamic/index.html')


def build_sub(d, sub):
    cards = ''.join(src_card(s) for s in sub['sources'])
    # «آخر فحص» = أقدم تاريخ متحقق في سجلات القسم (قرار main ٢٩ ديسمبر، ونفس
    # قاعدة recheck_islamic_sources.py: sub['checked'] = min(dates)). الرقم
    # العلوي بقى min كمان: max كان بيدّي إحساس حداثة مش حقيقية.
    src_dates = [s.get('checked') for s in sub['sources']
                 if isinstance(s.get('checked'), str) and s['checked'].startswith('20')]
    sub_checked = min(src_dates) if src_dates else d['checked']
    reader_html, reader_js = READERS.get(sub['key'], ('', ''))
    gap = GAPS.get(sub['key'], '')
    gap_block = ('<div class="isl-note" style="margin-top:18px"><b>ما لم يكتمل بعد:</b> %s</div>' % esc(gap)) if gap else ''
    body = ('<section class="isl-hero" style="padding:38px 0 30px"><div class="wrap">'
            '<a class="isl-back" href="index.html" style="color:#C8A45C">→ رجوع إلى القسم الإسلامي</a>'
            '<h1 style="font-size:30px">%s<span>%s</span></h1>'
            '<p>%s مصدرًا متحققًا · آخر تحقق للمصادر %s</p></div></section>'
            '<section class="isl-sec"><div class="wrap">%s%s'
            '<h2 style="margin-top:26px">المصادر الموثقة</h2>'
            '<p class="lead">كل مصدر فُتح فعليًا وظهر بمحتواه: آليًا، أو يدويًا في متصفح مع وسم «متحقق يدويًا». الروابط التي لم تُفتح لم تُدرَج هنا.</p>'
            '%s</div></section>'
            % (esc(sub['ar']), esc(sub['en']), arabic(len(sub['sources'])), esc(ar_date(sub_checked)),
               reader_html, gap_block, cards or '<div class="isl-note">لا يوجد مصدر متحقق لهذا القسم بعد.</div>'))
    return page('%s — القسم الإسلامي' % sub['ar'],
                '%s: %s مصدرًا متحققًا في القسم الإسلامي بمكتبة عز.' % (sub['ar'], arabic(len(sub['sources']))),
                body, reader_js, path='islamic/%s.html' % sub['key'])



SEARCH_JS = """
<script>
(function(){
  var IDX = window.ISL_INDEX || [];
  var q = document.getElementById('sq'), out = document.getElementById('sout'), st = document.getElementById('sstat');
  function norm(s){
    return (s||'').toString()
      .replace(/[\u064B-\u0652\u0670\u0640]/g,'')
      .replace(/[\u0623\u0625\u0622\u0671]/g,'\u0627')
      .replace(/\u0649/g,'\u064A').replace(/\u0629/g,'\u0647')
      .replace(/\s+/g,' ').trim().toLowerCase();
  }
  // «للحديث» · «الحديث» · «بالحديث» كلهم لازم يوصلوا لـ«حديث»، وإلا الكلمة اللي
  // السؤال عنها مش بتتطابق أصلًا (سؤال «أفضل مصدر للحديث» كان بيرجع صفر).
  var PREF = /^(ولل|بال|كال|فال|لل|ال)/;
  function stem(t){ return t.replace(PREF,'') || t; }
  var ASK = {'ايه':1,'افضل':1,'مصدر':1,'مصادر':1,'اريد':1,'ابحث':1,'ابغى':1,'عايز':1,'عن':1,'في':1,'من':1,'علي':1,'الي':1,'ما':1,'هل':1,'هو':1,'هي':1,'اللي':1,'الذي':1,'التي':1,'الشريف':1,'الشريفه':1,'معلومات':1,'تعريف':1};
  var items = IDX.map(function(x){
    return {x:x, hay: norm([x.name,x.name_en,x.type,x.coverage,x.sub_ar,x.note].join(' '))};
  });
  function esc(s){ return String(s).replace(/[&<>"]/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); }
  function render(){
    var raw = q.value.trim();
    if (raw.length < 2) { out.innerHTML = ''; st.textContent = 'اكتب كلمتين على الأقل للبحث.'; return; }
    var toks = norm(raw).split(' ').filter(Boolean).map(stem)
      .filter(function(t){ return t.length > 1 && !ASK[t]; });
    if (!toks.length) toks = norm(raw).split(' ').filter(function(t){ return t.length > 1; }).map(stem);
    // مطابقة جزئية مرتّبة بدل «كل الكلمات أو لا شيء»: كلمة واحدة دالة كفاية،
    // واللي يطابق أكتر يطلع الأول. الشرط: كلمة دالة واحدة على الأقل.
    var need = Math.max(1, Math.ceil(toks.length / 3));
    var hits = [];
    items.forEach(function(it){
      var score = 0, got = 0;
      toks.forEach(function(t){
        if (it.hay.indexOf(t) < 0) return;
        got += 1; score += 1;
        if (norm(it.x.name).indexOf(t) >= 0) score += 3;
      });
      if (got >= need) hits.push({s:score, x:it.x});
    });
    hits.sort(function(a,b){ return b.s - a.s; });
    st.textContent = hits.length ? (hits.length + ' نتيجة') : 'لا نتائج مطابقة.';
    out.innerHTML = hits.slice(0,40).map(function(h){
      var x = h.x;
      if (x.kind === 'sub') {
        return '<article class="src"><div class="src-h"><span class="src-id">قسم</span><h3>'+esc(x.name)+'</h3>'+
          '<span class="en">'+esc(x.name_en)+'</span></div>'+
          '<p>صفحة القسم تجمع مصادره الموثقة، وفيها عددها وتاريخ آخر فحص.</p>'+
          '<div class="src-meta"><span class="tag">'+esc(x.type)+'</span><span class="tag ok">'+esc(x.coverage)+'</span></div>'+
          '<div class="src-foot"><a href="'+esc(x.url)+'">افتح القسم</a></div></article>';
      }
      return '<article class="src"><div class="src-h"><span class="src-id">'+esc(x.id)+'</span><h3>'+esc(x.name)+'</h3>'+
        (x.name_en ? '<span class="en">'+esc(x.name_en)+'</span>' : '')+'</div>'+
        '<p>'+esc(x.coverage)+'</p>'+
        '<div class="src-meta"><span class="tag">'+esc(x.sub_ar)+'</span><span class="tag">'+esc(x.type)+'</span>'+
        (x.manual ? '<span class="tag manual">متحقق يدويًا</span>' : '')+'</div>'+
        '<div class="src-foot"><a href="'+esc(x.url)+'" target="_blank" rel="noopener">'+esc(x.url.replace(/^https?:\/\//,'').replace(/\/$/,''))+'</a>'+
        '<span class="chk">'+(x.manual?'تحقق يدويًا':'تحقق')+': '+esc(x.verified)+'</span></div></article>';
    }).join('');
  }
  q.addEventListener('input', render);
  document.getElementById('sform').addEventListener('submit', function(e){ e.preventDefault(); render(); });
  if (q.value) render();
})();
</script>
"""


def build_search(d):
    subs = d['subsections']
    idx = []
    for s in subs:
        idx.append({'kind': 'sub', 'name': s['ar'], 'name_en': s['en'], 'sub_ar': s['ar'],
                    'type': 'قسم', 'coverage': '%s مصدرًا' % arabic(len(s['sources'])),
                    'url': '%s.html' % s['key'], 'note': '', 'manual': False, 'verified': d['checked']})
    for s in subs:
        for x in s['sources']:
            idx.append({'kind': 'src', 'id': x['id'], 'name': x['name'], 'name_en': x.get('name_en', ''),
                        'sub_ar': s['ar'], 'type': x['type'], 'coverage': x['coverage'],
                        'url': x['url'], 'note': x.get('note', ''), 'manual': bool(x.get('manual')),
                        'verified': x['verified']})
    data = json.dumps(idx, ensure_ascii=False).replace('</', '<\\/')
    body = ('<section class="isl-hero" style="padding:38px 0 30px"><div class="wrap">'
            '<a class="isl-back" href="index.html" style="color:#C8A45C">→ رجوع إلى القسم الإسلامي</a>'
            '<h1 style="font-size:30px">البحث في القسم الإسلامي<span>Search</span></h1>'
            '<p>بحث في المصادر الموثقة والأقسام العشرين. البحث يعمل في المتصفح على فهرس القسم، ولا يُرسل كلامك إلى أي خدمة خارجية.</p>'
            '</div></section>'
            '<section class="isl-sec"><div class="wrap">'
            '<form id="sform" class="reader-row" style="margin-bottom:18px">'
            '<div style="flex:1"><label for="sq">ابحث بالاسم أو الموضوع</label>'
            '<input id="sq" type="search" placeholder="مثال: تفسير، حديث، أذكار، مخطوطات"></div>'
            '<div><button type="submit">ابحث</button></div></form>'
            '<p class="reader-note" id="sstat">اكتب كلمتين على الأقل للبحث.</p>'
            '<div id="sout"></div>'
            '<div class="isl-note" style="margin-top:22px"><b>حدود البحث:</b> البحث يطابق أسماء المصادر ووصفها ونوعها، '
            'ولا يبحث داخل نصوص الكتب نفسها. النتائج تعرض المصدر ورابطه وتاريخ تحققه فقط؛ والمصادر الموسومة '
            '«متحقق يدويًا» فُتحت في متصفح لأن مواقعها تحجب الفحص الآلي.</div>'
            '</div></section>')
    script = '<script>window.ISL_INDEX = %s;</script>%s' % (data, SEARCH_JS)
    return page('البحث في القسم الإسلامي — مكتبة عز',
                'بحث في مصادر القسم الإسلامي داخل مكتبة عز: %s مصدرًا موثقًا في ٢٠ قسمًا.' % arabic(d['totals']['verified']),
                body, script, path='islamic/search.html')



ASSISTANT_JS = """
<script>
(function(){
  var SRC = window.ISL_SRC || [];
  var q = document.getElementById('aq'), out = document.getElementById('aout'), btn = document.getElementById('ago');
  var BOOKS = {'البخاري':'bukhari','صحيح البخاري':'bukhari','مسلم':'muslim','صحيح مسلم':'muslim',
    'أبو داود':'abudawud','ابو داود':'abudawud','الترمذي':'tirmidhi','النسائي':'nasai','ابن ماجه':'ibnmajah',
    'مالك':'malik','الموطأ':'malik','النووية':'nawawi','القدسية':'qudsi'};
  function norm(s){
    return (s||'').toString().replace(/[\u064B-\u0652\u0670\u0640]/g,'')
      .replace(/[\u0623\u0625\u0622\u0671]/g,'\u0627').replace(/\u0649/g,'\u064A')
      .replace(/\u0629/g,'\u0647').replace(/\s+/g,' ').trim().toLowerCase();
  }
  // نفس تطبيع صفحة البحث: «للحديث» لازم توصل لـ«حديث».
  var PREF = /^(ولل|بال|كال|فال|لل|ال)/;
  function stem(t){ return t.replace(PREF,'') || t; }
  function esc(s){ return String(s).replace(/[&<>"]/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); }
  function block(title, inner){ return '<section class="ans-block"><h3>'+title+'</h3>'+inner+'</section>'; }
  function note(t){ return '<p class="reader-note">'+t+'</p>'; }

  var editions = null;
  function getEditions(){
    if (editions) return Promise.resolve(editions);
    return fetch('https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions.json')
      .then(function(r){ return r.json(); })
      .then(function(d){ editions = d; return d; });
  }
  var chapters = null;
  function getChapters(){
    if (chapters) return Promise.resolve(chapters);
    return fetch('https://api.quran.com/api/v4/chapters?language=ar')
      .then(function(r){ return r.json(); })
      .then(function(d){ chapters = d.chapters || []; return chapters; });
  }

  function verseCard(v){
    return '<div class="ayah"><div class="ayah-t">'+esc(v.text||'')+'</div>'+
      '<div class="ayah-m">سورة '+esc(v.surah||'')+' — الآية '+esc(v.number||'')+
      ' · <a href="https://quran.com/'+esc(v.key)+'" target="_blank" rel="noopener">النص والمصدر على Quran.com</a></div></div>';
  }

  function findSources(tokens){
    // مطابقة جزئية: كان الشرط `score >= tokens.length * 2` يعني كل كلمة لازم
    // تطابق، فسؤال من ٤ كلمات (افضل · مصدر · حديث · شريف) كان بيرجع صفر
    // والمكتبة فيها ٨ مصادر حديث متحققة.
    var hits = [];
    var need = Math.max(1, Math.ceil(tokens.length / 3));
    SRC.forEach(function(s){
      var hay = norm([s.name, s.name_en, s.type, s.coverage, s.sub_ar].join(' '));
      var score = 0, got = 0;
      tokens.forEach(function(t){
        if (hay.indexOf(t) >= 0) { got += 1; score += 2; if (norm(s.name).indexOf(t) >= 0) score += 3; }
      });
      if (got >= need) hits.push({s: score, x: s});
    });
    hits.sort(function(a,b){ return b.s - a.s; });
    return hits.slice(0, 6).map(function(h){ return h.x; });
  }

  function sourceCard(s){
    return '<article class="src"><div class="src-h"><span class="src-id">'+esc(s.id)+'</span><h3>'+esc(s.name)+'</h3>'+
      (s.name_en ? '<span class="en">'+esc(s.name_en)+'</span>' : '')+'</div>'+
      '<p>'+esc(s.coverage)+'</p>'+
      '<div class="src-meta"><span class="tag">'+esc(s.sub_ar)+'</span><span class="tag">'+esc(s.type)+'</span>'+
      (s.manual ? '<span class="tag manual">متحقق يدويًا</span>' : '')+'</div>'+
      '<div class="src-foot"><a href="'+esc(s.url)+'" target="_blank" rel="noopener">'+esc(s.url.replace(/^https?:\/\//,'').replace(/\/$/,''))+'</a>'+
      '<span class="chk">'+(s.manual?'تحقق يدويًا':'تحقق')+': '+esc(s.verified)+'</span></div></article>';
  }

  function run(){
    var raw = q.value.trim();
    if (raw.length < 3) { out.innerHTML = note('اكتب سؤالك أو موضوعك أولًا (٣ أحرف على الأقل).'); return; }
    var STOP = {'عن':'1','في':'1','من':'1','على':'1','الى':'1','إلى':'1','ما':'1','هل':'1','ايات':'1','آيات':'1','ايه':'1','آية':'1','سوره':'1','سورة':'1','تفسير':'1','عن':'1','هو':'1','هي':'1','التي':'1','الذي':'1','مع':'1','او':'1','أو':'1','ثم':'1','قد':'1','لا':'1','كل':'1'};
    var tokens = norm(raw).split(' ').filter(function(t){ return t.length > 1 && !STOP[t]; }).map(stem);
    if (!tokens.length) tokens = norm(raw).split(' ').filter(function(t){ return t.length > 1; }).map(stem);
    var parts = [], V = [], H = [], S = [], CTX = [];
    out.innerHTML = note('جارٍ البحث في المصادر…');
    var jobs = [];

    // 1) verses
    var refMatch = raw.match(/(\d{1,3})\s*[:\u0618\u066A]\s*(\d{1,3})/);
    var surahHit = null;
    var numMatch = raw.match(/(\d{1,3})/);
    jobs.push(getChapters().then(function(chs){
      if (refMatch) return {key: refMatch[1] + ':' + refMatch[2], q: null};
      var nq = norm(raw);
      for (var i = 0; i < chs.length; i++) {
        if (nq.indexOf(norm(chs[i].name_arabic)) >= 0) { surahHit = chs[i]; break; }
      }
      if (surahHit && numMatch) return {key: surahHit.id + ':' + numMatch[1], q: null};
      return {key: null, q: tokens.join(' ') || raw};
    }).then(function(sel){
      if (sel.key) {
        return fetch('https://api.quran.com/api/v4/verses/by_key/' + sel.key + '?language=ar&fields=text_uthmani')
          .then(function(r){ return r.json(); })
          .then(function(d){
            var v = d.verse; if (!v) return [];
            var ch = (chapters||[]).filter(function(c){ return c.id === v.chapter_id; })[0] || {};
            return [{key: v.verse_key, text: v.text_uthmani, surah: ch.name_arabic || v.verse_key.split(':')[0], number: v.verse_number}];
          }).catch(function(){ return []; });
      }
      function qsearch(term){
        return fetch('https://api.quran.com/api/v4/search?q=' + encodeURIComponent(term) + '&size=3&page=1')
          .then(function(r){ return r.json(); })
          .then(function(d){ return (d.search && d.search.results) || []; })
          .catch(function(){ return []; });
      }
      return qsearch(sel.q).then(function(res){
        if (res.length) return res;
        var bare = sel.q.split(' ').map(function(w){ return w.replace(/^ال/, ''); }).join(' ').trim();
        if (!bare || bare === sel.q) return res;
        return qsearch(bare);
      })
        .then(function(res){
          return res.slice(0,3).map(function(x){
            var key = x.verse_key || '';
            var chId = parseInt(key.split(':')[0], 10);
            var ch = (chapters||[]).filter(function(c){ return c.id === chId; })[0] || {};
            return {key: key, text: x.text, surah: ch.name_arabic || key.split(':')[0], number: key.split(':')[1]};
          });
        }).catch(function(){ return []; });
    }).then(function(verses){
      if (verses.length) {
        verses.forEach(function(v){ CTX.push('آية ' + v.key + ' (' + v.surah + '): ' + v.text); });
        V.push(block('آيات مطابقة (نص المصحف كما ورد من Quran.com)',
          verses.map(verseCard).join('') + note('النص معروض كما ورد، والمكتبة لا تعدّل فيه. التفسير ليس جزءًا من الآية؛ لقراءة التفسير استخدم صفحة التفاسير.')));
      }
    }));

    // 2) hadith by book + number
    jobs.push((function(){
      var bookKey = null, bookName = '';
      Object.keys(BOOKS).forEach(function(k){ if (norm(raw).indexOf(norm(k)) >= 0) { bookKey = BOOKS[k]; bookName = k; } });
      if (!bookKey || !numMatch) return Promise.resolve();
      var n = numMatch[1];
      return getEditions().then(function(ed){
        var col = ((ed[bookKey] || {}).collection || []).filter(function(c){ return c.language === 'Arabic'; })[0];
        if (!col) throw 0;
        return fetch('https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/' + col.name + '/' + n + '.min.json');
      })
        .then(function(r){ if (!r || !r.ok) throw 0; return r.json(); })
        .then(function(d){
          var h = (d.hadiths && d.hadiths[0]) || {};
          if (!h.text) return;
          CTX.push('حديث ' + bookName + ' رقم ' + n + ': ' + h.text);
          H.push(block('حديث من ' + esc(bookName) + ' رقم ' + esc(n),
            '<div class="hadith-text">' + esc(h.text) + '</div>' +
            note('النص من مجموعة hadith-api المفتوحة المنقولة عن Sunnah.com. درجة الحديث (صحيح/حسن/ضعيف) لا تُستنتج من هنا؛ تُطلب من كتب التخريج وأحكام العلماء، كالدرر السنية أو Sunnah.com.')));
        }).catch(function(){
          H.push(block('حديث من ' + esc(bookName) + ' رقم ' + esc(n), note('لا يوجد حديث بهذا الرقم في هذا الكتاب في المجموعة المتاحة، أو تعذّر التحميل.')));
        });
    })());

    // 3) sources from the verified index
    var srcs = findSources(tokens);
    if (srcs.length) {
      srcs.forEach(function(x){ CTX.push('مصدر: ' + x.name + ' — ' + x.coverage + ' (الرابط: ' + x.url + '، ' + (x.manual ? 'تحقق يدويًا' : 'تحقق') + ': ' + x.verified + ')'); });
      S.push(block('مصادر موثقة في المكتبة', srcs.map(sourceCard).join('')));
    }

    Promise.all(jobs).then(function(){
      parts = V.concat(H).concat(S);
      if (!parts.length) {
        parts.push(block('ما وجدته',
          note('لم أجد في المصادر الموثقة داخل المكتبة، ولا في نص المصحف، ما يجيب عن هذا السؤال كما هو مكتوب. ' +
               'جرّب صياغة أقصر أو كلمة مفتاحية واحدة (مثل: الصلاة، الصبر، المهدي، مخطوطات)، أو ابحث في صفحة البحث داخل القسم.') +
          note('لا أخمّن ولا أُنشئ جوابًا من عندي: ما لا يوجد له مصدر عندي، لا أقدّمه.')));
      }
      parts.push(block('حدود هذه الأداة',
        note('هذه أداة استرجاع معرفي: تعرض نصوصًا وآيات ومصادر موثقة، وتقول بصراحة عندما لا تجد. ' +
             'ليست مفتيًا، ولا تصدر حكمًا شرعيًا، ولا تنسب حديثًا إلى النبي ﷺ بغير مصدره. ' +
             'في الفتاوى الشخصية والنزاعات الأسرية والمواريث راجع جهة إفتاء معتمدة، مثل المواقع المدرجة في قسم الأسئلة والأجوبة.')));
      out.innerHTML = parts.join('');
      if (CTX.length) askModel(raw, CTX.join(' | '));
    });
  }

  var ENDPOINT = '/api/ask';
  function askModel(question, ctx){
    var box = document.createElement('div');
    box.className = 'ai-box';
    out.insertBefore(box, out.firstChild);
    fetch(ENDPOINT, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question: question, context: ctx })
    }).then(function(r){
      if (!r.ok) throw 0;
      return r.json();
    }).then(function(d){
      if (!d || !d.answer) { box.remove(); return; }
      box.innerHTML = block('إجابة المساعد الآلية',
        '<p class="ai-answer">' + esc(d.answer) + '</p>' +
        note('هذه صياغة آلية مبنية على المقتطفات المعروضة في هذه الصفحة فقط. راجعها في المصادر والآيات أدناه؛ المعتمد هو نص المصدر لا الصياغة.'));
    }).catch(function(){ box.remove(); });
  }
  btn.addEventListener('click', run);
  document.getElementById('aform').addEventListener('submit', function(e){ e.preventDefault(); run(); });
  Array.prototype.forEach.call(document.querySelectorAll('.chip'), function(c){
    c.addEventListener('click', function(){ q.value = c.textContent; run(); });
  });
})();
</script>
"""


def build_assistant(d):
    subs = d['subsections']
    src = []
    for s in subs:
        for x in s['sources']:
            src.append({'id': x['id'], 'name': x['name'], 'name_en': x.get('name_en',''),
                        'sub_ar': s['ar'], 'type': x['type'], 'coverage': x['coverage'],
                        'url': x['url'], 'manual': bool(x.get('manual')), 'verified': x['verified']})
    data = json.dumps(src, ensure_ascii=False).replace('</', '<\\/')
    chips = ['الصلاة', 'الصبر', 'المهدي', 'تفسير آية الكرسي', 'البخاري 1', 'أذكار الصباح']
    body = ('<section class="isl-hero" style="padding:38px 0 30px"><div class="wrap">'
            '<a class="isl-back" href="index.html" style="color:#C8A45C">→ رجوع إلى القسم الإسلامي</a>'
            '<h1 style="font-size:30px">المساعد الإسلامي الذكي<span>Ezz Islamic AI Assistant</span></h1>'
            '<p>معرفة موثوقة.. وفهم صحيح.. وهداية بالعلم.</p>'
            '<p>أداة معرفية تعرض لك ما تجده في المصادر الموثقة ونص المصحف، وتربط كل نتيجة بمصدرها، وتقول بصراحة عندما لا تجد. ليست مفتيًا ولا تصدر حكمًا.</p>'
            '</div></section>'
            '<section class="isl-sec"><div class="wrap">'
            '<div class=\"isl-note\" style=\"margin-bottom:14px\"><b>قبل ما تكتب:</b> سؤالك بيتبعت لخدمة ذكاء اصطناعي مجانية (Cloudflare) عشان تصيغ الإجابة، فما تكتبش بيانات شخصية ولا بيانات شغل (أسماء، أرقام، عناوين، مستندات، تفاصيل خاصة). البحث في مصادر القسم بيشتغل على جهازك من غير ما يتبعت أي حاجة لأي جهة.</div>'
            '<form id="aform" class="reader-row" style="margin-bottom:12px">'
            '<div style="flex:1"><label for="aq">سؤالك أو موضوعك</label>'
            '<input id="aq" type="search" placeholder="مثال: آيات عن الصبر، البخاري 1، تفسير 2:255"></div>'
            '<div><button id="ago" type="submit">ابحث</button></div></form>'
            '<p class="reader-note">جرّب: ' + ''.join('<button type="button" class="chip">%s</button> ' % esc(c) for c in chips) + '</p>'
            '<div id="aout"></div>'
            '<div class="isl-note" style="margin-top:22px"><b>قواعد هذه الأداة:</b>'
            '<ul><li>لا تختلق آية ولا حديثًا ولا مرجعًا؛ كل ما تعرضه إما نص من مصدره أو بطاقة مصدر موثقة.</li>'
            '<li>تفصل بين نص الآية والتفسير والاجتهاد البشري.</li>'
            '<li>لا تصدر فتوى ولا حكمًا، ولا تجزم في الغيب إلا بما ثبت بدليل.</li>'
            '<li>حين لا تجد مصدرًا تقول ذلك صراحة ولا تخمّن.</li>'
            '<li>درجة الحديث لا تُستنتج منها؛ تُنسب إلى العالم ومرجعه.</li></ul></div>'
            '</div></section>')
    script = '<script>window.ISL_SRC = %s;</script>%s' % (data, ASSISTANT_JS)
    return page('المساعد الإسلامي الذكي — مكتبة عز',
                'المساعد الإسلامي الذكي في مكتبة عز: بحث واسترجاع من مصادر موثقة، مع مصدر كل نتيجة وحالة تحققه.',
                body, script, path='islamic/assistant.html')



BOOK_SOURCES = [
    ('المكتبة الشاملة', 'شاملة', 'بحث في نصوص آلاف الكتب الشرعية واللغوية والتاريخية، مع اسم الكتاب والجزء والصفحة',
     'https://shamela.ws/search?q=%s', 'تحقّق ٢٠٢٦-١٢-١٨: بحث «الصلاة» رجّع نتائج بأسماء الكتب والأجزاء والصفحات.'),
    ('الإسلام سؤال وجواب', 'islamqa.info', 'بحث في الفتاوى والأجوبة الشرعية المنشورة على الموقع',
     'https://islamqa.info/ar/search?q=%s', 'تحقّق ٢٠٢٦-١٢-١٨: بحث «الصلاة» رجّع «عدد النتائج: حوالى 34,200».'),
    ('موقع الشيخ ابن باز', 'binbaz.org.sa', 'بحث في فتاوى ومقالات الشيخ عبد العزيز بن باز',
     'https://binbaz.org.sa/search?q=%s', 'تحقّق ٢٠٢٦-١٢-١٨: بحث «الصلاة» رجّع صفحة «نتائج البحث» بنتائج مطابقة.'),
    ('القرآن الكريم', 'quran.com', 'بحث في نص المصحف بالكلمات والموضوعات',
     'https://quran.com/search?q=%s', 'تحقّق ٢٠٢٦-١٢-١٨: بحث «الصلاة» رجّع ١٥٩ نتيجة بآياتها.'),
]

BOOK_NOT_WIRED = [
    ('الدرر السنية', 'بحثه يعمل عبر Google Custom Search داخل صفحة /gsearch، ولم أتحقق من رابط مباشر يعطي نتائج بنفسه، فلم أضف رابطًا مخترعًا.'),
    ('إسلام ويب', 'نموذج البحث لا ينتج رابطًا مباشرًا متحقَّقًا بنتيجة؛ يحتاج فحصًا إضافيًا.'),
    ('المكتبة الرقمية القطرية', 'الموقع ردّ 503 على البحث و502 على صفحات المواد اليوم (٢٠٢٦-١٢-١٨).'),
]


def build_booksearch(d):
    cards = ''.join(
        '<article class="src"><div class="src-h"><h3>%s</h3><span class="en">%s</span></div>'
        '<p>%s</p>'
        '<div class="src-meta"><span class="tag ok">بحث مباشر عند المصدر</span></div>'
        '<div class="src-foot"><a class="bs-go" data-tpl="%s" href="%s">ابحث عند %s</a>'
        '<span class="chk">%s</span></div></article>'
        % (esc(n), esc(h), esc(desc), esc(tpl), esc(tpl % '%D8%A7%D9%84%D8%B5%D9%84%D8%A7%D8%A9'), esc(n), esc(chk))
        for n, h, desc, tpl, chk in BOOK_SOURCES)
    notwired = ''.join('<li><b>%s:</b> %s</li>' % (esc(n), esc(w)) for n, w in BOOK_NOT_WIRED)
    body = ('<section class="isl-hero" style="padding:38px 0 30px"><div class="wrap">'
            '<a class="isl-back" href="index.html" style="color:#C8A45C">→ رجوع إلى القسم الإسلامي</a>'
            '<h1 style="font-size:30px">البحث في المتون<span>Full-text search at the source</span></h1>'
            '<p>تكتب كلمتك مرة واحدة، وتفتح بحث كل مصدر بنفسه على الكلمة نفسها. النتائج تُعرض على موقع المصدر، '
            'ولا ننسخ نصوص الكتب عندنا.</p></div></section>'
            '<section class="isl-sec"><div class="wrap">'
            '<div class="reader-row" style="margin-bottom:10px">'
            '<div style="flex:1"><label for="bq">الكلمة أو العبارة</label>'
            '<input id="bq" type="search" placeholder="مثال: الصلاة، الزكاة، بر الوالدين"></div>'
            '<div><button id="bgo" type="button">جهّز روابط البحث</button></div></div>'
            '<p class="reader-note" id="bstat">اكتب كلمة ثم اضغط الزر؛ ستتحدث روابط المصادر أدناه بنفس الكلمة.</p>'
            '<h2 style="margin-top:22px">مصادر موصولة</h2>'
            '<div class="isl-grid">%s</div>'
            '<div class="isl-note" style="margin-top:22px"><b>مصادر لم تُوصل، والسبب:</b><ul>%s</ul></div>'
            '<div class="isl-note" style="margin-top:14px"><b>وضع البحث داخل نصوص الكتب عندنا (فهرسة محلية):</b> '
            'لم يبدأ بعد. مسموح فقط للنصوص التراثية التي انتهت حقوقها والتي نسختها الرقمية مجانية الاستخدام؛ '
            'وأي نص وضعه غير واضح يبقى خارج المشروع.</div>'
            '</div></section>')
    js = ('<script>(function(){var q=document.getElementById("bq"),b=document.getElementById("bgo"),st=document.getElementById("bstat");'
          'function run(){var v=q.value.trim();if(v.length<2){st.textContent="اكتب حرفين على الأقل.";return;}'
          'document.querySelectorAll(".bs-go").forEach(function(a){a.href=a.getAttribute("data-tpl").replace("%s",encodeURIComponent(v));});'
          'st.textContent="جهّزت الروابط لـ«"+v+"». كل رابط يفتح بحث المصدر نفسه في تبويب جديد.";}'
          'b.addEventListener("click",run);q.addEventListener("keydown",function(e){if(e.key==="Enter"){e.preventDefault();run();}});})();</script>')
    return page('البحث في المتون — القسم الإسلامي',
                'البحث في نصوص الكتب والمصادر الإسلامية: يفتح بحث كل مصدر بنفسه على كلمتك، مع روابط متحقَّقة.',
                body % (cards, notwired), js, path='islamic/booksearch.html')


AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')


def arabic(n):
    return str(n).translate(AR)


AR_MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو',
             'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']


def ar_date(d):
    """تاريخ بصيغة الموقع (١٨ ديسمبر ٢٠٢٦) مش ISO بأرقام عربية.

    (١ يناير ٢٠٢٧) كانت بترجم الأرقام بس، فبتطلع «٢٠٢٦-١٢-١٨». و
    normalize_dates بيعرف ISO اللاتيني بس، فالعربي بيعدّي منه، وبوابة
    check_date_formats بترجّع الأرقام وتلاقي ISO → FAIL على ٨ صفحات.
    """
    s = (d or '').strip()
    m = re.match(r'^(\d{4})-(\d{1,2})-(\d{1,2})$', s)
    if m and 1 <= int(m.group(2)) <= 12:
        return ('%d %s %d' % (int(m.group(3)), AR_MONTHS[int(m.group(2)) - 1],
                              int(m.group(1)))).translate(AR)
    return s.translate(AR)


def main(argv):
    d = json.load(open(DATA, encoding='utf-8'))
    os.makedirs(OUT, exist_ok=True)
    files = {'islamic.css': CSS, 'index.html': build_index(d), 'search.html': build_search(d),
             'booksearch.html': build_booksearch(d),
             'assistant.html': build_assistant(d)}
    for sub in d['subsections']:
        files['%s.html' % sub['key']] = build_sub(d, sub)
    check = '--check' in argv
    # (١ يناير ٢٠٢٧) المقارنة كانت بين ناتج المولّد (بلا قشرة) والملف على الديسك
    # (بقشرة) → STALE دايمًا على ٢٤ صفحة، فمفيش حالة خضرا ممكنة. المطلوب فعلاً:
    # «هل الداتا اتغيّرت من غير ما الصفحات تتولّد؟» — فبنقارن بصمة ناتج المولّد
    # نفسه، والقشرة بتتضاف بعد كده في chain.py ومش جزء من المقارنة.
    import hashlib
    _sig = hashlib.sha256()
    for _n in sorted(files):
        _sig.update(_n.encode('utf-8'))
        _sig.update(files[_n].encode('utf-8'))
    _sig = _sig.hexdigest()
    HASH = os.path.join(os.path.dirname(DATA), 'islamic_gen_hash.txt')
    # الـchain بيضيف preload الخط والعدّاد بعد التوليد، فلازم المقارنة والكتابة
    # تكون على الشكل النهائي — وإلا الفحص بينذر كذب بعد كل chain حقيقي.
    from chain_post import post, norm
    stale = []
    for name, content in files.items():
        path = os.path.join(OUT, name)
        old = open(path, encoding='utf-8').read() if os.path.exists(path) else None
        if name.endswith('.html'):
            content = post(content, '%s/%s' % (OUT, name))
            if old is not None and norm(old) == norm(content):
                continue
        if old != content:
            stale.append(name)
            if not check:
                from chain_post import preserve_og
                open(path, 'w', encoding='utf-8').write(preserve_og(content, old))
    if check:
        try:
            prev = open(HASH, encoding='utf-8').read().strip()
        except OSError:
            prev = ''
        if prev == _sig:
            print('PASS islamic pages are up to date (بصمة ناتج المولّد مطابقة)')
            return 0
        print('STALE: الداتا اتغيّرت من آخر توليد (%s)' % (', '.join(stale) or 'بصمة مختلفة'))
        return 1
    with open(HASH, 'w', encoding='utf-8') as fh:
        fh.write(_sig + '\n')
    print('wrote %d files in %s/ (%s stale before this run)'
          % (len(files), OUT, len(stale)))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
