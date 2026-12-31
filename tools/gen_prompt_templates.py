#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""صفحة «قوالب البرومبت» — من data/prompt_templates.json.

القوالب وصلت من محمد (تيليجرام ٣١ ديسمبر ٢٠٢٦) كنصوص إنجليزية جاهزة لبناء
مواقع. الصفحة بتعرضها كما هي (مفيش إعادة صياغة ولا إضافة)، ومعاها شرح عربي
لمين القالب ده، وزرار نسخ. الباقي (الهوية · CSP · og · i18n · البوت) بيضيفه
مسار النشر على كل صفحة.

  python3 tools/gen_prompt_templates.py            # يكتب prompts/index.html
  python3 tools/gen_prompt_templates.py --check    # 0 = مطابق
"""
import html
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'data', 'prompt_templates.json')
OUT = os.path.join(ROOT, 'prompts', 'index.html')

HEAD = """<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>قوالب برومبت لبناء المواقع — مكتبة عز</title>
<meta name="description" content="قوالب برومبت جاهزة لبناء أنواع مختلفة من المواقع: بورتفوليو، متجر، صفحة هبوط، منصة تعليمية، لوحة تحكم، ومدونة — مع نص كل قالب جاهز للنسخ.">
<link rel="canonical" href="https://ezz-library.pages.dev/prompts">
<link rel="stylesheet" href="/soc.css">
<link rel="manifest" href="/manifest.webmanifest">
<script src="/a11y.js?v=6436c32b" defer></script>
<style>
:root{--gold:#C8A45C;--ink:#0A1A33;--muted:#9FB0C7}
body{margin:0;background:#0A1A33;color:#E8EEF6;font-family:'Cairo',system-ui,sans-serif;line-height:1.9}
.wrap{max-width:900px;margin:0 auto;padding:28px 18px 60px}
h1{font-size:28px;color:#fff;margin:0 0 8px}
.lede{color:var(--muted);margin:0 0 24px}
.tpl{background:rgba(255,255,255,.04);border:1px solid rgba(200,164,92,.28);border-radius:14px;padding:16px;margin:0 0 16px}
.tpl h2{font-size:19px;color:var(--gold);margin:0 0 6px}
.tpl .n{color:var(--muted);font-size:13px}
pre{white-space:pre-wrap;word-break:break-word;background:rgba(0,0,0,.35);border-radius:10px;padding:12px;font-size:14px;direction:ltr;text-align:left;margin:10px 0}
button{background:var(--gold);color:#1A1206;border:0;border-radius:9px;padding:8px 14px;min-height:44px;font-weight:800;cursor:pointer;font-family:inherit}
button.done{background:#2F6B4F;color:#fff}
.note{background:rgba(200,164,92,.1);border-right:3px solid var(--gold);border-radius:10px;padding:14px;margin:22px 0}
.note b{color:var(--gold)}
/* (٣١ ديسمبر) السكيب-لينك كان بلا تنسيق في الصفحة دي، فبياخد أزرق المتصفح
   (rgb(0,0,238)) على خلفية #0A1A33 = تباين 1.85:1. نفس تنسيق style.css. */
.skip{position:absolute;inset-inline-start:1rem;top:-60px;background:var(--gold);color:#0A1A33;padding:8px 16px;z-index:99;border-radius:0 0 8px 8px;font-weight:800;text-decoration:none}
.skip:focus{top:0;outline:3px solid #fff;outline-offset:2px}
</style>
</head>
<body>
<a class="skip" href="#main">تخطي إلى المحتوى</a>
<main class="wrap" id="main">
<h1>قوالب برومبت لبناء المواقع</h1>
<p class="lede">قوالب جاهزة تُلصق كما هي في أي مساعد ذكاء اصطناعي. النص إنجليزي لأنه أدق في التوجيه، والشرح عربي. عدّل ما بين الأقواس <code>[ ]</code> قبل الإرسال.</p>
"""

TAIL = """</main>
<script>
document.querySelectorAll('button[data-copy]').forEach(function(b){
  b.addEventListener('click', function(){
    var pre = document.getElementById(b.getAttribute('data-copy'));
    if (!pre) return;
    navigator.clipboard.writeText(pre.innerText).then(function(){
      var t = b.textContent; b.textContent = 'اتنسخ ✓'; b.classList.add('done');
      setTimeout(function(){ b.textContent = t; b.classList.remove('done'); }, 1600);
    });
  });
});
</script>
</body>
</html>
"""


def ldjson(items):
    """ItemList للصفحة: يقول لمحرك البحث إن دي قائمة قوالب، مش صفحة نص."""
    els = []
    for i, it in enumerate(items, 1):
        if not it.get('prompt', '').lower().startswith(('build', 'create', 'design', 'after')):
            continue
        els.append('{"@type":"ListItem","position":%d,"name":%s}'
                   % (len(els) + 1, json.dumps(it['title'], ensure_ascii=False)))
    return ('<script type="application/ld+json">\n'
            '{"@context":"https://schema.org","@type":"ItemList",'
            '"name":"قوالب برومبت لبناء المواقع","inLanguage":"ar",'
            '"url":"https://ezz-library.pages.dev/prompts","numberOfItems":%d,'
            '"itemListElement":[%s]}\n</script>' % (len(els), ','.join(els)))


def build():
    with open(SRC, encoding='utf-8') as fh:
        d = json.load(fh)
    items = d.get('items') or []
    out = [HEAD.replace('</head>', ldjson(items) + '\n</head>')]
    for i, it in enumerate(items):
        if not it.get('prompt', '').lower().startswith(('build', 'create', 'design', 'after')):
            out.append('<div class="note"><b>%s:</b> %s</div>'
                       % (html.escape(it['title']), html.escape(it['prompt'])))
            continue
        out.append('<section class="tpl"><div class="n">قالب %d</div><h2>%s</h2>'
                   % (it['n'], html.escape(it['title'])))
        out.append('<pre id="p%d" dir="ltr">%s</pre>' % (i, html.escape(it['prompt'])))
        out.append('<button type="button" data-copy="p%d">انسخ القالب</button></section>' % i)
    out.append(TAIL)
    return ''.join(out)


def main(argv):
    doc = build()
    old = open(OUT, encoding='utf-8').read() if os.path.exists(OUT) else None
    if '--check' in argv:
        if old != doc:
            print('FAIL: prompts/index.html قديم — شغّل python3 tools/gen_prompt_templates.py')
            return 1
        print('OK: صفحة القوالب مطابقة للبيانات')
        return 0
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as fh:
        fh.write(doc)
    print('wrote prompts/index.html — %d bytes' % len(doc.encode()))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
