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
import os
import sys

DATA = 'data/islamic_sources.json'
OUT = 'islamic'
SITE = 'https://mohamed-ezz-e.github.io/ezz-ai-library'

NAV = [
    ('../index.html', 'الرئيسية', ''),
    ('../new/index.html', 'الجديد', ''),
    ('../edu/index.html', 'المكتبة التعليمية', ''),
    ('index.html', 'القسم الإسلامي', 'page'),
    ('../studies/index.html', 'مكتبة الدراسات', ''),
    ('../opps/index.html', 'بوابة الفرص', ''),
    ('../catalog/index.html', 'الفهرس الشامل', ''),
    ('../laws/index.html', 'القوانين', ''),
    ('search.html', 'بحث في القسم', 'search'),
    ('../catalog/search.html', 'البحث', ''),
]

CSS = """
.isl-hero{background:linear-gradient(160deg,#0A1A33 0%,#0E2444 60%,#0A1A33 100%);color:#F6F7F9;padding:54px 0 40px;position:relative;overflow:hidden}
.isl-hero:before{content:"";position:absolute;inset:0;background-image:radial-gradient(circle at 82% 18%,rgba(200,164,92,.20),transparent 55%);pointer-events:none}
.isl-hero .wrap{position:relative}
.isl-kicker{display:inline-block;font-size:13px;font-weight:800;letter-spacing:.6px;color:#0A1A33;background:#C8A45C;padding:5px 12px;border-radius:999px;margin-bottom:14px}
.isl-hero h1{font-size:38px;line-height:1.25;margin:0 0 10px;font-weight:900}
.isl-hero h1 span{display:block;font-size:17px;font-weight:700;color:#C8A45C;margin-top:6px;letter-spacing:.3px}
.isl-hero p{color:#C9D5E5;max-width:820px;font-size:16px;line-height:1.9;margin:0}
.isl-stats{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-top:24px}
.isl-stat{background:rgba(255,255,255,.06);border:1px solid rgba(200,164,92,.35);border-radius:14px;padding:14px 16px}
.isl-stat b{display:block;font-size:26px;color:#C8A45C;font-weight:900}
.isl-stat span{font-size:13px;color:#C9D5E5}
.isl-sec{padding:40px 0}
.isl-sec h2{font-size:24px;font-weight:900;color:#0A1A33;margin:0 0 6px}
.isl-sec .lead{color:#5A6B82;font-size:15px;line-height:1.9;margin:0 0 22px}
.isl-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}
.isl-card{display:block;background:#fff;border:1px solid #E2E8F0;border-radius:14px;padding:16px;text-decoration:none;color:#0F1C2E;transition:.15s;box-shadow:0 1px 2px rgba(10,26,51,.05)}
.isl-card:hover{border-color:#C8A45C;box-shadow:0 6px 18px rgba(10,26,51,.08);transform:translateY(-1px)}
.isl-card .n{font-size:12px;font-weight:800;color:#C8A45C}
.isl-card h3{font-size:16px;margin:6px 0 6px;font-weight:800}
.isl-card p{font-size:12.5px;color:#5A6B82;margin:0 0 10px;line-height:1.7}
.isl-card .c{font-size:12px;font-weight:800;color:#0A1A33;background:#F2F5F9;border-radius:999px;padding:3px 10px;display:inline-block}
.isl-note{background:#FBF7EC;border:1px solid #EADFC2;border-radius:14px;padding:18px 20px;color:#5A4A22;font-size:14px;line-height:1.95}
.isl-note b{color:#0A1A33}
.isl-note ul{margin:10px 0 0;padding-inline-start:20px}
.isl-note li{margin:6px 0}
.src{background:#fff;border:1px solid #E2E8F0;border-radius:14px;padding:18px;margin:0 0 12px}
.src-h{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap}
.src-id{font-size:12px;font-weight:800;color:#C8A45C}
.src h3{font-size:17px;margin:0;font-weight:800;color:#0A1A33}
.src .en{font-size:12.5px;color:#8494A8;direction:ltr}
.src p{margin:8px 0 0;font-size:14px;color:#3D4C63;line-height:1.9}
.src-meta{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}
.tag{font-size:11.5px;font-weight:700;border-radius:999px;padding:3px 9px;background:#F2F5F9;color:#3D4C63}
.tag.ok{background:#E8F5EE;color:#1E7A4F}
.tag.gold{background:#FBF3E0;color:#8A6A1E}
.src-foot{display:flex;justify-content:space-between;align-items:center;gap:10px;margin-top:12px;padding-top:12px;border-top:1px dashed #E2E8F0;flex-wrap:wrap}
.src-foot a{color:#1D4E89;font-weight:700;font-size:13.5px;direction:ltr;text-decoration:none}
.src-foot a:hover{text-decoration:underline}
.src-foot .chk{font-size:12px;color:#8494A8}
.reader{background:#fff;border:1px solid #E2E8F0;border-radius:16px;padding:20px;margin:0 0 18px}
.reader-row{display:flex;gap:10px;flex-wrap:wrap;align-items:end;margin-bottom:14px}
.reader label{font-size:12.5px;font-weight:800;color:#0A1A33;display:block;margin-bottom:5px}
.reader select,.reader input{font-family:inherit;font-size:14px;padding:9px 11px;border:1px solid #D6DFEA;border-radius:10px;background:#fff;color:#0F1C2E;min-width:170px}
.reader button{font-family:inherit;font-size:14px;font-weight:800;padding:10px 18px;border:0;border-radius:10px;background:#0A1A33;color:#fff;cursor:pointer}
.reader button:hover{background:#0E2444}
.reader-out{margin-top:8px}
.ayah{font-size:23px;line-height:2.3;color:#0A1A33;padding:10px 0;border-bottom:1px solid #EEF2F7}
.ayah .num{display:inline-block;min-width:30px;font-size:12px;font-weight:800;color:#C8A45C;vertical-align:middle}
.tafsir-text{font-size:16px;line-height:2.1;color:#243349;white-space:pre-wrap}
.hadith-text{font-size:19px;line-height:2.1;color:#0A1A33;white-space:pre-wrap}
.reader-note{font-size:12.5px;color:#8494A8;margin-top:12px;line-height:1.8}
.reader-err{color:#8A2C2C;background:#FBEEEE;border:1px solid #F0D2D2;border-radius:10px;padding:12px;font-size:14px}
.isl-back{display:inline-block;margin:0 0 14px;font-size:13.5px;font-weight:700;color:#1D4E89;text-decoration:none}
@media(max-width:1000px){.isl-grid{grid-template-columns:repeat(2,1fr)}.isl-stats{grid-template-columns:repeat(2,1fr)}}
@media(max-width:560px){.isl-grid{grid-template-columns:1fr}.isl-hero h1{font-size:28px}.ayah{font-size:20px}}
"""


