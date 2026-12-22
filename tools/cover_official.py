#!/usr/bin/env python3
"""Rebuild the cover from Mohamed's own design (fb/_base/cover-official.jpg).

Three edits, nothing else:
  * 655 -> 700 and 15 -> 16 in the numbers panel (numbers come from data/*.json)
  * the library grid becomes 4 x 4 at the same tile size, adding "طرق الربح من الإنترنت"
  * the standing date line is appended under the artwork
Every figure is injected by the caller, never typed into the drawing.
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

SRC = 'fb/_base/cover-official.jpg'

ARABIC_BOLD = '/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf'
LATIN_BOLD = '/usr/share/fonts/truetype/noto/NotoSans-ExtraBold.ttf'

# geometry of the fifteen tiles in the untouched design
SRC_X = [790, 400, 15]          # right, middle, left column (RTL reading order)
SRC_Y0, SRC_PITCH, PILL_H = 569, 66, 62
PILL_W = 360

# the rebuilt grid
GRID_X0, GRID_X1 = 15, 1150
COLS, ROWS = 4, 4
NEW_GAP_X, NEW_GAP_Y = 18, 46
NEW_W = (GRID_X1 - GRID_X0 - (COLS - 1) * NEW_GAP_X) // COLS          # 270
NEW_H = 47
NEW_TOP = SRC_Y0
BAND_TOP = SRC_Y0 - 4
BAND_BOTTOM = SRC_Y0 + ROWS * NEW_H + (ROWS - 1) * NEW_GAP_Y + 4
LABEL_SIZE = 13
TEXT_LEFT = 58
TEXT_RIGHT = 9
ICON_LEFT, ICON_RIGHT = 8, 46

ICON_BOX = (28, 6, 132, 58)   # the icon inside a source tile
ICON_SCALE = 0.66
PILL_FILL_TOP = (16, 76, 168)
PILL_FILL_BOT = (3, 9, 46)
PILL_BORDER = (232, 196, 70)

GOLD = (247, 198, 63)
GOLD_DARK = (150, 96, 18)

# reading order, right to left then down
TILES = [
    ('islamic',   'المكتبة الإسلامية'),
    ('life',      'دليل الخدمات اليومية'),
    ('laws',      'المكتبة القانونية'),
    ('opps',      'بوابة الفرص'),
    ('ai',        'مكتبة الذكاء الاصطناعي'),
    ('design',    'مكتبة التصميم والجرافيك'),
    ('dev',       'مكتبة البرمجة والتكنولوجيا'),
    ('marketing', 'مكتبة التسويق والأعمال'),
    ('management', 'مكتبة الإدارة والقيادة'),
    ('research',  'مكتبة البحث العلمي'),
    ('education', 'مكتبة التعليم والتدريب'),
    ('engineering', 'مكتبة الهندسة والعلوم'),
    ('languages', 'مكتبة اللغات والثقافة'),
    ('selfdev',   'مكتبة تطوير الذات والمهارات'),
    ('templates', 'مكتبة القوالب والموارد الجاهزة'),
]
EARN_KEY, EARN_NAME = 'earn', 'مكتبة طرق الربح من الإنترنت'


def col_x(i):
    """x of column i, counting from the right."""
    return GRID_X1 - NEW_W - i * (NEW_W + NEW_GAP_X)


def row_y(j):
    return NEW_TOP + j * (NEW_H + NEW_GAP_Y)


def inpaint(a, box, iters=250):
    """Diffusion fill of a rectangle from its own border, so no seam is left."""
    x0, y0, x1, y1 = box
    patch = a[y0:y1, x0:x1].astype('float32').copy()
    patch[0, :] = a[y0, x0:x1]
    patch[-1, :] = a[y1 - 1, x0:x1]
    patch[:, 0] = a[y0:y1, x0]
    patch[:, -1] = a[y0:y1, x1 - 1]
    inner = patch.copy()
    for _ in range(iters):
        inner[1:-1, 1:-1] = (inner[:-2, 1:-1] + inner[2:, 1:-1] +
                             inner[1:-1, :-2] + inner[1:-1, 2:]) / 4
    a[y0:y1, x0:x1] = inner.astype('uint8')
    return a


def gold_bbox(a, x0, x1, y0, y1):
    sub = a[y0:y1, x0:x1]
    m = (sub[:, :, 0] > 140) & (sub[:, :, 1] > 90) & (sub[:, :, 2] < 140)
    ys, xs = np.nonzero(m)
    return x0 + xs.min(), y0 + ys.min(), x0 + xs.max(), y0 + ys.max()


def erase_glyphs(a, region, iters=400):
    """Lift the artwork's glyphs out of a region: only the bright strokes are
    treated as holes and filled from the panel around them, so the panel's own
    glow and gradient survive untouched."""
    x0, y0, x1, y1 = region
    sub = a[y0:y1, x0:x1].astype('float32').copy()
    bright = (sub[:, :, 0] > 105) | ((sub[:, :, 1] > 135) & (sub[:, :, 2] < 150))
    m = Image.fromarray((bright * 255).astype('uint8')).filter(ImageFilter.MaxFilter(5))
    mask = np.asarray(m) > 0
    work = sub.copy()
    work[mask] = work[~mask].mean(axis=0)
    for _ in range(iters):
        nb = (np.roll(work, 1, 0) + np.roll(work, -1, 0) +
              np.roll(work, 1, 1) + np.roll(work, -1, 1)) / 4
        work[mask] = nb[mask]
    smooth = np.asarray(Image.fromarray(work.astype('uint8')).filter(
        ImageFilter.GaussianBlur(9))).astype('float32')
    work[mask] = smooth[mask]
    a[y0:y1, x0:x1] = work
    return a


def clean_region(a, region, fit_box, feather=3):
    """Rebuild the panel behind the artwork's figures.

    Each row of the panel is rebuilt from its own clean pixels to the left and
    right of the figures, so the rebuilt strip keeps the panel's real glow and
    its horizontal and vertical gradient, and meets the artwork exactly at the
    edges: no flat patch, no seam.
    """
    fx0, fy0, fx1, fy1 = fit_box
    sub = a[fy0:fy1, fx0:fx1].astype('float32')
    gold = (sub[:, :, 0] > 145) & (sub[:, :, 1] > 95) & (sub[:, :, 2] < 150)
    white = (sub[:, :, 0] > 175) & (sub[:, :, 1] > 175) & (sub[:, :, 2] > 165)
    ink = (sub[:, :, 0] < 65) & (sub[:, :, 1] < 65) & (sub[:, :, 2] < 80)
    rim = (sub[:, :, 1] > 140) & (sub[:, :, 2] > 200)
    hole = gold | white | ink | rim
    hole = np.asarray(Image.fromarray((hole * 255).astype('uint8'))
                      .filter(ImageFilter.MaxFilter(5))) > 0
    h, w = sub.shape[:2]
    fixed = sub.copy()
    xs = np.arange(w)
    prev = None
    for y in range(h):
        keep = ~hole[y]
        if keep.sum() < 2:
            if prev is not None:
                fixed[y] = prev
            continue
        for c in range(3):
            fixed[y, :, c] = np.interp(xs, xs[keep], sub[y, keep, c])
        prev = fixed[y]
    x0, y0, x1, y1 = region
    patch = fixed[y0 - fy0:y1 - fy0, x0 - fx0:x1 - fx0]
    ph, pw = patch.shape[:2]
    fy = np.ones((ph, 1, 1), dtype='float32')
    fxv = np.ones((1, pw, 1), dtype='float32')
    for i in range(feather):
        v = i / float(feather)
        fy[i, 0, 0] *= v
        fy[ph - 1 - i, 0, 0] *= v
        fxv[0, i, 0] *= v
        fxv[0, pw - 1 - i, 0] *= v
    f = np.minimum(fxv, fy)
    orig = a[y0:y1, x0:x1].astype('float32')
    a[y0:y1, x0:x1] = (patch * f + orig * (1 - f)).astype('uint8')
    # the panel's bright top rim runs level across the panel: carry the
    # untouched rim from beside the figures back over them
    rx0, rx1 = 636, 776
    span = x1 - x0
    for y in range(y0, min(y1, 402)):
        row = a[y, rx0:rx1]
        reps = int(np.ceil(span / float(row.shape[0])))
        a[y, x0:x1] = np.tile(row, (reps, 1))[:span]
    return a


def draw_number(img, region, box, text, fit_box=None):
    """Swap the figures: rebuild the panel, then write the new ones in the
    artwork's own style (yellow-to-gold gradient, thin dark edge, warm shadow)."""
    a = np.asarray(img.convert('RGB')).copy()
    a = clean_region(a, region, fit_box or (region[0] - 24, region[1] - 8,
                                          region[2] + 44, region[3] + 16))
    out = Image.fromarray(a).convert('RGBA')
    x0, y0, x1, y1 = box
    target_h = y1 - y0
    size, f = 40, None
    for cand in range(60, 190):
        f = ImageFont.truetype(LATIN_BOLD, cand)
        bb = ImageDraw.Draw(out).textbbox((0, 0), text, font=f)
        if (bb[3] - bb[1]) <= target_h and (bb[2] - bb[0]) <= (x1 - x0) + 10:
            size = cand
    f = ImageFont.truetype(LATIN_BOLD, size)
    d = ImageDraw.Draw(out)
    bb = d.textbbox((0, 0), text, font=f)
    px = (x0 + x1) / 2 - (bb[2] + bb[0]) / 2
    py = (y0 + y1) / 2 - (bb[3] + bb[1]) / 2

    sh = Image.new('RGBA', out.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((px + 6, py + 7), text, font=f, fill=(90, 40, 0, 190))
    out = Image.alpha_composite(out, sh.filter(ImageFilter.GaussianBlur(5)))

    mask = Image.new('L', out.size, 0)
    ImageDraw.Draw(mask).text((px, py), text, font=f, fill=255)

    top, bot = py + bb[1], py + bb[3]
    grad = Image.new('RGB', out.size)
    gd = ImageDraw.Draw(grad)
    for y in range(out.size[1]):
        t = min(1.0, max(0.0, (y - top) / max(1.0, bot - top)))
        gd.line([(0, y), (out.size[0], y)],
                fill=(int(253 - 9 * t), int(243 - 43 * t), int(112 - 92 * t)))
    out.paste(grad, (0, 0), mask)

    edge = Image.new('RGBA', out.size, (0, 0, 0, 0))
    ImageDraw.Draw(edge).text((px, py), text, font=f, fill=(0, 0, 0, 0),
                              stroke_width=3, stroke_fill=(12, 10, 4, 255))
    out = Image.alpha_composite(out, edge)
    return out.convert('RGB')


def rounded_mask(w, h, r):
    m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=r, fill=255)
    return m


