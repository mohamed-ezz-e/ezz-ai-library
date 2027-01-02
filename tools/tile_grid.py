#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""رسم بلاطة المكتبة الواحدة — المواصفة المعتمدة من ٣٠ ديسمبر ٢٠٢٦.

البلاطة **بتتبني من البيانات** (اسم + slug → أيقونة + لونان)، ومفيش أي حاجة
بتتقطع من العمل الفني القديم. ده الفرق الجوهري عن `poster_grid.py` القديم اللي
كان بيقصّ مستطيل من البلاطة القديمة فبياخد حروف الاسم القديم مع الأيقونة،
وبيسحب لون المكتبة القديمة على الاسم الجديد.

المنطقتين ثابتتين ومش بيتقاطعوا أبدًا:

    ┌──────────────────────────────┐
    │  نص ١١٨×١٠٤ عند (١٢،١٠)      │  أيقونة ٤٤×٤٤ عند (١٤٠،٤٠)
    └──────────────────────────────┘

وقاعدة الملاءمة: ١٧ → ١٦ → … → ١٣، وأول مقاس يجيب **سطرين أو أقل** هو المختار
(بنقيس على ١١٢ = ١١٨ − ٦ هامش أمان). لو حتى ١٣ طلّع تلاتة: سطرين و«…».

    python3 tools/tile_grid.py --proof           # ١٦ بلاطة + قياسها
    python3 tools/tile_grid.py --proof17         # + بلاطة الأدب بعرض كامل

الأيقونات PNG جاهزة في `assets/tile-icons/` (تترسم مرة واحدة بـ
`tools/make_tile_icons.py`) — النشر مش محتاج متصفح.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tile_data  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(ROOT, 'fonts', 'NotoSansArabic-Bold.ttf')
ICON_DIR = os.path.join(ROOT, 'assets', 'tile-icons')

# ---- الهندسة (كانفس ١٠٨٠ — أرقام المواصفة بالحرف) -------------------------
TILE_W, TILE_H = 196, 124
RADIUS = 16
PAD = 12
ICON = 44
GUTTER = 10
GAP = 18
COLS = 4
BAND_W = 1080
LEFT = (BAND_W - (COLS * TILE_W + (COLS - 1) * GAP)) // 2
TOP = 18

ICON_X = TILE_W - PAD - ICON          # 140
TEXT_X0 = PAD                          # 12
TEXT_W = ICON_X - GUTTER - TEXT_X0     # 118
TEXT_Y0, TEXT_H = 10, 104

SIZE_MAX, SIZE_MIN = 17, 13
SAFE = 6            # المتصفح بيسطّر أعرض من PIL بحوالي ٦px
LINE_PITCH = 1.30
STROKE = 2          # حد البلاطة الأبيض
NOTE_SIZE = 21      # مقاس العدد على بلاطة الأدب

WHITE = (255, 255, 255, 255)


def _hex(c):
    c = c.lstrip('#')
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def entry(slug):
    """(الاسم، اللونان) — مع بلاطة الأدب اللي مش في مواصفة الستاشر."""
    names = list(tile_data.NAMES) + list(getattr(tile_data, 'EXTRA_NAMES', []))
    colors = list(tile_data.COLORS) + list(getattr(tile_data, 'EXTRA_COLORS', []))
    for i, (k, n) in enumerate(names):
        if k == slug:
            return n, colors[i]
    return slug, colors[0]


def fit(name, text_w=TEXT_W):
    """أكبر مقاس يجيب الاسم في سطرين جوّه منطقة النص. بيرجّع (مقاس، أسطر، عروض).

    العرض بيتقاس `bbox[2]-bbox[0]` مش `bbox[2]` — الحرف اليمين مش العرض، والفرق
    بيبان لو النص اتحرك عن x=0 (تصحيح ٣٠ ديسمبر على السكربت المرجعي).
    """
    d = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    maxw = text_w - SAFE
    size = SIZE_MAX
    while True:
        f = ImageFont.truetype(FONT, size)
        lines, cur = [], ''
        for w in name.split():
            t = (cur + ' ' + w).strip()
            bb = d.textbbox((0, 0), t, font=f)
            if (bb[2] - bb[0]) <= maxw or not cur:
                cur = t
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
        if len(lines) <= 2 or size <= SIZE_MIN:
            break
        size -= 1
    f = ImageFont.truetype(FONT, size)
    if len(lines) > 2:
        lines = lines[:2]
        last = lines[1]
        while last:
            bb = d.textbbox((0, 0), last + '…', font=f)
            if (bb[2] - bb[0]) <= maxw:
                break
            last = last[:-1].rstrip()
        lines[1] = last + '…'
    widths = []
    for l in lines:
        bb = d.textbbox((0, 0), l, font=f)
        widths.append(bb[2] - bb[0])
    return size, lines, widths


def icon(slug, size=ICON):
    p = os.path.join(ICON_DIR, slug + '.png')
    if not os.path.exists(p):
        return None
    return Image.open(p).convert('RGBA').resize((size, size), Image.LANCZOS)