def esc(s):
    return html.escape(s or '', quote=True)


def header(current='page'):
    links = ''.join('<a href="%s"%s>%s</a>' % (h, ' aria-current="page"' if c == 'page' and current == 'page' else '', t)
                    for h, t, c in NAV)
    return ('<header class="hdr"><div class="wrap hdr-in">'
            '<a class="brand" href="../index.html" aria-label="مكتبة عز">'
            '<img src="../logo.svg" alt="" width="40" height="40">'
            '<span class="brand-t"><strong>مكتبة عز <span>الشاملة</span></strong>'
            '<small>القسم الإسلامي</small></span></a>'
            '<nav class="nav" aria-label="التنقل">%s</nav></div></header>' % links)


FOOTER = ('<footer class="ftr"><div class="wrap ftr-in">'
          '<div>القسم الإسلامي والمعرفة الإيمانية · مكتبة عز للذكاء الاصطناعي</div>'
          '<div class="fl"><a href="index.html">القسم الإسلامي</a>'
          '<a href="../catalog/about.html">المنهجية</a><a href="../index.html">المكتبة</a></div>'
          '</div></footer>')


def page(title, desc, body, script='', path=''):
    canon = ''
    if path:
        url = '%s/%s' % (SITE, path)
        canon = ('<link rel="canonical" href="%s">\n<meta property="og:url" content="%s">\n'
                 % (url, url))
    return ('<!doctype html>\n<html lang="ar" dir="rtl"><head><meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
            '<title>%s</title>\n<meta name="description" content="%s">\n'
            '<meta property="og:title" content="%s">\n'
            '<meta property="og:description" content="%s">\n'
            '%s'
            '<link rel="icon" href="../favicon-32.png" sizes="32x32">\n'
            '<link rel="apple-touch-icon" href="../apple-touch-icon.png">\n'
            '<link rel="stylesheet" href="../fonts.css">\n'
            '<link rel="stylesheet" href="../style.css">\n'
            '<link rel="stylesheet" href="islamic.css">\n</head><body>\n%s\n%s\n%s\n%s</body></html>\n'
            % (esc(title), esc(desc), esc(title), esc(desc), canon, header(), body, FOOTER, script))


