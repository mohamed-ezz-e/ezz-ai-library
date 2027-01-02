#!/usr/bin/env python3
"""Rebuild the library grid on a poster: 16 tiles, four rows of four.

The posters were drawn with fifteen tiles in five columns. A sixteenth library
would sit alone on a fourth row, so the grid is rebuilt as 4x4 at the same tile
size, and the artwork below it moves down to make room. Tiles are lifted from
the untouched artwork (fb/_base) and the missing one is drawn here from the
library's own name, icon and colour, so a new library is data, not design work.
"""
import os

from PIL import Image, ImageDraw, ImageFont
import numpy as np

# The fonts live in the repo so every machine and every CI run draws the same
# pixels: the poster hashes in data/post_images.json depend on it.
_HERE = os.path.dirname(os.path.abspath(__file__))
_FONT_DIRS = [os.path.join(_HERE, '..', 'fonts'), '/usr/share/fonts/truetype/noto',
              '/usr/share/fonts/truetype/dejavu']


def _font(name, fallback):
    for d in _FONT_DIRS:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    return fallback


ARABIC_BOLD = _font('NotoSansArabic-Bold.ttf', '/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf')
LATIN_BOLD = _font('NotoSans-ExtraBold.ttf', '/usr/share/fonts/truetype/noto/NotoSans-ExtraBold.ttf')

# where the fifteen tiles sit in the untouched artwork
SRC_COLS = [30, 240, 445, 650, 860]
SRC_ROWS = [828, 966, 1098]
TILE_W, TILE_H = 196, 124

GAP = 18
COLS = 4
BAND_TOP = 828

# (٢ يناير ٢٠٢٧) الشبكة بقت محسوبة من عدد المكتبات مش ثابتة على ٤ صفوف:
# مكتبة الأدب (lit) كانت ناقصة من ORDER خالص، فالبوستر كان بيقول «١٧ مكتبة»
# والشبكة فيها ١٦. عدد الصفوف بقى مشتق من الطول الفعلي.
ROWS = (len(ORDER) + COLS - 1) // COLS if 'ORDER' in dir() else 0
EXTRA = 0          # بيتحسب بعد ORDER تحت
BAND_BOTTOM = BAND_TOP

ORDER = ['islamic', 'life', 'laws', 'opps', 'ai',
         'design', 'dev', 'marketing', 'management', 'research',
         'education', 'engineering', 'languages', 'selfdev', 'templates',
         'lit', 'earn']

ROWS = (len(ORDER) + COLS - 1) // COLS
EXTRA = ROWS * TILE_H + (ROWS - 1) * GAP - (SRC_ROWS[-1] + TILE_H - BAND_TOP)
BAND_BOTTOM = BAND_TOP + ROWS * TILE_H + (ROWS - 1) * GAP

EARN = {'name': 'مكتبة الربح من الإنترنت', 'icon': '$',
        'top': (18, 165, 200), 'bottom': (10, 96, 140)}
# مكتبة الأدب: ملهاش ترايل في الأصل، فبنرسمه بنفس ستايل الترايلز.
LIT = {'name': 'مكتبة الأدب والثقافة والإبداع', 'icon': 'أ', 'arabic_icon': True,
       'top': (150, 92, 205), 'bottom': (92, 46, 140)}


def col_x(i):
    total = COLS * TILE_W + (COLS - 1) * GAP
    left = (1080 - total) // 2
    return left + i * (TILE_W + GAP)


def row_y(j):
    return BAND_TOP + j * (TILE_H + GAP)


def rounded_mask(w, h, r=16):
    m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=r, fill=255)
    return m


def make_tile(spec, w=TILE_W, h=TILE_H):
    tile = _gradient(spec['top'], spec['bottom'], w, h)
    f = ImageFont.truetype(ARABIC_BOLD if spec.get('arabic_icon') else LATIN_BOLD, 40)
    bb = ImageDraw.Draw(tile).textbbox((0, 0), spec['icon'], font=f)
    icon = Image.new('RGBA', (bb[2] - bb[0] + 4, bb[3] - bb[1] + 4), (0, 0, 0, 0))
    ImageDraw.Draw(icon).text((2 - bb[0], 2 - bb[1]), spec['icon'], font=f, fill=(255, 255, 255, 255))
    tile = _place(tile, icon, spec['name'])
    out = tile.convert('RGBA')
    out.putalpha(rounded_mask(w, h))
    return out


