import json, re, io

RES = json.load(open('/workspace/probe5/resources.json', encoding='utf-8'))['resources']
by_id = {r['id']: r for r in RES}

PATHS = [
    ("ابدأ مع الذكاء الاصطناعي", "ai",
     "من أول محادثة لحد ما تبقى بتستخدم الذكاء الاصطناعي في شغلك اليومي.",
     [
       ("جرّب أول محادثة", "chatgpt-com", "أساسيات: اكتب طلبك بالعربي وشوف الرد"),
       ("قارن بين النماذج", "poe-com", "منصة واحدة تجمع أكتر من نموذج"),
       ("ابحث بمصادر", "perplexity-ai", "بحث بيرجّع إجابات مع روابط المصادر"),
       ("اسأل مستنداتك", "notebooklm-google-com", "ارفع ملفاتك واسألها"),
     ]),
    ("تعلّم البرمجة من الصفر", "dev",
     "مسار عملي: دورة مجانية كاملة، وبعدها تمارين، وبعدها مرجع تقف عليه.",
     [
       ("ابدأ الدورة", "freecodecamp-org", "منهج كامل مجاني بالمشاريع"),
       ("طبّق بتمارين", "exercism-org", "تمارين بمراجعة بشرية"),
       ("راجع الأساسيات", "developer-mozilla-org", "مرجع المتصفحات والويب"),
     ]),
    ("البحث العلمي وكتابة الرسالة", "research",
     "من اختيار المنهج لحد كتابة الرسالة وإدارة مراجعها.",
     [
       ("اختار المنهج", "conjointly-com-kb", "شرح مناهج البحث خطوة بخطوة"),
       ("اقرأ عن الوصول المفتوح", "unesco-org-en-open-access", "قبل ما تدوّر على مصادر مجانية"),
       ("نظّم مراجعك", "zotero-org", "إدارة المراجع والتوثيق"),
       ("اكتب الرسالة", "overleaf-com", "تحرير وكتابة أكاديمية أونلاين"),
     ]),
]

def step_html(idx, total, label, rid, why):
    r = by_id.get(rid)
    if not r:
        raise SystemExit('record not found: %s' % rid)
    name = r['n']
    typ = r.get('t') or ''
    url = r.get('u') or ''
    return (
      '<li class="pstep">'
      '<span class="pnum">%d</span>'
      '<div class="pbody">'
      '<h3>%s</h3>'
      '<p class="pwhy">%s</p>'
      '<p class="pmeta"><span class="tag">%s</span> <a href="%s" target="_blank" rel="noopener noreferrer nofollow">افتح المورد ↗</a></p>'
      '</div></li>'
    ) % (idx, name, why, typ, url)

def path_html(title, sec, sub, steps):
    lis = ''.join(step_html(i + 1, len(steps), '', rid, why) for i, (lab, rid, why) in enumerate(steps))
    return (
      '<section class="block path-block"><div class="wrap">'
      '<div class="sec-head sec-head--home"><div>'
      '<h2>%s<span>Learning path</span></h2><p>%s</p></div>'
      '<a class="more" href="%s.html">كل مكتبة القسم · Library</a>'
      '</div>'
      '<ol class="path-list">%s</ol>'
      '</div></section>'
    ) % (title, sub, sec, lis)

CSS = """<style>
.path-block{padding-top:var(--sp-4)}
.paths-intro{padding-bottom:0}
.paths-intro .sec-head{margin-bottom:0}
.path-list{list-style:none;margin:0;padding:0;display:grid;gap:var(--sp-3)}
.pstep{display:flex;gap:var(--sp-4);align-items:flex-start;background:var(--card);border:var(--bw-1) solid var(--c-ink-150);border-radius:var(--r-xl);padding:var(--sp-4)}
.pnum{flex:0 0 40px;height:40px;border-radius:var(--r-pill);background:var(--c-gold-400);color:#1A1206;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:var(--fs-16)}
.pbody h3{margin:0 0 var(--sp-1);font-size:var(--fs-18);font-weight:800;color:var(--text-strong)}
.pwhy{margin:0 0 var(--sp-2);color:var(--c-ink-600);font-size:var(--fs-14)}
.pmeta{margin:0;display:flex;align-items:center;gap:var(--sp-2);font-size:var(--fs-14)}
.pmeta a{color:var(--c-sky-700);font-weight:700}
@media(max-width:520px){.pstep{gap:var(--sp-3)}.pnum{flex:0 0 32px;height:32px;font-size:var(--fs-14)}}
</style>"""

skel = io.open('/workspace/probe5/numbers.html', encoding='utf-8').read()
head_end = skel.find('<main id="main">')
tail_start = skel.find('</main>')
assert head_end != -1 and tail_start != -1
head = skel[:head_end]
tail = skel[tail_start:]

head = head.replace('<link rel="canonical" href="https://ezz-library.pages.dev/numbers">',
                    '<link rel="canonical" href="https://ezz-library.pages.dev/paths">')
head = re.sub(r'<title>[^<]*</title>', '<title>مسارات التعلم — مكتبة عز للذكاء الاصطناعي</title>', head, count=1)

body = ['<main id="main">', CSS]
body.append('<section class="block paths-intro"><div class="wrap"><div class="sec-head sec-head--home"><div>'
            '<h1 style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap">مسارات التعلم — مكتبة عز للذكاء الاصطناعي</h1>'
            '<h2>مسارات التعلم<span>Learning paths</span></h2>'
            '<p>مسارات مرتّبة خطوة بخطوة، كل خطوة مورد حقيقي من سجلات المكتبة — مش قائمة روابط.</p>'
            '</div></div></div></section>')
for title, sec, sub, steps in PATHS:
    body.append(path_html(title, sec, sub, steps))
body.append('</main>')
html = head + '\n'.join(body) + tail
io.open('/workspace/probe5/paths.html', 'w', encoding='utf-8').write(html)
print('paths.html written:', len(html), 'bytes · paths:', len(PATHS), '· steps:', sum(len(p[3]) for p in PATHS))