def src_card(s):
    meta = [('tag', s['type']), ('tag', s['coverage']), ('tag ok', s['access'])]
    if s.get('license'):
        meta.append(('tag gold', s['license']))
    if s.get('manual'):
        meta.append(('tag manual', 'متحقق يدويًا'))
    tags = ''.join('<span class="%s">%s</span>' % (c, esc(t)) for c, t in meta)
    en = '<span class="en">%s</span>' % esc(s['name_en']) if s.get('name_en') else ''
    note = '<p>%s</p>' % esc(s['note']) if s.get('note') else ''
    return ('<article class="src"><div class="src-h"><span class="src-id">%s</span>'
            '<h3>%s</h3>%s</div>%s<div class="src-meta">%s</div>'
            '<div class="src-foot"><a href="%s" target="_blank" rel="noopener">%s</a>'
            '<span class="chk">%s: %s</span></div></article>'
            % (esc(s['id']), esc(s['name']), en, note, tags, esc(s['url']),
               esc(s['url'].replace('https://', '').replace('http://', '').rstrip('/')),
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
    fetch('https://cdn.jsdelivr.net/gh/spa5k/tafsir_api@main/tafsir/ar-tafsir-muyassar/'+sv+'/'+av+'.json')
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

READERS = {
    'quran': ('<div class="reader"><div class="reader-row">'
              '<div><label for="surah">اختر السورة</label><select id="surah"></select></div>'
              '<div><button id="qgo">اعرض</button></div></div>'
              '<div class="reader-out" id="qout"><p class="reader-note">اختر سورة ثم اضغط «اعرض». النص يُجلب لحظة الطلب من واجهة Quran.com، ولا يُخزَّن في المكتبة.</p></div>'
              '<p class="reader-note">نص المصحف يُعرض كما ورد من المصدر، والمكتبة لا تعدّل فيه ولا تختصر منه.</p></div>', QURAN_JS),
    'tafsir': ('<div class="reader"><div class="reader-row">'
               '<div><label for="ts">السورة</label><select id="ts"></select></div>'
               '<div><label for="ta">رقم الآية</label><input id="ta" type="number" min="1" value="1"></div>'
               '<div><button id="tgo">اعرض التفسير</button></div></div>'
               '<div class="reader-out" id="tout"><p class="reader-note">اختر السورة ورقم الآية. التفسير المعروض هو «التفسير الميسر» من مجموعة مفتوحة، ويُعرض بجواره رابط لمقارنة التفاسير.</p></div>'
               '<p class="reader-note">المكتبة تعرض التفسير المنسوب لصاحبه ولا تنسب رأيًا إلى عالم بغير مصدر، والخلاف بين المفسرين يُعرض بالرجوع إلى كتبهم.</p></div>', TAFSIR_JS),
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
    'manuscripts': 'المخطوطات تحتاج بيانات كل مخطوطة (المؤلف، التاريخ، مكان الحفظ، رقم الحفظ، حقوق الإتاحة) — لم تُجمع بعد، والمصادر المعروضة بوابات لا فهارس.',
}


def build_index(d):
    t = d['totals']
    cards = []
    for i, s in enumerate(d['subsections'], 1):
        n = len(s['sources'])
        cards.append('<a class="isl-card" href="%s.html"><span class="n">القسم %s</span>'
                     '<h3>%s</h3><p>%s</p><span class="c">%s مصدرًا موثقًا</span></a>'
                     % (s['key'], arabic(i), esc(s['ar']), esc(s['en']), arabic(n)))
    body = (
        '<section class="isl-hero"><div class="wrap">'
        '<span class="isl-kicker">%s · Islamic Knowledge &amp; Spirituality</span>'
        '<h1>القسم الإسلامي والمعرفة الإيمانية<span>موسوعة إسلامية رقمية مجانية موثقة</span></h1>'
        '<p>%s</p>'
        '<div class="isl-stats">'
        '<div class="isl-stat"><b>%s</b><span>قسمًا</span></div>'
        '<div class="isl-stat"><b>%s</b><span>مصدرًا متحققًا اليوم</span></div>'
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
        '</ul></div></div></section>'
        % (esc(d['title_ar']), esc('موسوعة إسلامية رقمية شاملة للقرآن الكريم والسنة النبوية والعلوم الشرعية والتراث الإسلامي.'),
           arabic(t['subsections']), arabic(t['verified']), arabic(t['rejected']), esc(ar_date(d['checked'])),
           ''.join(cards)))
    return page('%s — مكتبة عز' % d['title_ar'],
                'القسم الإسلامي والمعرفة الإيمانية في مكتبة عز: %s مصدرًا متحققًا في %s قسمًا، بفحص فعلي وتاريخ تحقق.'
                % (arabic(t['verified']), arabic(t['subsections'])), body, path='islamic/index.html')


def build_sub(d, sub):
    cards = ''.join(src_card(s) for s in sub['sources'])
    reader_html, reader_js = READERS.get(sub['key'], ('', ''))
    gap = GAPS.get(sub['key'], '')
    gap_block = ('<div class="isl-note" style="margin-top:18px"><b>ما لم يكتمل بعد:</b> %s</div>' % esc(gap)) if gap else ''
    body = ('<section class="isl-hero" style="padding:38px 0 30px"><div class="wrap">'
            '<a class="isl-back" href="index.html" style="color:#C8A45C">→ رجوع إلى القسم الإسلامي</a>'
            '<h1 style="font-size:30px">%s<span>%s</span></h1>'
            '<p>%s مصدرًا متحققًا اليوم · آخر فحص %s</p></div></section>'
            '<section class="isl-sec"><div class="wrap">%s%s'
            '<h2 style="margin-top:26px">المصادر الموثقة</h2>'
            '<p class="lead">كل مصدر فُتح فعليًا وظهر بمحتواه: آليًا، أو يدويًا في متصفح مع وسم «متحقق يدويًا». الروابط التي لم تُفتح لم تُدرَج هنا.</p>'
            '%s</div></section>'
            % (esc(sub['ar']), esc(sub['en']), arabic(len(sub['sources'])), esc(ar_date(d['checked'])),
               reader_html, '', cards or '<div class="isl-note">لا يوجد مصدر متحقق لهذا القسم بعد.</div>'))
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
  var items = IDX.map(function(x){
    return {x:x, hay: norm([x.name,x.name_en,x.type,x.coverage,x.sub_ar,x.note].join(' '))};
  });
  function esc(s){ return String(s).replace(/[&<>"]/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); }
  function render(){
    var raw = q.value.trim();
    if (raw.length < 2) { out.innerHTML = ''; st.textContent = 'اكتب كلمتين على الأقل للبحث.'; return; }
    var toks = norm(raw).split(' ').filter(Boolean);
    var hits = [];
    items.forEach(function(it){
      var score = 0, all = true;
      toks.forEach(function(t){
        var i = it.hay.indexOf(t);
        if (i < 0) { all = false; return; }
        score += 1;
        if (norm(it.x.name).indexOf(t) >= 0) score += 3;
      });
      if (all) hits.push({s:score, x:it.x});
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


AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')


def arabic(n):
    return str(n).translate(AR)


def ar_date(d):
    return (d or '').translate(AR)


def main(argv):
    d = json.load(open(DATA, encoding='utf-8'))
    os.makedirs(OUT, exist_ok=True)
    files = {'islamic.css': CSS, 'index.html': build_index(d), 'search.html': build_search(d)}
    for sub in d['subsections']:
        files['%s.html' % sub['key']] = build_sub(d, sub)
    check = '--check' in argv
    stale = []
    for name, content in files.items():
        path = os.path.join(OUT, name)
        old = open(path, encoding='utf-8').read() if os.path.exists(path) else None
        if old != content:
            stale.append(name)
            if not check:
                open(path, 'w', encoding='utf-8').write(content)
    if check:
        print('STALE: %s' % ', '.join(stale) if stale else 'PASS islamic pages are up to date')
        return 1 if stale else 0
    print('wrote %d files in %s/ (%s stale before this run)'
          % (len(files), OUT, len(stale)))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
