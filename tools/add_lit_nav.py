# -*- coding: utf-8 -*-
"""يضيف «مكتبة الأدب» لتنقل كل صفحة، بعد أقرب رابط مكتبة موجود (الإسلامية ← التعليمية ← الفهرس الشامل).
آمن: idempotent (مش بيضيف مرتين)، ومش بيلمس صفحات lit/ نفسها.
التشغيل من جذر المستودع:  python3 tools/add_lit_nav.py [--dry]
"""
import re, sys, pathlib

ROOT = pathlib.Path('.')
dry = '--dry' in sys.argv
NAV_RE = re.compile(r'(<nav\b[^>]*>)(.*?)(</nav>)', re.S)
MORE_RE = re.compile(r'(</a>)(\s*<div[^>]*class="[^"]*\bnav-more\b)')
FAV_RE = re.compile(r'<a\b[^>]*class="[^"]*\bnav-fav\b[^>]*>.*?</a>', re.S)
EDU_RE = re.compile(r'<a\b[^>]*>\s*المكتبة التعليمية\s*</a>')
ISL_RE = re.compile(r'<a\b[^>]*>\s*المكتبة الإسلامية\s*</a>')

changed, skipped, already = [], [], []

for p in sorted(ROOT.rglob('*.html')):
    if p.parts[0] in ('node_modules', 'lit'):
        continue
    try:
        src = p.read_text(encoding='utf-8')
    except Exception:
        continue
    m = NAV_RE.search(src)
    if not m:
        skipped.append(str(p)); continue
    inner = m.group(2)
    if 'lit/index.html' in inner:
        already.append(str(p)); continue
    rel = '../' * (len(p.parts) - 1)
    new_a = '<a href="%slit/index.html" data-i18n="navLit">مكتبة الأدب</a>' % rel
    mm = MORE_RE.search(inner)
    if mm:                                   # قبل قائمة «المزيد» = بند ظاهر في الشريط
        new_inner = inner[:mm.start(1)] + inner[mm.start(1):mm.end(1)] + new_a + inner[mm.end(1):]
    else:
        anchor = FAV_RE.search(inner) or EDU_RE.search(inner) or ISL_RE.search(inner)
        if not anchor:
            skipped.append(str(p)); continue
        new_inner = inner[:anchor.end()] + new_a + inner[anchor.end():]
    out = src[:m.start(2)] + new_inner + src[m.end(2):]
    changed.append(str(p))
    if not dry:
        p.write_text(out, encoding='utf-8')

print('changed:', len(changed))
for c in changed[:60]: print('  +', c)
print('already had lit link:', len(already))
print('no nav / no islamic link:', len(skipped))


# --- نص الواجهة الإنجليزية: navLit ---
app = ROOT / 'app.js'
if app.exists():
    js = app.read_text(encoding='utf-8')
    if 'navLit' in js:
        print('app.js: navLit already present')
    else:
        k = js.find('navIsl')
        if k == -1:
            print('app.js: navIsl not found - add navLit manually')
        else:
            eol = js.find('\n', k)
            if eol == -1:
                eol = len(js)
            line_start = js.rfind('\n', 0, k) + 1
            indent = re.match(r'[ \t]*', js[line_start:]).group(0)
            if not dry:
                app.write_text(js[:eol] + '\n' + indent + 'navLit: "Literature Library",' + js[eol:], encoding='utf-8')
            print('app.js: navLit added')