def wrap(text, font, max_w, d):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        bb = d.textbbox((0, 0), t, font=font)
        if (bb[2] - bb[0]) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def write_label(pill, text, size):
    d = ImageDraw.Draw(pill)
    max_w = pill.width - TEXT_LEFT - TEXT_RIGHT
    f = ImageFont.truetype(ARABIC_BOLD, size)
    lines = wrap(text, f, max_w, d)
    while len(lines) > 2 and size > 11:
        size -= 1
        f = ImageFont.truetype(ARABIC_BOLD, size)
        lines = wrap(text, f, max_w, d)
    boxes = [d.textbbox((0, 0), l, font=f) for l in lines]
    hs = [b[3] - b[1] for b in boxes]
    total = sum(hs) + (len(lines) - 1) * 1
    y = (pill.height - total) / 2
    for line, b, h in zip(lines, boxes, hs):
        d.text((pill.width - TEXT_RIGHT - (b[2] - b[0]) - b[0], y - b[1]),
               line, font=f, fill=(255, 255, 255))
        y += h + 1
    return pill


def lift_text(pill, region):
    """Remove the artwork's own label from a tile, keeping its icon and colours."""
    a = np.asarray(pill.convert('RGB')).copy()
    x0, y0, x1, y1 = region
    sub = a[y0:y1, x0:x1].astype('float32')
    bright = (sub[:, :, 0] > 140) & (sub[:, :, 1] > 140) & (sub[:, :, 2] > 130)
    m = Image.fromarray((bright * 255).astype('uint8')).filter(ImageFilter.MaxFilter(5))
    mask = np.asarray(m) > 0
    work = sub.copy()
    work[mask] = work[~mask].mean(axis=0)
    for _ in range(400):
        nb = (np.roll(work, 1, 0) + np.roll(work, -1, 0) +
              np.roll(work, 1, 1) + np.roll(work, -1, 1)) / 4
        work[mask] = nb[mask]
    smooth = np.asarray(Image.fromarray(work.astype('uint8')).filter(
        ImageFilter.GaussianBlur(7))).astype('float32')
    work[mask] = smooth[mask]
    a[y0:y1, x0:x1] = work
    out = Image.fromarray(a)
    out.putalpha(rounded_mask(out.width, out.height, out.height // 2))
    return out


def blank_pill():
    """A tile in the design's own colours, for the one library the artwork lacks."""
    pill = Image.new('RGB', (NEW_W, NEW_H), (4, 9, 40))
    d = ImageDraw.Draw(pill)
    for y in range(NEW_H):
        t = min(1.0, y / (NEW_H * 0.62))
        c = tuple(int(a + (b - a) * t) for a, b in ((14, 4), (72, 9), (166, 40)))
        d.line([(0, y), (NEW_W, y)], fill=c)
    gloss = Image.new('RGBA', (NEW_W, NEW_H), (0, 0, 0, 0))
    ImageDraw.Draw(gloss).rounded_rectangle([3, 2, NEW_W - 4, 10], radius=5,
                                            fill=(200, 238, 255, 46))
    pill = Image.alpha_composite(pill.convert('RGBA'), gloss)
    d = ImageDraw.Draw(pill)
    d.rounded_rectangle([1, 1, NEW_W - 2, NEW_H - 2], radius=NEW_H // 2 - 1,
                        outline=(232, 196, 70), width=2)
    return pill.convert('RGB')


def coin_icon(pill):
    """The sixteenth icon: a gold coin, drawn in the same line style as the rest."""
    d = ImageDraw.Draw(pill)
    cx, cy, r = (ICON_LEFT + ICON_RIGHT) // 2, pill.height // 2, 15
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(247, 198, 63), width=3)
    f = ImageFont.truetype(LATIN_BOLD, 19)
    bb = d.textbbox((0, 0), '$', font=f)
    d.text((cx - (bb[2] + bb[0]) / 2, cy - (bb[3] + bb[1]) / 2), '$', font=f, fill=(247, 198, 63))
    return pill


def fit_label(pill, text, right_pad=TEXT_RIGHT, left_pad=TEXT_LEFT):
    """Write the library's name inside the tile, shrinking the type until it
    fits, and centring it vertically like every other row."""
    d = ImageDraw.Draw(pill)
    max_w = pill.width - left_pad - right_pad
    size, lines = 14, None
    for cand in range(14, 8, -1):
        f = ImageFont.truetype(ARABIC_BOLD, cand)
        bb = d.textbbox((0, 0), text, font=f)
        if (bb[2] - bb[0]) <= max_w:
            size, lines = cand, [text]
            break
    if lines is None:
        for cand in range(12, 7, -1):
            f = ImageFont.truetype(ARABIC_BOLD, cand)
            lines = wrap(text, f, max_w, d)
            if len(lines) <= 2:
                size = cand
                break
        f = ImageFont.truetype(ARABIC_BOLD, size)
        lines = wrap(text, f, max_w, d)[:2]
    f = ImageFont.truetype(ARABIC_BOLD, size)
    boxes = [d.textbbox((0, 0), l, font=f) for l in lines]
    hs = [b[3] - b[1] for b in boxes]
    total = sum(hs) + (len(lines) - 1) * 2
    y = (pill.height - total) / 2
    for line, b, h in zip(lines, boxes, hs):
        d.text((pill.width - right_pad - (b[2] - b[0]) - b[0], y - b[1]),
               line, font=f, fill=(255, 255, 255))
        y += h + 2
    return pill


def rebuild_grid(img):
    """Lay the artwork's own tiles out four by four, plus the sixteenth library.

    Every existing tile is carried over exactly as it was drawn - icon,
    colours and label included - and only scaled as a whole. The one tile the
    artwork lacks is built in the same colours with the design's own type.
    """
    a = np.asarray(img.convert('RGB')).astype('float32')
    W = a.shape[1]
    band = np.zeros((BAND_BOTTOM - BAND_TOP, W, 3), dtype='float32')
    xs = np.arange(W, dtype='float32')
    for y in range(BAND_TOP, BAND_BOTTOM):
        row = a[y]
        left = row[0:12].mean(axis=0)
        right = row[W - 12:W].mean(axis=0)
        t = (xs / (W - 1))[:, None]
        band[y - BAND_TOP] = left[None, :] * (1 - t) + right[None, :] * t
    out = img.copy()
    out.paste(Image.fromarray(band.astype('uint8')), (0, BAND_TOP))

    for idx, (key, name) in enumerate(TILES + [(EARN_KEY, EARN_NAME)]):
        i, j = idx % COLS, idx // COLS
        if key == EARN_KEY:
            tile = blank_pill().convert('RGB')
            tile = coin_icon(tile).convert('RGB')
            tile = fit_label(tile, name)
            tile = tile.convert('RGBA')
            tile.putalpha(rounded_mask(NEW_W, NEW_H, NEW_H // 2))
        else:
            r, p = divmod(idx, 3)
            sx, sy = SRC_X[p], SRC_Y0 + r * SRC_PITCH
            tile = img.crop((sx - 7, sy, sx + PILL_W + 7, sy + PILL_H)).resize(
                (NEW_W, NEW_H), Image.LANCZOS).convert('RGBA')
            tile.putalpha(rounded_mask(NEW_W, NEW_H, NEW_H // 2))
        out.paste(tile, (col_x(i), row_y(j)), tile)
    return out


def build_art():
    """The whole cover artwork, with every figure read from the data files."""
    import json
    stats = json.load(open('data/stats.json', encoding='utf-8'))
    n_lib = str(stats['libraries']['count'])
    n_res = str(stats['libraries']['resources'])
    img = Image.open(SRC).convert('RGB')
    FB = (600, 380, 1010, 556)
    img = draw_number(img, (788, 384, 950, 470), (792, 390, 946, 462), n_res, fit_box=FB)
    img = draw_number(img, (826, 472, 934, 552), (830, 480, 926, 542), n_lib, fit_box=FB)
    img = rebuild_grid(img)
    w, h = img.size
    return img.resize((1080, round(h * 1080 / w)), Image.LANCZOS)