NAMES = {
    'islamic': 'المكتبة الإسلامية',
    'life': 'دليل الخدمات اليومية',
    'laws': 'المكتبة القانونية',
    'opps': 'بوابة الفرص',
    'ai': 'مكتبة الذكاء الاصطناعي',
    'design': 'مكتبة التصميم والجرافيك',
    'dev': 'مكتبة البرمجة والتكنولوجيا',
    'marketing': 'مكتبة التسويق والأعمال',
    'management': 'مكتبة الإدارة والقيادة',
    'research': 'مكتبة البحث العلمي',
    'education': 'مكتبة التعليم والتدريب',
    'engineering': 'مكتبة الهندسة والعلوم',
    'languages': 'مكتبة اللغات والثقافة',
    'selfdev': 'مكتبة تطوير الذات والمهارات',
    'templates': 'مكتبة القوالب والموارد الجاهزة',
    'lit': 'مكتبة الأدب والثقافة والإبداع',
    'earn': 'مكتبة الربح من الإنترنت',
}

LABEL_TOP = 58          # the tile's label band starts under the icon
LABEL_SIZE, LABEL_PITCH = 16, 20


def label_lines(text, f, max_w, d):
    """The name on as few lines as the tile allows, split on word boundaries."""
    bb = d.textbbox((0, 0), text, font=f)
    if (bb[2] - bb[0]) <= max_w:
        return [text]
    lines, cur = [], ''
    for word in text.split():
        t = (cur + ' ' + word).strip()
        bb = d.textbbox((0, 0), t, font=f)
        if (bb[2] - bb[0]) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = word
    lines.append(cur)
    return lines


def lift_icon(tile):
    """The tile's own icon, lifted off the top of the artwork's tile."""
    a = np.asarray(tile.convert('RGB')).astype('float32')
    h, w = a.shape[:2]
    fill = np.median(a[:, 14:w - 14], axis=1)
    y0, y1 = 6, 58
    x0, x1 = w // 2 - 48, w // 2 + 48   # the artwork sets every icon dead centre
    sub = a[y0:y1, x0:x1]
    d = np.sqrt(((sub - fill[y0:y1, None, :]) ** 2).sum(2))
    alpha = np.clip((d - 14) / 45.0, 0, 1)
    m = alpha > 0.35
    ys, xs = np.nonzero(m)
    if len(ys) < 12:
        return None
    rows = m.sum(axis=1).astype('float32')
    keep = rows > 0.12 * rows.max()
    last = int(np.nonzero(keep)[0].max())
    ay0, ay1 = max(0, ys.min() - 1), min(y1 - y0, last + 2)
    ax0, ax1 = max(0, xs.min() - 1), min(x1 - x0, xs.max() + 2)
    icon = Image.fromarray(np.clip(sub[ay0:ay1, ax0:ax1], 0, 255).astype('uint8')).convert('RGBA')
    icon.putalpha(Image.fromarray((alpha[ay0:ay1, ax0:ax1] * 255).astype('uint8')))
    return icon


def _gradient(top, bottom, w=TILE_W, h=TILE_H):
    """The artwork's own tile body: a vertical gradient inside a white rim."""
    tile = Image.new('RGB', (w, h), tuple(int(c) for c in bottom))
    d = ImageDraw.Draw(tile)
    for y in range(h):
        t = y / max(1, h - 1)
        c = tuple(int(top[k] * (1 - t) + bottom[k] * t) for k in range(3))
        d.line([(0, y), (w, y)], fill=c)
    d.rounded_rectangle([1, 1, w - 2, h - 2], radius=15, outline=(255, 255, 255), width=2)
    return tile


