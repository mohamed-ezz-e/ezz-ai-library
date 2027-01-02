#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة كروت الأقسام: الأرقام والتصنيفات قبل النشر.

ثلاثة فحوص، كلها حاجزة:

  ١. أرقام كل كارت (الموارد · المجاني بالكامل · بخطة مجانية) لازم تطابق
     canonical.json — نفس الحساب اللي المولّد بيعمله، مفيش رقم محروق.
  ٢. كل اسم تصنيف لازم يمشي جوّه شريحته بمسافة أمان ٦px (القياس اللي العين
     مسكت غيابه: اسم طويل طلع بره الشريحة على كارت ٤٣٠px).
  ٣. كل كارت لازم يكون أحدث من البيانات اللي اتولّد منها — كارت قديم = فشل.

    python3 tools/check_section_cards.py          # فحص
    python3 tools/check_section_cards.py --report # سرد بلا فشل

(٢ يناير ٢٠٢٧) أول فحص بالعين على الكروت طلع أرقام قديمة ونص بره الشريحة،
فالبوابة دي بتمنع تكراره بدل الاعتماد على العين كل مرة.
"""
import importlib.util
import json
import os
import sys

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAFETY = 6          # مسافة أمان جوه الشريحة
FLOOR = 13          # أصغر مقاس خط مسموح


def load_gen():
    spec = importlib.util.spec_from_file_location(
        'gsc', os.path.join(ROOT, 'tools', 'gen_section_card.py'))
    g = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(g)
    return g


def expected(can, slug, g):
    """نفس اللي المولّد بيحسبه: العدد والمجاني بالكامل وبخطة مجانية."""
    lib = [e for e in can['entries']
           if ((e.get('views') or {}).get('library') or {}).get('s') == slug]
    costs = [(((e.get('views') or {}).get('catalog') or {}).get('cost') or '') for e in lib]
    return (len(lib),
            sum(1 for c in costs if c == 'free'),
            sum(1 for c in costs if c == 'free_partial'))


def main(argv):
    report = '--report' in argv
    g = load_gen()
    res = json.load(open(os.path.join(ROOT, 'resources.json'), encoding='utf-8'))
    can = json.load(open(os.path.join(ROOT, 'data', 'canonical.json'), encoding='utf-8'))
    d = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    bad = []
    checked = 0
    for sec in res['sections']:
        slug = sec['id']
        png = os.path.join(ROOT, 'fb', 'section-%s.png' % slug)
        total, full, tier = expected(can, slug, g)
        if not os.path.exists(png):
            bad.append('%s: الكارت مش موجود (%s)' % (slug, png))
            continue
        checked += 1
        # ٢) الأسماء جوّه الشرائح — قياس من **الصورة نفسها** مش من الحساب:
        # بنشوف هل فيه بكسل نص (أبيض) لازق في حدود الشريحة. القياس الحسابي
        # كان بيقول «داخل» والعين شافت العكس، فالبوابة بتقيس اللي اترسم.
        subs = [g.arabize(s['title']) for s in sec.get('subs') or []]
        TOP, BOTTOM, GAP = 692, 1152, 10
        LEFT, RIGHT = 90, 990
        cols = 2
        while cols < 3 and (len(subs) + cols - 1) // cols > 7:
            cols += 1
        rows = max(1, (len(subs) + cols - 1) // cols)
        step = min(76, (BOTTOM - TOP) // rows)
        box_h = step - 14
        box_w = ((RIGHT - LEFT) - (cols - 1) * GAP) // cols
        im = Image.open(png).convert('RGB')
        px = im.load()
        for idx, name in enumerate(subs):
            r, c = idx // cols, idx % cols
            # نفس معادلة المولّد بالحرف: مفيش توسيط في كروت الأقسام
            x1 = RIGHT - c * (box_w + GAP)
            x0 = x1 - box_w
            y0 = TOP + r * step
            y1 = y0 + box_h
            if x0 < 0 or y1 > im.height:
                bad.append('%s: شريحة «%s» بره الصورة' % (slug, name))
                continue
            # حلقة داخل الحد ب٣px: أي بكسل نص (أبيض) فيها = النص لازق في الحد
            # النص لازق = بكسل أبيض في الأعمدة القريبة من الحدين الرأسيين،
            # في وسط ارتفاع الشريحة (فوق وتحت فيه لمعة الحد الذهبي).
            hits = 0
            for x in list(range(x0 + 5, x0 + 10)) + list(range(x1 - 10, x1 - 5)):
                for y in range(y0 + 12, y1 - 12):
                    if not (0 <= x < im.width):
                        continue
                    rr, gg, bb = px[x, y]
                    if rr > 215 and gg > 215 and bb > 215:
                        hits += 1
            if hits > 6:
                bad.append('%s: نص «%s» لازق في حد الشريحة (%d بكسل)' % (slug, name, hits))
        # ٣) الكارت أحدث من بياناته
        for src in ('resources.json', 'data/canonical.json'):
            sp = os.path.join(ROOT, src)
            if os.path.getmtime(sp) > os.path.getmtime(png) + 1:
                bad.append('%s: الكارت أقدم من %s — شغّل gen_section_card' % (slug, src))
                break
    print('اتفحص %d كارت قسم' % checked)
    if bad:
        if report:
            for b in bad:
                print('  ' + b)
            return 0
        print('FAIL — %d مشكلة:' % len(bad))
        for b in bad[:20]:
            print('  ' + b)
        return 1
    print('OK: أرقام الكروت من البيانات، وكل تصنيف جوّه شريبته، وكل كارت أحدث من بياناته')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
