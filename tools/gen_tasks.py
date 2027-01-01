#!/usr/bin/env python3
"""Build /tasks.html: «ابدأ من مهمتك» — each task leads to three library tools.

The three tools per task are chosen from resources.json by keyword, so the page
always points at real, current records. Run from the repo root:
    python3 tools/gen_tasks.py
"""
import json
import sys

TASKS = [
    ('اكتب سيرة ذاتية', 'سيرة ذاتية', ['سيرة', 'cv', 'resume']),
    ('لخّص بحثًا أو مقالًا', 'تلخيص', ['تلخيص', 'summar', 'ملخص']),
    ('جهّز رأيًا قانونيًا', 'قانون', ['قانون', 'تشريع', 'محام', 'legal']),
    ('ترجم نصًا', 'ترجمة', ['ترجم', 'translat']),
    ('صمّم عرضًا تقديميًا', 'عروض', ['عرض', 'presentation', 'slides']),
    ('حلّل بيانات', 'بيانات', ['بيانات', 'data', 'تحليل', 'إحصا']),
    ('اتعلم مهارة جديدة', 'تعلّم', ['دورة', 'كورس', 'course']),
    ('ابدأ مشروعك', 'مشروع', ['مشروع', 'دراسة جدوى', 'ريادة', 'business']),
]

CSS = """
:root{--navy:#0A1A33;--gold:#C8A45C;--gold2:#E7CE94;--paper:#F7F8FA;--ink:#0F1C2E;--muted:#5C6F87;--line:#E3E8EF;--font:'Cairo','Tajawal','Segoe UI',Tahoma,system-ui,sans-serif}
*{box-sizing:border-box}
body{margin:0;font-family:var(--font);background:var(--paper);color:var(--ink);line-height:1.9}
a{color:inherit;text-decoration:none}
.wrap{width:min(1000px,94vw);margin-inline:auto}
.hdr{background:var(--navy);color:#fff;padding:.8rem 0;border-bottom:1px solid rgba(200,164,92,.3)}
.hdr a{color:var(--gold2);font-weight:700;font-size:.9rem}
.hdr h1{font-size:1.1rem;margin:.2rem 0 0}
.intro{color:var(--muted);margin:1rem 0 1.4rem}
.task{background:var(--bg-surface);border:1px solid var(--line);border-radius:16px;padding:1rem 1.1rem;margin-bottom:1rem}
.task h2{font-size:1.05rem;margin:0 0 .1rem;color:var(--navy)}
.task .sub{color:var(--muted);font-size:.82rem;margin-bottom:.7rem}
.tools{display:grid;gap:.6rem;grid-template-columns:repeat(auto-fit,minmax(220px,1fr))}
.tool{border:1px solid var(--line);border-radius:12px;padding:.7rem .8rem;background:var(--bg-surface-2)}
.tool b{display:block;font-size:.95rem}
.tool span{display:block;color:var(--muted);font-size:.8rem;margin:.2rem 0 .5rem}
.tool a{display:inline-block;background:var(--navy);color:#fff;font-size:.8rem;font-weight:700;padding:.4rem .7rem;border-radius:9px}
.tool a.arch{background:var(--bg-surface-2);color:var(--navy);margin-inline-start:.3rem}
/* (١ يناير ٢٠٢٧) القاعدة الليلية كانت في tasks.html بس (2680a3f)، فأول
   تشغيل للـchain مسحها من المخرج. المولّد هو اللي لازم يكتبها. */
html[data-theme="dark"] .tool a.arch{color:var(--text-on-dark-muted-2)}
"""


def pick(res, keys, n=3):
    out = []
    for r in res:
        blob = (r.get('n', '') + ' ' + r.get('e', '') + ' ' + r.get('d', '') + ' ' + r.get('t', '')).lower()
        if any(k.lower() in blob for k in keys):
            out.append(r)
        if len(out) >= n:
            break
    return out


def main():
    data = json.load(open('resources.json', encoding='utf-8'))
    res = data['resources']
    blocks = []
    for title, sub, keys in TASKS:
        picked = pick(res, keys)
        if not picked:
            continue
        cards = []
        for r in picked:
            arch = ('<a class="arch" href="%s" target="_blank" rel="noopener noreferrer">نسخة مؤرشفة</a>' % r['arch']) if r.get('arch') else ''
            cards.append('<div class="tool"><b>%s</b><span>%s</span><a href="%s" target="_blank" rel="noopener noreferrer">افتح الأداة</a>%s</div>' % (r['n'], (r.get('d') or '')[:110], r['u'], arch))
        blocks.append('<section class="task"><h2>%s</h2><div class="sub">%s — ٣ أدوات مختارة من المكتبة</div><div class="tools">%s</div></section>' % (title, sub, ''.join(cards)))
    html = ('<!doctype html>\n<html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="google" content="notranslate">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            '<meta http-equiv="Content-Security-Policy" content="default-src \'self\'; script-src \'self\' \'unsafe-inline\' https:; style-src \'self\' \'unsafe-inline\'; img-src \'self\' data: https:; connect-src \'self\' https:; font-src \'self\' data:; object-src \'none\'; base-uri \'self\'; form-action \'self\'">'
            '<title>ابدأ من مهمتك | مكتبة عز للذكاء الاصطناعي</title>'
            '<meta name="description" content="اختار مهمتك وهاتها في ٣ أدوات مجانية من المكتبة.">'
            '<link rel="canonical" href="https://ezz-library.pages.dev/tasks">'
            '<link rel="stylesheet" href="fonts.css"><style>%s</style></head><body><a class="skip" href="#main">تخطي إلى المحتوى</a>'
            '<header class="hdr"><div class="wrap"><a href="index.html">→ مكتبة عز</a><h1>ابدأ من مهمتك</h1></div></header>'
            '<main class="wrap" id="main"><p class="intro">اختار اللي عايز تعمله، وهتلاقي ٣ أدوات مجانية من المكتبة تخلصه بيها.</p>%s</main><script src="count.js"></script><script src="a11y.js" defer></script></body></html>\n') % (CSS, ''.join(blocks))
    open('tasks.html', 'w', encoding='utf-8').write(html)
    print('tasks.html written: %d tasks' % len(blocks))
    return 0


if __name__ == '__main__':
    sys.exit(main())