def _place(tile, icon, name):
    """Icon on the right, the library's name on the left - the cover's layout."""
    h, w = tile.size[1], tile.size[0]
    if icon is not None:
        tile.paste(icon, (w - 7 - icon.width, (h - icon.height) // 2), icon)
    d = ImageDraw.Draw(tile)
    right_edge = w - 7 - (icon.width if icon is not None else 0) - 7
    max_w = max(56, right_edge - 8)
    size = LABEL_SIZE
    f = ImageFont.truetype(ARABIC_BOLD, size)
    lines = label_lines(name, f, max_w, d)
    while len(lines) > 2 and size > 12:
        size -= 1
        f = ImageFont.truetype(ARABIC_BOLD, size)
        lines = label_lines(name, f, max_w, d)
    boxes = [d.textbbox((0, 0), l, font=f) for l in lines]
    hs = [b[3] - b[1] for b in boxes]
    gap = 2
    bh = sum(hs) + gap * (len(lines) - 1)
    y = (h - bh) / 2.0
    for line, b, hh in zip(lines, boxes, hs):
        lw = b[2] - b[0]
        d.text((right_edge - lw - b[0], y - b[1]), line, font=f, fill=(255, 255, 255))
        y += hh + gap
    return tile


def relabel_tile(tile, name):
    """Redraw a tile in the cover's layout, keeping the artwork's own colours."""
    a = np.asarray(tile.convert('RGB')).astype('float32')
    h, w = a.shape[:2]
    icon = lift_icon(tile)
    top = np.median(a[14, 16:w - 16], axis=0)
    bottom = np.median(a[h - 15, 16:w - 16], axis=0)
    return _place(_gradient(top, bottom, w, h), icon, name)


def compose(img):
    """Return a copy of `img` with the grid rebuilt as 4x4 including the earn tile."""
    a = np.asarray(img.convert('RGB')).astype('float32')
    H, W = a.shape[:2]
    tiles = []
    for key in ORDER[:15]:
        i = ORDER.index(key) % 5
        j = ORDER.index(key) // 5
        x, y = SRC_COLS[i], SRC_ROWS[j]
        crop = relabel_tile(img.crop((x, y, x + TILE_W, y + TILE_H)), NAMES[key])
        crop = crop.convert('RGBA')
        crop.putalpha(rounded_mask(TILE_W, TILE_H))
        tiles.append(crop)
    tiles.append(make_tile(LIT))
    tiles.append(make_tile(EARN))

    # background of the grid band: a plain ramp between the artwork's own
    # edge colours on each row. Sampling the gutters fails because every tile
    # throws a coloured glow into them; the outer edges are clean background.
    last = SRC_ROWS[-1] + TILE_H - 1
    band = np.zeros((BAND_BOTTOM - BAND_TOP, W, 3), dtype='float32')
    xs = np.arange(W, dtype='float32')
    for y in range(BAND_TOP, BAND_BOTTOM):
        sy = min(y, last)
        row = a[sy]
        left = row[0:26].mean(axis=0)
        right = row[W - 26:W].mean(axis=0)
        t = (xs / (W - 1))[:, None]
        band[y - BAND_TOP] = left[None, :] * (1 - t) + right[None, :] * t

    out = Image.new('RGB', (W, H + EXTRA))
    out.paste(img.crop((0, 0, W, BAND_TOP)), (0, 0))
    out.paste(Image.fromarray(band.astype('uint8')), (0, BAND_TOP))
    out.paste(img.crop((0, SRC_ROWS[-1] + TILE_H, W, H)), (0, BAND_BOTTOM))
    for idx, tile in enumerate(tiles):
        i, j = idx % COLS, idx // COLS
        # الصف الأخير ممكن يكون ناقص: بيتوسّط بدل ما يبقى ملزوق شمال.
        in_row = min(COLS, len(tiles) - j * COLS)
        offset = (COLS - in_row) * (TILE_W + GAP) // 2
        out.paste(tile, (col_x(i) + offset, row_y(j)), tile)
    return out
