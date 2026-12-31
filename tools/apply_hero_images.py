#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يطبّق صور الهيرو على صفحات المكتبات — بعد كل المولّدات.

المشكلة اللي الأداة دي بتحلها (٢٨ ديسمبر ٢٠٢٦): `gen_islamic.py` و`gen_lit.py`
و`gen_life.py` بيعيدوا بناء صفحاتهم من قوالب مش بتعرف هيدر المكتبة ولا صور
الهيرو. فأي تشغيل لـ`chain.py` كان بيمسح من الصفحات دي: رابط `hero-images.css`،
ووسمي preload للصورتين، وكلاس `lib-<slug>` على الهيرو — وبعدها بوابة
`check_hero_images.py` بتفشل، وحد كان بيصلّحها بالإيد كل مرة.

الأداة idempotent: لو الصفحة سليمة ماتلمسهاش. وبتحترم المانيفست
`data/lib_hero_images.json` (هو مصدر الحقيقة: الصفحة والسلَج والملفين).

  python3 tools/apply_hero_images.py .          # يطبّق
  python3 tools/apply_hero_images.py . --check  # يفحص بس (exit 1 لو ناقص)
"""
import json
import os
import re
import sys

MANIFEST = 'data/lib_hero_images.json'
CSS = '/hero-images.css'


def hero_ext(root, slug):
    """الامتداد الحقيقي لصورة الهيرو على القرص (٣١ ديسمبر ٢٠٢٦).

    ٢٣ قسم من ٢٩ صورتهم `.webp` بس، والوسم كان بيحط `.jpg` دايمًا → 404 على
    ٦٥ صفحة. بنختار الموجود فعلًا، والافتراضي `.jpg` لو مفيش حاجة.
    """
    for ext in ('.webp', '.jpg', '.png'):
        if os.path.exists(os.path.join(root, 'img', 'lib-%s-hero%s' % (slug, ext))):
            return ext
    return '.jpg'


def preloads(slug, root='.'):
    ext = hero_ext(root, slug)
    return ('<link rel="preload" as="image" href="/img/lib-%s-hero-mobile%s" media="(max-width:640px)">\n'
            '<link rel="preload" as="image" href="/img/lib-%s-hero%s" media="(min-width:641px)">\n'
            '<link rel="stylesheet" href="%s">\n' % (slug, ext, slug, ext, CSS))


def discover(root, check=False):
    """أي صفحة عليها كلاس lib-<slug> لازم تحمّل hero-images.css.

    الرابط في المانيفست بيغطي الـ١٧ مكتبة بس. صفحات الأقسام (/catalog/s/*.html)
    وصفحات بتتولّد بمولّدات برّه الريبو كانت بتطلع بالكلاس من غير الرابط،
    فالصورة ما بتظهرش أبدًا. الاكتشاف هنا بيخلّي أي قسم جديد يتولّد صح من الأول.
    """
    found = []
    repaired = []
    skip = {'.git', 'node_modules', 'functions', 'pagefind'}
    for dirpath, dirnames, files in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in skip and not d.startswith('.')]
        for fn in files:
            if not fn.endswith('.html'):
                continue
            p = os.path.join(dirpath, fn)
            rel = os.path.relpath(p, root)
            with open(p, encoding='utf-8', errors='ignore') as f:
                h = f.read()
            m = re.search(r'<body[^>]*class="([^"]*)"', h)
            if not m:
                continue
            # إصلاح ذاتي للموجود: مسار مكرر lib-lib- أو امتداد مش موجود على القرص
            h2 = h.replace('/img/lib-lib-', '/img/lib-')

            def _fix_ext(mm):
                slug_, mob = mm.group(1), mm.group(2) or ''
                for ext in ('.webp', '.jpg', '.png'):
                    if os.path.exists(os.path.join(root, 'img', 'lib-%s-hero%s%s' % (slug_, mob, ext))):
                        return '/img/lib-%s-hero%s%s' % (slug_, mob, ext)
                return mm.group(0)
            h3 = re.sub(r'/img/lib-([a-z0-9-]+?)-hero(-mobile)?\.(?:jpg|webp|png)', _fix_ext, h2)
            if h3 != h:
                repaired.append(rel)
                if not check:
                    with open(p, 'w', encoding='utf-8') as w:
                        w.write(h3)
                h = h3
            slugs = [c for c in m.group(1).split() if c.startswith('lib-') and c != 'lib-shell']
            if slugs and rel != 'index.html':  # الرئيسية ليها نظام هيرو خاص (home-hero-v2.css)
                # (٣١ ديسمبر ٢٠٢٦) الكلاس جاي «lib-life»، وpreloads بيبني
                # «/img/lib-%s-hero» فبيبقى «lib-lib-life-hero» → ٤٠٤ على ٦٥
                # صفحة. البادئة بتتشال هنا مرة واحدة، والمانيفست بيفضل زي ما هو.
                found.append((rel, slugs[0][4:]))
    if repaired:
        print('إصلاح مسارات/امتدادات صور: %d صفحة' % len(repaired))
    return found


def ensure_css_link(root, rel, slug, check):
    p = os.path.join(root, rel)
    with open(p, encoding='utf-8') as f:
        h = f.read()
    if CSS in h:
        return 'ok'
    if '</head>' not in h:
        return 'no-head'
    if check:
        return 'diff'
    with open(p, 'w', encoding='utf-8') as f:
        f.write(h.replace('</head>', preloads(slug, root) + '</head>', 1))
    return 'fixed'


def apply_one(root, lib, check):
    slug = lib.get('slug')
    page = (lib.get('page') or '').lstrip('/')
    p = os.path.join(root, page)
    if not slug or not os.path.exists(p):
        return ('missing', page)
    with open(p, encoding='utf-8') as f:
        h = f.read()
    orig = h

    # ١) رابط الـCSS + وسوم preload — قبل </head> مباشرة
    if CSS not in h:
        if '</head>' not in h:
            return ('no-head', page)
        h = h.replace('</head>', preloads(slug, root) + '</head>', 1)

    # ٢) كلاس المكتبة على الهيرو
    if 'lib-%s' % slug not in h:
        m = re.search(r'<section[^>]*class="hero(?![\w-])[^"]*"', h)
        if m:
            tag = m.group(0)
            new = tag.replace('class="hero', 'class="hero lib-%s' % slug, 1)
            # لو الكلاس مش في الآخر، بنحافظ على ترتيب باقي الكلاسات
            h = h[:m.start()] + new + h[m.end():]
        else:
            return ('no-hero', page)

    if h == orig:
        return ('ok', page)
    if check:
        return ('diff', page)
    with open(p, 'w', encoding='utf-8') as f:
        f.write(h)
    return ('fixed', page)


def main(argv):
    root = [a for a in argv[1:] if not a.startswith('--')]
    root = root[0] if root else '.'
    check = '--check' in argv
    man = json.load(open(os.path.join(root, MANIFEST), encoding='utf-8'))
    libs = man.get('libraries') or []
    counts = {}
    bad = []
    for lib in libs:
        state, page = apply_one(root, lib, check)
        counts[state] = counts.get(state, 0) + 1
        if state in ('missing', 'no-head', 'no-hero', 'diff'):
            bad.append('%s (%s)' % (page, state))
    # ٢) أي صفحة عليها كلاس lib-<slug> لازم يكون معاها الرابط (صفحات الأقسام)
    disc = discover(root, check)
    for rel, slug in disc:
        state = ensure_css_link(root, rel, slug, check)
        counts['sec-' + state] = counts.get('sec-' + state, 0) + 1
        if state in ('no-head', 'diff'):
            bad.append('%s (%s)' % (rel, state))

    print('صور الهيرو: %d مكتبة · %d صفحة عليها كلاس · %s' % (len(libs), len(disc),
          ' · '.join('%s %d' % (k, v) for k, v in sorted(counts.items()))))
    if bad:
        for b in bad:
            print('  ✗ %s' % b)
        print('FAIL: %d صفحة محتاجة صور هيرو' % len(bad))
        return 1
    print('OK: كل مكتبة عليها صورتها وكلاسها')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
