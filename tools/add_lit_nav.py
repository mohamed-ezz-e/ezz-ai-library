# -*- coding: utf-8 -*-
"""يضيف «مكتبة الأدب» لتنقل كل صفحة، بعد أقرب رابط مكتبة موجود (الإسلامية ← التعليمية ← الفهرس الشامل).
آمن: idempotent (مش بيضيف مرتين)، ومش بيلمس صفحات lit/ نفسها.
التشغيل من جذر المستودع:  python3 tools/add_lit_nav.py [--dry]
"""
import re, sys, pathlib

ROOT = pathlib.Path('.')
dry = '--dry' in sys.argv
check = '--check' in sys.argv
NAV_RE = re.compile(r'(<nav\b[^>]*>)(.*?)(</nav>)', re.S)
MORE_RE = re.compile(r'(</a>)(\s*<div[^>]*class="[^"]*\bnav-more\b)')
FAV_RE = re.compile(r'<a\b[^>]*class="[^"]*\bnav-fav\b[^>]*>.*?</a>', re.S)
EDU_RE = re.compile(r'<a\b[^>]*>\s*المكتبة التعليمية\s*</a>')
ISL_RE = re.compile(r'<a\b[^>]*>\s*المكتبة الإسلامية\s*</a>')

changed, skipped, already, dup = [], [], [], []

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
    # الرابط النظيف هو الصح: /lit مش /lit/index.html — التاني كان بيعدّي 308 لـ/lit/
    # اللي كان بيرجّع الصفحة القديمة (من غير شل). اتصلّح ٢٩ ديسمبر.
    # لينك مكرر = عيب ظاهر في الشريط (حصل ٢٩ ديسمبر: ٢١٢ صفحة بقى فيها ٣ لينكات).
    if inner.count('data-i18n="navLit"') > 1:
        dup.append(str(p)); continue
    # لينك `href="lit"` (من غير سلاش) بيعمل 308 لـ/lit/ — والبوابة بتحسبه مكسور.
    # الشرط بقى يقبل بس `lit/` أو `lit/index.html`.
    if re.search(r'href="[^"]*lit/(?:index\.html)?"', inner) or 'navLit' in inner:
        if 'lit/index.html' in inner:          # توحيد الرابط القديم على النظيف
            fixed = src.replace(m.group(0), m.group(1) + inner.replace('lit/index.html', 'lit') + m.group(3))
            p.write_text(fixed, encoding='utf-8')
        already.append(str(p)); continue
    rel = '../' * (len(p.parts) - 1)
    new_a = '<a href="%slit/" data-i18n="navLit">مكتبة الأدب</a>' % rel
    # مش بنستخدم MORE_RE: \bnav-more\b بيطابق «nav-more-panel» كمان، فاللينك كان
    # بينزل جوّه لوحة «المزيد» المخفية (display:none) — قياس ٢٩ ديسمبر: عرض ٠×٠
    # على ٣٢٠ و٣٩٠ و١٢٨٠. الصح: بعد أول «المفضلة» في الشريط الظاهر.
    anchor = FAV_RE.search(inner) or EDU_RE.search(inner) or ISL_RE.search(inner)
    if not anchor:
        skipped.append(str(p)); continue
    new_inner = inner[:anchor.end()] + new_a + inner[anchor.end():]
    out = src[:m.start(2)] + new_inner + src[m.end(2):]
    changed.append(str(p))
    if not (dry or check):
        p.write_text(out, encoding='utf-8')

print(('ناقص: %d صفحة' % len(changed)) if check else ('changed: %d' % len(changed)))
for c in changed[:60]: print('  +', c)
print('already had lit link:', len(already))
if dup:
    print('FAIL — لينك «مكتبة الأدب» مكرر في %d صفحة: %s' % (len(dup), ', '.join(dup[:5])))
print('no nav / no islamic link:', len(skipped))


# --- بوابة: كل صفحة فيها شريط لازم يكون فيه لينك «مكتبة الأدب» ---
# سبب الوجود: قوالب الهيدر في المولّدات مش عارفة navLit، فأي run للchain كان
# بيمسح اللينك من ١٦ صفحة في life/ بهدوء (اتكشف ٢٩ ديسمبر). الفحص ده بيفشل
# بدل ما المخرج يبوظ بصمت.
if check:
    app = ROOT / 'app.js'
    js_missing = app.exists() and 'navLit' not in app.read_text(encoding='utf-8')
    if changed or js_missing:
        print('FAIL — %d صفحة فيها شريط ومن غير لينك «مكتبة الأدب»%s'
              % (len(changed), ' + app.js بلا navLit' if js_missing else ''))
        for c in changed[:40]:
            print('  -', c)
        sys.exit(1)
    print('OK — لينك «مكتبة الأدب» موجود في شريط %d صفحة' % len(already))
    sys.exit(0)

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
