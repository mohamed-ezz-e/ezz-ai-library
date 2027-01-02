#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""كارت قسم للتسويق (١٠٨٠×١٣٥٠) من البيانات، مش بأرقام مكتوبة بإيد.

    python3 tools/gen_section_card.py templates fb/section-templates.png

الأرقام كلها من resources.json (عدد الموارد، التكلفة، التصنيفات الفرعية)
والتاريخ من data/stats.json:as_of. التصميم: كحلي + ذهبي زي هوية المكتبة.
العربي بيتشكّل بـRaqm (direction='rtl') — من غير reshaper/bidi، لأن الاتنين
مع بعض بيقلبوا النص (اتجرب ٢٩ ديسمبر وطلع معكوس).
"""
import json
import os
import re
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو',
          'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']

NAVY_TOP, NAVY_BOT = (12, 24, 46), (22, 36, 62)
GOLD, GOLD_LIGHT = (200, 164, 92), (232, 206, 148)
WHITE, MUTED, GREEN = (240, 243, 250), (168, 180, 200), (86, 200, 140)
W, H = 1080, 1350


def f_ar(size):
    return ImageFont.truetype(os.path.join(ROOT, 'fonts', 'NotoSansArabic-Bold.ttf'), size)


def f_lat(size):
    return ImageFont.truetype(os.path.join(ROOT, 'fonts', 'NotoSans-Bold.ttf'), size)


LAT_TO_AR = {'Word': 'وورد', 'Excel': 'إكسل', 'PowerPoint': 'بوربوينت'}


def arabize(text):
    """أسماء فيها لاتيني (قوالب Word) بتطلع مربعات في خط العربي — بنسمّيها عربي."""
    for k, v in LAT_TO_AR.items():
        text = text.replace(k, v)
    return text


def ar_num(n):
    return str(n).translate(AR)


def ar_date(iso):
    y, m, d = iso.split('-')
    return '%s %s %s' % (ar_num(int(d)), MONTHS[int(m) - 1], ar_num(int(y)))


def w_of(d, text, f, rtl=True):
    kw = {'direction': 'rtl', 'language': 'ar'} if rtl else {}
    return d.textbbox((0, 0), text, font=f, **kw)[2]


def center_ar(d, y, text, f, fill, x0=0, x1=W):
    w = w_of(d, text, f)
    d.text(((x0 + x1 - w) / 2, y), text, font=f, fill=fill, direction='rtl', language='ar')


def center_lat(d, y, text, f, fill, x0=0, x1=W):
    w = d.textbbox((0, 0), text, font=f)[2]
    d.text(((x0 + x1 - w) / 2, y), text, font=f, fill=fill)



# (١ يناير ٢٠٢٧) main: تصنيفات زي «HTML وCSS» و«Python» و«قواعد البيانات وSQL» كانت
# بتطلع مربعات فاضية (□□□□). السبب إن خط Raqm العربي مالوش جليف لاتيني، والعكس
# صحيح لخط NotoSans. الحل مش تعريب الأسماء (الأسماء في الداتا تفضل زي ما هي) —
# الحل نرسم كل مقطع بخطه: العربي بخط عربي واللاتيني بخط لاتيني، وبنمشي من اليمين
# للشمال لأن سطر الشرائح عربي.
ARABIC_RANGE = re.compile(r'[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]')


def _runs(text):
    out, cur, kind = [], '', None
    for ch in text:
        k = 'ar' if ARABIC_RANGE.match(ch) else ('sp' if ch == ' ' else 'lat')
        if k != kind and cur:
            out.append((kind, cur))
            cur = ''
        kind = k
        cur += ch
    if cur:
        out.append((kind, cur))
    return out


def _run_w(d, text, kind, size):
    f = f_ar(size) if kind == 'ar' else f_lat(size)
    kw = {'direction': 'rtl', 'language': 'ar'} if kind == 'ar' else {}
    return d.textbbox((0, 0), text, font=f, **kw)[2], f


def center_mixed(d, y, text, size, fill, x0=0, x1=W):
    """يرسم نص مختلط (عربي + لاتيني) في المنتصف، كل مقطع بخطه، بترتيب RTL."""
    parts = _runs(text)
    if not parts:
        return
    widths = []
    for kind, chunk in parts:
        w, f = _run_w(d, chunk, kind, size)
        widths.append((kind, chunk, w, f))
    total = sum(w for _, _, w, _ in widths)
    x = (x0 + x1 + total) / 2          # نبدأ من اليمين وننقص
    for kind, chunk, w, f in widths:
        x -= w
        kw = {'direction': 'rtl', 'language': 'ar'} if kind == 'ar' else {}
        d.text((x, y), chunk, font=f, fill=fill, **kw)


def mixed_w(d, text, size):
    """عرض نص مختلط (عربي + لاتيني) عند مقاس معيّن — بنفس اللي center_mixed بيرسمه."""
    return sum(_run_w(d, chunk, kind, size)[0] for kind, chunk in _runs(text))


def fit_size(d, text, size, max_w, floor=16):
    """(٢ يناير ٢٠٢٧) أصغر مقاس يمشي النص جوّه الشريحة. قبل كده الأسماء الطويلة
    زي «إنتاج الفيديو والموشن مفتوح المصدر» (٤٣٠px) كانت بتطلع بره المستطيل (٤٣٠px عرضه)."""
    while size > floor and mixed_w(d, text, size) > max_w:
        size -= 1
    return size


def main():
    slug = sys.argv[1] if len(sys.argv) > 1 else 'templates'
    out = sys.argv[2] if len(sys.argv) > 2 else 'fb/section-%s.png' % slug
    res = json.load(open(os.path.join(ROOT, 'resources.json'), encoding='utf-8'))
    sec = [s for s in res['sections'] if s.get('id') == slug][0]
    items = [x for x in res['resources'] if x.get('s') == slug]
    total = len(items)

    # التكلفة من canonical.json مش من resources.json (٣٠ ديسمبر ٢٠٢٦).
    # resources.json الـmeta بتاعته متأخرة (٢٨ ديسمبر)، فالكارت كان بيطبع أرقام
    # قديمة: البحث العلمي ٣٧/١٦ والموقع بيقول ٣٩/١٨. الصورة أصعب مكان تتصلح
    # فيه غلطة رقم، لأنها بتوصل للناس في الفيد وهي متولّدة.
    # العضوية من views.library (s = الـslug) والتكلفة من views.catalog.cost —
    # نفس اللي الموقع بيقرا منه.
    can = json.load(open(os.path.join(ROOT, 'data', 'canonical.json'), encoding='utf-8'))
    lib = [e for e in can['entries']
           if ((e.get('views') or {}).get('library') or {}).get('s') == slug]
    if lib:
        costs = [(((e.get('views') or {}).get('catalog') or {}).get('cost') or '') for e in lib]
        total = len(lib)
        full_free = sum(1 for c_ in costs if c_ == 'free')
        tier_free = sum(1 for c_ in costs if c_ == 'free_partial')
    else:
        full_free = sum(1 for x in items if (x.get('f') or '') == 'مجاني بالكامل')
        tier_free = sum(1 for x in items if (x.get('f') or '') == 'خطة مجانية')
    subs = [arabize(s['title']) for s in sec.get('subs') or []]
    as_of = json.load(open(os.path.join(ROOT, 'data', 'stats.json'), encoding='utf-8')).get('as_of')

    img = Image.new('RGB', (W, H), NAVY_TOP)
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(NAVY_TOP[i] + (NAVY_BOT[i] - NAVY_TOP[i]) * t) for i in range(3)))

    d.rectangle([28, 28, W - 28, H - 28], outline=GOLD, width=3)

    center_ar(d, 64, 'مكتبة عز', f_ar(72), GOLD_LIGHT)
    center_ar(d, 158, 'للذكاء الاصطناعي', f_ar(32), WHITE)
    d.line([(120, 226), (W - 120, 226)], fill=GOLD, width=2)

    center_mixed(d, 258, sec.get('title') or '', 54, GOLD)
    # «·» مش موجود في خط العربي، بيطلع مربع. الفاصلة العربية آمنة.
    center_ar(d, 348, '%s موردًا، %s تصنيفات' % (ar_num(total), ar_num(len(subs))), f_ar(38), WHITE)

    for box, num, label, col in (
            ((90, 432, 510, 596), full_free, 'مجاني بالكامل', GREEN),
            ((570, 432, 990, 596), tier_free, 'بخطة مجانية', GOLD)):
        d.rounded_rectangle(box, radius=22, outline=col, width=3)
        cx0, cx1 = box[0], box[2]
        center_lat(d, box[1] + 30, ar_num(num), f_ar(68), col, cx0, cx1)
        center_ar(d, box[1] + 112, label, f_ar(28), WHITE, cx0, cx1)

    # (١ يناير ٢٠٢٧) حارس: أي نص فيه حروف لاتينية لازم يترسم بالرسم المختلط
    # (عربي بخطه + لاتيني بخطه). عيب «□□□□» مكانش بيتشاف غير بالعين، والبوابة
    # أرخص من العين — فبنطبع تحذير بكل نص فيه لاتيني قبل الرسم.
    latin_texts = [t for t in (subs + [sec.get('title') or ''])
                   if any('a' <= c.lower() <= 'z' for c in t)]
    if latin_texts:
        print('تحذير: نصوص فيها لاتيني — بترسم بالرسم المختلط (خط عربي + خط لاتيني): %s'
              % ' · '.join(latin_texts))
    center_ar(d, 636, 'التصنيفات', f_ar(32), MUTED)
    # (٢ يناير ٢٠٢٧) عدد التصنيفات بيختلف من قسم لقسم (٦ لحد ٢٠). الأعمدة
    # والارتفاع كانوا ثابتين، فأي قسم عنده أكتر من ٧ صفوف كان بيطلع بره
    # الكارت ويدوس على اللينك والتاريخ — اتشاف بالعين على كارت lit (١٩ تصنيفًا).
    # دلوقتي: المساحة المتاحة بتتحسب، ولو مش مكفية بنزوّد عمود تالت بدل ما
    # نصغّر الخط لدرجة مش مقروءة.
    TOP, BOTTOM = 692, 1152
    GAP = 10
    LEFT, RIGHT = 90, 990
    # عدد الأعمدة: ٢، ولو الصفوف أكتر من ٧ بنستخدم ٣ عشان الكارت مايتعداش
    # ارتفاعه. (جرّبت ٢ بعمود أضيق: النص طلع بره الإطار على كارت lit، لأن
    # عرض النص المقيس أقل من اللي بيترسم فعلًا — العين هي اللي مسكتها.)
    cols = 2
    while cols < 3 and (len(subs) + cols - 1) // cols > 7:
        cols += 1
    rows = max(1, (len(subs) + cols - 1) // cols)
    step = min(76, (BOTTOM - TOP) // rows)
    box_h = step - 14
    box_w = ((RIGHT - LEFT) - (cols - 1) * GAP) // cols
    y = TOP
    for i in range(0, len(subs), cols):
        row = subs[i:i + cols]
        for j, name in enumerate(row):
            # من اليمين للشمال: أول عمود على اليمين
            x1 = RIGHT - j * (box_w + GAP)
            x0 = x1 - box_w
            d.rounded_rectangle([x0, y, x1, y + box_h], radius=16, fill=(30, 48, 80), outline=GOLD, width=2)
            # مسافة أمان ٦px: القياس المحسوب أقل من اللي بيترسم فعلًا بحرف
            # واحد أو اتنين، والعين مسكت اسم طلع بره الإطار على كارت lit.
            size = fit_size(d, name, min(27, box_h - 8), box_w - 24 - 16, floor=13)
            center_mixed(d, y + (box_h - int(size * 1.2)) // 2, name, size, WHITE, x0, x1)
        y += step

    d.line([(120, 1176), (W - 120, 1176)], fill=GOLD, width=2)
    # اللينك من القسم نفسه — قبل كده كان مكتوب /templates على كل كارت،
    # فكارت البحث العلمي كان بيطبع لينك مكتبة القوالب.
    center_lat(d, 1198, 'ezz-library.pages.dev/%s' % slug, f_lat(42), GOLD_LIGHT)
    center_ar(d, 1258, 'أرقام المكتبة بتاريخ %s' % ar_date(as_of), f_ar(26), MUTED)

    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    img.save(out)
    print('wrote %s — %d موردًا · %d مجاني بالكامل · %d خطة مجانية · %d تصنيفًا · %s'
          % (out, total, full_free, tier_free, len(subs), as_of))


if __name__ == '__main__':
    main()