def _body(w, h, top, bot):
    body = Image.new('RGB', (w, h), bot)
    d = ImageDraw.Draw(body)
    for y in range(h):
        t = y / max(1, h - 1)
        d.line([(0, y), (w, y)],
               fill=tuple(int(top[k] * (1 - t) + bot[k] * t) for k in range(3)))
    return body.convert('RGBA')


def _rim(img):
    """حد أبيض بحواف مدوّرة، بيتحسب آخر حاجة عشان ما يتغطاش بالنص."""
    w, h = img.size
    mask = Image.new('L', (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=RADIUS,
                                           outline=255, width=STROKE)
    rim = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    rim.paste(Image.new('RGBA', (w, h), WHITE), (0, 0), mask)
    out = Image.alpha_composite(img, rim)
    rounded = Image.new('L', (w, h), 0)
    ImageDraw.Draw(rounded).rounded_rectangle([0, 0, w - 1, h - 1], radius=RADIUS, fill=255)
    out.putalpha(rounded)
    return out


def tile(slug, name=None, w=TILE_W, h=TILE_H, with_text=True, with_icon=True):
    """بلاطة واحدة من البيانات. `with_text=False` بتدي الـplate اللي بنقيس عليه."""
    default_name, (top, bot) = entry(slug)
    name = name or default_name
    out = _body(w, h, _hex(top), _hex(bot))

    if with_icon:
        ic = icon(slug, min(ICON, h - 2 * PAD))
        if ic is not None:
            out.paste(ic, (w - PAD - ic.width, (h - ic.height) // 2), ic)

    if with_text:
        right = w - PAD - (ICON + GUTTER) if with_icon else w - PAD
        text_w = max(40, right - PAD)
        size, lines, _ = fit(name, text_w)
        f = ImageFont.truetype(FONT, size)
        d = ImageDraw.Draw(out)
        pitch = round(size * LINE_PITCH)
        y = TEXT_Y0 + (TEXT_H - pitch * len(lines)) / 2.0
        for line in lines:
            bb = d.textbbox((0, 0), line, font=f)
            d.text((right - (bb[2] - bb[0]) - bb[0], y), line, font=f, fill=WHITE)
            y += pitch

    return _rim(out)


# ---- البلاطة السابعة عشرة: عرض كامل تحت الشبكة ---------------------------
# قرار main ٣٠ ديسمبر ٢٠٢٦: الشبكة تفضل ٤×٤ زي المواصفة، ومكتبة الأدب تاخد
# بلاطة بعرض الشبكة تحتهم — فالمرسوم يطابق «١٧ مكتبة»، وعددها (٧١ مصدرًا)
# يبقى مقروء على البلاطة نفسها بدل ما يبقى رقم مخفي.
WIDE_W = COLS * TILE_W + (COLS - 1) * GAP      # 838
WIDE_H = 124
LIT = 'lit'


def wide_tile(slug=LIT, name=None, note='', w=WIDE_W, h=WIDE_H,
              with_text=True, with_icon=True):
    """بلاطة بعرض الشبكة: الاسم على اليمين جنب الأيقونة، والعدد على أقصى الشمال."""
    default_name, (top, bot) = entry(slug)
    name = name or default_name
    out = _body(w, h, _hex(top), _hex(bot))

    if with_icon:
        ic = icon(slug, min(ICON, h - 2 * PAD))
        if ic is not None:
            out.paste(ic, (w - PAD - ic.width, (h - ic.height) // 2), ic)

    if with_text:
        d = ImageDraw.Draw(out)
        right = w - PAD - (ICON + GUTTER) if with_icon else w - PAD
        note_w = 0
        if note:
            nf = ImageFont.truetype(FONT, NOTE_SIZE)
            nbb = d.textbbox((0, 0), note, font=nf)
            note_w = (nbb[2] - nbb[0]) + GUTTER * 2
            d.text((PAD - nbb[0], (h - (nbb[3] - nbb[1])) / 2.0 - nbb[1]),
                   note, font=nf, fill=WHITE)
        text_w = max(60, right - PAD - note_w)
        size, lines, _ = fit(name, text_w)
        f = ImageFont.truetype(FONT, size)
        pitch = round(size * LINE_PITCH)
        y = (h - pitch * len(lines)) / 2.0
        for line in lines:
            bb = d.textbbox((0, 0), line, font=f)
            d.text((right - (bb[2] - bb[0]) - bb[0], y), line, font=f, fill=WHITE)
            y += pitch

    return _rim(out)


def band(n=16, cols=COLS, extra=None, with_text=True):
    """لوحة الشبكة على كانفس ١٠٨٠. `extra` بلاطة بعرض كامل تحت الشبكة.

    `with_text=False` بيدي لوحة الـplate بنفس مسار الرسم بالظبط — الفرق الوحيد
    هو النص — عشان القياس بالبكسل يبقى دقيق.
    """
    rows = (n + cols - 1) // cols
    h = TOP * 2 + rows * TILE_H + (rows - 1) * GAP
    if extra is not None:
        h += GAP + extra.height
    canvas = Image.new('RGB', (BAND_W, h), (10, 26, 51))
    for i in range(n):
        x = LEFT + (i % cols) * (TILE_W + GAP)
        y = TOP + (i // cols) * (TILE_H + GAP)
        t = tile(*tile_data.NAMES[i], with_text=with_text)
        canvas.paste(t, (x, y), t)
    if extra is not None:
        y = TOP + rows * TILE_H + (rows - 1) * GAP + GAP
        canvas.paste(extra, (LEFT, y), extra)
    return canvas


def band17(with_text=True, note='٧١ مصدرًا'):
    """الشبكة الكاملة: ١٦ بلاطة ٤×٤ + بلاطة الأدب بعرض كامل تحتها."""
    extra = wide_tile(note=note, with_text=with_text)
    return band(extra=extra, with_text=with_text)


def verify(real, plate, n=16, cols=COLS, wide=True):
    """كل بكسل نص لازم يفضل جوّه منطقة النص وما يدخلش منطقة الأيقونة.

    الطريقة: نفس اللوحة مرتين — مرة بالنص ومرة من غيره (plate). الفرق بينهم هو
    النص بالبكسل، ومن غير أي تخمين على الشكل.
    """
    import numpy as np
    a = np.asarray(real.convert('RGB')).astype(int)
    b = np.asarray(plate.convert('RGB')).astype(int)
    mask = np.abs(a - b).max(axis=2) > 18
    boxes = []
    for i in range(n):
        x0 = LEFT + (i % cols) * (TILE_W + GAP)
        y0 = TOP + (i // cols) * (TILE_H + GAP)
        boxes.append(('بلاطة %d' % i, x0, y0, TILE_W, TILE_H, TEXT_X0, TEXT_W))
    if wide:
        rows = (n + cols - 1) // cols
        y0 = TOP + rows * TILE_H + (rows - 1) * GAP + GAP
        boxes.append(('بلاطة الأدب', LEFT, y0, WIDE_W, WIDE_H, PAD, WIDE_W - PAD - ICON - GUTTER - PAD))
    bad_box = bad_icon = 0
    for label, x0, y0, tw, th, tx0, twid in boxes:
        m = mask[y0:y0 + th, x0:x0 + tw]
        ys, xs = np.nonzero(m)
        if not len(ys):
            continue
        if xs.min() < tx0 - 1 or xs.max() > tx0 + twid + 1:
            bad_box += 1
            print('  %s: النص طالع أفقيًا %d..%d (المسموح %d..%d)'
                  % (label, xs.min(), xs.max(), tx0, tx0 + twid))
        if ys.min() < TEXT_Y0 - 2 or ys.max() > TEXT_Y0 + TEXT_H + 2:
            bad_box += 1
            print('  %s: النص طالع رأسيًا %d..%d (المسموح %d..%d)'
                  % (label, ys.min(), ys.max(), TEXT_Y0, TEXT_Y0 + TEXT_H))
        if m[:, ICON_X:ICON_X + ICON].sum() > 0:
            bad_icon += 1
            print('  %s: النص دخل منطقة الأيقونة' % label)
    return bad_box, bad_icon


def _main():
    if '--proof' in sys.argv or '--proof17' in sys.argv:
        with17 = '--proof17' in sys.argv
        real = band17() if with17 else band()
        plate = band17(with_text=False) if with17 else band(with_text=False)
        name = 'fb/_proof-tiles17.png' if with17 else 'fb/_proof-tiles.png'
        out = os.path.join(ROOT, name)
        real.save(out)
        print('كُتب %s (%dx%d)' % (name, real.width, real.height))
        print('%-11s %-32s %4s %3s %5s' % ('slug', 'الاسم', 'مقاس', 'أسطر', 'أعرض'))
        worst = 0
        for slug, label in tile_data.NAMES:
            size, lines, widths = fit(label)
            worst = max(worst, max(widths))
            print('%-11s %-32s %4d %3d %5d' % (slug, label, size, len(lines), max(widths)))
        if with17:
            label = dict(getattr(tile_data, 'EXTRA_NAMES', []))[LIT]
            size, lines, widths = fit(label, WIDE_W - 2 * PAD - ICON - GUTTER - 2 * GUTTER - 120)
            print('%-11s %-32s %4d %3d %5d' % (LIT, label, size, len(lines), max(widths)))
        bad_box, bad_icon = verify(real, plate, wide=with17)
        print('القياس: منطقة النص %dx%d عند (%d،%d) · الأيقونة %dx%d عند (%d،%d)'
              % (TEXT_W, TEXT_H, TEXT_X0, TEXT_Y0, ICON, ICON, ICON_X, (TILE_H - ICON) // 2))
        print('أعرض سطر %d من %d متاح' % (worst, TEXT_W - SAFE))
        print('FAIL' if (bad_box or bad_icon) else 'OK',
              '— نص خارج المنطقة: %d · نص في منطقة الأيقونة: %d' % (bad_box, bad_icon))
        return 1 if (bad_box or bad_icon) else 0
    print(__doc__)
    return 0


if __name__ == '__main__':
    sys.exit(_main())
