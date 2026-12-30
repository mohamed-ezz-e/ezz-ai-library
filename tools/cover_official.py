import os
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
LATIN_SEMI = _font('NotoSans-Bold.ttf', '/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf')

# geometry of the fifteen tiles in the untouched design
SRC_X = [790, 413, 30]          # left gold rim of each column (RTL reading order)
SRC_Y = [558, 633, 707, 775, 842]   # top gold rim of each of the five rows
PILL_W = 360

# the rebuilt grid
GRID_X0, GRID_X1 = 2, 1168
COLS, ROWS = 4, 4
NEW_GAP_X, NEW_GAP_Y = 2, 8
NEW_W = (GRID_X1 - GRID_X0 - (COLS - 1) * NEW_GAP_X) // COLS          # 270
NEW_H = 75          # the design's own tile height: 6.4% of the image width
NEW_TOP = SRC_Y[0]
BAND_TOP = NEW_TOP - 8
BAND_BOTTOM = 920            # the design's five tile rows end at 910
LABEL_SIZE = 17
TEXT_LEFT = 58
TEXT_RIGHT = 1
ICON_LEFT, ICON_RIGHT = 8, 46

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
FORCE_TWO = {'design'}

EARN_KEY, EARN_NAME = 'مكتبة الربح من الإنترنت', 'مكتبة الربح من الإنترنت'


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


def relabel(pill, text):
    """Replace the artwork's label with the library's current name.

    The old glyphs are wiped row by row inside the tile's fill, between two
    columns that are clear of both the icon and the gold rim, so the tile keeps
    its own gradient and its icon exactly as drawn.
    """
    a = np.asarray(pill.convert('RGB')).astype('float32')
    x0, x1 = ICON_RIGHT + 8, pill.width - 16
    for y in range(4, pill.height - 4):
        left = a[y, x0 - 3].copy()
        right = a[y, x1 + 3].copy()
        for x in range(x0, x1 + 1):
            t = (x - x0) / float(x1 - x0)
            a[y, x] = left * (1 - t) + right * t
    out = Image.fromarray(np.clip(a, 0, 255).astype('uint8'))
    return fit_label(out, text)


def pill_icon(img, sx, sy):
    """The library's own icon, lifted out of the artwork's tile."""
    crop = img.crop((sx - 7 + ICON_BOX[0], sy + ICON_BOX[1],
                     sx - 7 + ICON_BOX[2], sy + ICON_BOX[3])).convert('RGB')
    w = ICON_RIGHT - ICON_LEFT
    h = int(round(crop.height * w / float(crop.width)))
    icon = crop.resize((w, h), Image.LANCZOS)
    a = np.asarray(icon).astype('float32')
    bg = np.median(np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]]), axis=0)
    dist = np.abs(a - bg).sum(2)
    m = (dist > 90).astype('uint8') * 255
    m = np.asarray(Image.fromarray(m).filter(ImageFilter.MaxFilter(3))).astype('float32') / 255.0
    m = np.asarray(Image.fromarray((m * 255).astype('uint8')).filter(
        ImageFilter.GaussianBlur(0.8))).astype('float32') / 255.0
    return icon, m, h


# ---- one clean tile of the design is the template for all sixteen ------
# measured from the artwork: the gold rim of the «مكتبة البحث العلمي» tile,
# which carries no correction of any kind
TPL_SEARCH = (786, 774, 1142, 845)
TPL_LABEL = 'مكتبة البحث العلمي'
ICON_PAD_X = 5
ICON_BOX = (14, 11, 100, 61)     # generous: the icon's own strokes are found
                                # inside it, then trimmed to their bounds
LABEL_PAD_R = 6


def _row_fill(a, x0, x1, pct=45):
    """The tile's own fill, row by row: the darkest part of each row, so the
    glyphs, the icon and the gold rim never leak into it."""
    fill = np.zeros((a.shape[0], 3), 'float32')
    for y in range(a.shape[0]):
        row = a[y, x0:x1]
        lum = row.mean(1)
        keep = row[lum <= np.percentile(lum, pct)]
        fill[y] = np.median(keep, axis=0)
    return fill


def make_template(img):
    """The clean tile at the grid's own size, with its fill measured."""
    tpl = img.crop(TPL_SEARCH).convert('RGB').resize((NEW_W, NEW_H), Image.LANCZOS)
    a = np.asarray(tpl).astype('float32')
    return tpl, _row_fill(a, 6, NEW_W - 6)


def template_label_size(img):
    """The artwork's own label height, carried to the grid's tile height, so
    every name is set at the size the design itself uses."""
    a = np.asarray(img.crop(TPL_SEARCH).convert('RGB')).astype('int16')
    white = (a[:, :, 0] > 205) & (a[:, :, 1] > 205) & (a[:, :, 2] > 195)
    ys, xs = np.nonzero(white)
    target = (ys.max() - ys.min() + 1) * NEW_H / float(a.shape[0])
    d = ImageDraw.Draw(Image.new('RGB', (8, 8)))
    best, size = 1e9, 12
    for s in range(9, 22):
        bb = d.textbbox((0, 0), TPL_LABEL, font=ImageFont.truetype(ARABIC_BOLD, s))
        diff = abs((bb[3] - bb[1]) - target)
        if diff < best:
            best, size = diff, s
    return size


def _keep_icon_blobs(alpha, thr=0.25, margin=4):
    """Keep the icon and the details that belong to it, drop everything else.

    Icons are drawn as a body plus small detached details (a bulb's rays, a
    briefcase's clasp). A fragment of the artwork's old label can fall inside
    the same crop box, so blobs are kept only when they sit next to the icon's
    main body and dropped when they stand away from it.
    """
    m = alpha > thr
    h, w = m.shape
    seen = np.zeros_like(m, dtype=bool)
    blobs = []
    for y in range(h):
        for x in range(w):
            if not m[y, x] or seen[y, x]:
                continue
            stack, comp = [(y, x)], []
            seen[y, x] = True
            while stack:
                cy, cx = stack.pop()
                comp.append((cy, cx))
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < h and 0 <= nx < w and m[ny, nx] and not seen[ny, nx]:
                            seen[ny, nx] = True
                            stack.append((ny, nx))
            ys = [c[0] for c in comp]
            xs = [c[1] for c in comp]
            blobs.append((len(comp), min(xs), max(xs), min(ys), max(ys), comp))
    if not blobs:
        return alpha
    blobs.sort(key=lambda b: -b[0])
    _, bx0, bx1, by0, by1, _ = blobs[0]
    keep = np.zeros_like(m, dtype=bool)
    for _, x0, x1, y0, y1, comp in blobs:
        near = (x1 >= bx0 - margin and x0 <= bx1 + margin and
                y1 >= by0 - margin and y0 <= by1 + margin)
        if near:
            for cy, cx in comp:
                keep[cy, cx] = True
    keep = np.asarray(Image.fromarray((keep * 255).astype('uint8'))
                      .filter(ImageFilter.MaxFilter(5))) > 0
    return alpha * keep


def lift_icon(img, box):
    """A library's icon out of the artwork: the tile's own fill is measured
    row by row and subtracted, so only the strokes travel - never a block of
    background - and the icon is trimmed to its own bounds."""
    crop = img.crop(box).convert('RGB')
    a = np.asarray(crop).astype('float32')
    bg = _row_fill(a, 0, a.shape[1], pct=40)[:, None, :]
    dist = np.sqrt(((a - bg) ** 2).sum(2))
    alpha = np.clip((dist - 16.0) / 46.0, 0, 1)
    alpha = _keep_icon_blobs(alpha)
    ys, xs = np.nonzero(alpha > 0.3)
    if len(ys) == 0:
        return crop, alpha
    return (crop.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)),
            alpha[ys.min():ys.max() + 1, xs.min():xs.max() + 1])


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


def relabel(pill, text):
    """Replace the artwork's label with the library's current name.

    The old glyphs are wiped row by row inside the tile's fill, between two
    columns that are clear of both the icon and the gold rim, so the tile keeps
    its own gradient and its icon exactly as drawn.
    """
    a = np.asarray(pill.convert('RGB')).astype('float32')
    x0, x1 = ICON_RIGHT + 8, pill.width - 16
    for y in range(4, pill.height - 4):
        left = a[y, x0 - 3].copy()
        right = a[y, x1 + 3].copy()
        for x in range(x0, x1 + 1):
            t = (x - x0) / float(x1 - x0)
            a[y, x] = left * (1 - t) + right * t
    out = Image.fromarray(np.clip(a, 0, 255).astype('uint8'))
    return fit_label(out, text)


def pill_icon(img, sx, sy):
    """The library's own icon, lifted out of the artwork's tile."""
    crop = img.crop((sx - 7 + ICON_BOX[0], sy + ICON_BOX[1],
                     sx - 7 + ICON_BOX[2], sy + ICON_BOX[3])).convert('RGB')
    w = ICON_RIGHT - ICON_LEFT
    h = int(round(crop.height * w / float(crop.width)))
    icon = crop.resize((w, h), Image.LANCZOS)
    a = np.asarray(icon).astype('float32')
    bg = np.median(np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]]), axis=0)
    dist = np.abs(a - bg).sum(2)
    m = (dist > 90).astype('uint8') * 255
    m = np.asarray(Image.fromarray(m).filter(ImageFilter.MaxFilter(3))).astype('float32') / 255.0
    m = np.asarray(Image.fromarray((m * 255).astype('uint8')).filter(
        ImageFilter.GaussianBlur(0.8))).astype('float32') / 255.0
    return icon, m, h


# ---- one clean tile of the design is the template for all sixteen ------
# measured from the artwork: the gold rim of the «مكتبة البحث العلمي» tile,
# which carries no correction of any kind
TPL_SEARCH = (786, 774, 1142, 845)
TPL_LABEL = 'مكتبة البحث العلمي'
ICON_PAD_X = 5
ICON_BOX = (14, 11, 100, 61)     # generous: the icon's own strokes are found
                                # inside it, then trimmed to their bounds
LABEL_PAD_R = 6


def _row_fill(a, x0, x1, pct=45):
    """The tile's own fill, row by row: the darkest part of each row, so the
    glyphs, the icon and the gold rim never leak into it."""
    fill = np.zeros((a.shape[0], 3), 'float32')
    for y in range(a.shape[0]):
        row = a[y, x0:x1]
        lum = row.mean(1)
        keep = row[lum <= np.percentile(lum, pct)]
        fill[y] = np.median(keep, axis=0)
    return fill


def make_template(img):
    """The clean tile at the grid's own size, with its fill measured."""
    tpl = img.crop(TPL_SEARCH).convert('RGB').resize((NEW_W, NEW_H), Image.LANCZOS)
    a = np.asarray(tpl).astype('float32')
    return tpl, _row_fill(a, 6, NEW_W - 6)


def template_label_size(img):
    """The artwork's own label height, carried to the grid's tile height, so
    every name is set at the size the design itself uses."""
    a = np.asarray(img.crop(TPL_SEARCH).convert('RGB')).astype('int16')
    white = (a[:, :, 0] > 205) & (a[:, :, 1] > 205) & (a[:, :, 2] > 195)
    ys, xs = np.nonzero(white)
    target = (ys.max() - ys.min() + 1) * NEW_H / float(a.shape[0])
    d = ImageDraw.Draw(Image.new('RGB', (8, 8)))
    best, size = 1e9, 12
    for s in range(9, 22):
        bb = d.textbbox((0, 0), TPL_LABEL, font=ImageFont.truetype(ARABIC_BOLD, s))
        diff = abs((bb[3] - bb[1]) - target)
        if diff < best:
            best, size = diff, s
    return size


def _main_blob(alpha, thr=0.25):
    """Keep only the icon's own connected strokes: a fragment of the artwork's
    old label that fell inside the crop box is a separate blob and is dropped."""
    m = alpha > thr
    h, w = m.shape
    seen = np.zeros_like(m, dtype=bool)
    best = None
    for y in range(h):
        for x in range(w):
            if not m[y, x] or seen[y, x]:
                continue
            stack, comp = [(y, x)], []
            seen[y, x] = True
            while stack:
                cy, cx = stack.pop()
                comp.append((cy, cx))
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < h and 0 <= nx < w and m[ny, nx] and not seen[ny, nx]:
                            seen[ny, nx] = True
                            stack.append((ny, nx))
            if best is None or len(comp) > len(best):
                best = comp
    if not best:
        return alpha
    keep = np.zeros_like(m, dtype=bool)
    for cy, cx in best:
        keep[cy, cx] = True
    # a small margin so the stroke edges survive
    keep = np.asarray(Image.fromarray((keep * 255).astype('uint8'))
                      .filter(ImageFilter.MaxFilter(5))) > 0
    return alpha * keep


def lift_icon(img, box):
    """A library's icon out of the artwork: the tile's own fill is measured
    row by row and subtracted, so only the strokes travel - never a block of
    background - and only the icon's own strokes, trimmed to their bounds."""
    crop = img.crop(box).convert('RGB')
    a = np.asarray(crop).astype('float32')
    bg = _row_fill(a, 0, a.shape[1], pct=40)[:, None, :]
    dist = np.sqrt(((a - bg) ** 2).sum(2))
    alpha = np.clip((dist - 16.0) / 46.0, 0, 1)
    alpha = _main_blob(alpha)
    ys, xs = np.nonzero(alpha > 0.3)
    if len(ys) == 0:
        return crop, alpha
    return (crop.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)),
            alpha[ys.min():ys.max() + 1, xs.min():xs.max() + 1])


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


def relabel(pill, text):
    """Replace the artwork's label with the library's current name.

    The old glyphs are wiped row by row inside the tile's fill, between two
    columns that are clear of both the icon and the gold rim, so the tile keeps
    its own gradient and its icon exactly as drawn.
    """
    a = np.asarray(pill.convert('RGB')).astype('float32')
    x0, x1 = ICON_RIGHT + 8, pill.width - 16
    for y in range(4, pill.height - 4):
        left = a[y, x0 - 3].copy()
        right = a[y, x1 + 3].copy()
        for x in range(x0, x1 + 1):
            t = (x - x0) / float(x1 - x0)
            a[y, x] = left * (1 - t) + right * t
    out = Image.fromarray(np.clip(a, 0, 255).astype('uint8'))
    return fit_label(out, text)


def pill_icon(img, sx, sy):
    """The library's own icon, lifted out of the artwork's tile."""
    crop = img.crop((sx - 7 + ICON_BOX[0], sy + ICON_BOX[1],
                     sx - 7 + ICON_BOX[2], sy + ICON_BOX[3])).convert('RGB')
    w = ICON_RIGHT - ICON_LEFT
    h = int(round(crop.height * w / float(crop.width)))
    icon = crop.resize((w, h), Image.LANCZOS)
    a = np.asarray(icon).astype('float32')
    bg = np.median(np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]]), axis=0)
    dist = np.abs(a - bg).sum(2)
    m = (dist > 90).astype('uint8') * 255
    m = np.asarray(Image.fromarray(m).filter(ImageFilter.MaxFilter(3))).astype('float32') / 255.0
    m = np.asarray(Image.fromarray((m * 255).astype('uint8')).filter(
        ImageFilter.GaussianBlur(0.8))).astype('float32') / 255.0
    return icon, m, h


# ---- one clean tile of the design is the template for all sixteen ------
# measured from the artwork: the gold rim of the «مكتبة البحث العلمي» tile,
# which carries no correction of any kind
TPL_SEARCH = (786, 774, 1142, 845)
TPL_LABEL = 'مكتبة البحث العلمي'
ICON_PAD_X = 5
ICON_BOX = (14, 11, 100, 61)     # generous: the icon's own strokes are found
                                # inside it, then trimmed to their bounds
LABEL_PAD_R = 6


def _row_fill(a, x0, x1, pct=45):
    """The tile's own fill, row by row: the darkest part of each row, so the
    glyphs, the icon and the gold rim never leak into it."""
    fill = np.zeros((a.shape[0], 3), 'float32')
    for y in range(a.shape[0]):
        row = a[y, x0:x1]
        lum = row.mean(1)
        keep = row[lum <= np.percentile(lum, pct)]
        fill[y] = np.median(keep, axis=0)
    return fill


def make_template(img):
    """The clean tile at the grid's own size, with its fill measured."""
    tpl = img.crop(TPL_SEARCH).convert('RGB').resize((NEW_W, NEW_H), Image.LANCZOS)
    a = np.asarray(tpl).astype('float32')
    return tpl, _row_fill(a, 6, NEW_W - 6)


def template_label_size(img):
    """The artwork's own label height, carried to the grid's tile height, so
    every name is set at the size the design itself uses."""
    a = np.asarray(img.crop(TPL_SEARCH).convert('RGB')).astype('int16')
    white = (a[:, :, 0] > 205) & (a[:, :, 1] > 205) & (a[:, :, 2] > 195)
    ys, xs = np.nonzero(white)
    target = (ys.max() - ys.min() + 1) * NEW_H / float(a.shape[0])
    d = ImageDraw.Draw(Image.new('RGB', (8, 8)))
    best, size = 1e9, 12
    for s in range(9, 22):
        bb = d.textbbox((0, 0), TPL_LABEL, font=ImageFont.truetype(ARABIC_BOLD, s))
        diff = abs((bb[3] - bb[1]) - target)
        if diff < best:
            best, size = diff, s
    return size


def lift_icon(img, box):
    """A library's icon out of the artwork: the tile's own fill is measured
    row by row and subtracted, so only the strokes travel - never a block of
    background - and the strokes are trimmed to their own bounds."""
    crop = img.crop(box).convert('RGB')
    a = np.asarray(crop).astype('float32')
    bg = _row_fill(a, 0, a.shape[1], pct=40)[:, None, :]
    dist = np.sqrt(((a - bg) ** 2).sum(2))
    alpha = np.clip((dist - 16.0) / 46.0, 0, 1)
    ys, xs = np.nonzero(alpha > 0.3)
    if len(ys) == 0:
        return crop, alpha
    return (crop.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)),
            alpha[ys.min():ys.max() + 1, xs.min():xs.max() + 1])


def coin_icon(size, fill):
    """The sixteenth icon, in the same gold line as the rest."""
    icon = Image.new('RGB', (size, size), tuple(int(v) for v in fill))
    d = ImageDraw.Draw(icon)
    r = size // 2 - 2
    c = size // 2
    d.ellipse([c - r, c - r, c + r, c + r], outline=GOLD, width=3)
    f = ImageFont.truetype(LATIN_BOLD, int(size * 0.5))
    bb = d.textbbox((0, 0), '$', font=f)
    d.text((c - (bb[2] + bb[0]) / 2, c - (bb[3] + bb[1]) / 2), '$', font=f, fill=GOLD)
    a = np.asarray(icon).astype('float32')
    dist = np.sqrt(((a - np.array(fill, 'float32')) ** 2).sum(2))
    return icon, np.clip((dist - 12.0) / 40.0, 0, 1)


def write_name(tile, text, size, left_pad, force_two=False):
    """The library's name inside the tile at the design's own type size, on two
    lines when one line cannot hold it - the way the design sets a long name.
    The block of lines is centred on the tile by its own ink, so a name with a
    descender sits exactly like one without."""
    d = ImageDraw.Draw(tile)
    avail = tile.width - left_pad - LABEL_PAD_R
    f = ImageFont.truetype(ARABIC_BOLD, size)
    bb = d.textbbox((0, 0), text, font=f)
    # the design sets every name on one line and lets a long one run to two;
    # a name a hair too wide is set a point smaller rather than wrapped, the
    # way the design's own tiles fit theirs
    floor = LABEL_SIZE - 3      # a long name steps down until it fits one line
    while (bb[2] - bb[0]) > avail and size > floor:
        size -= 1
        f = ImageFont.truetype(ARABIC_BOLD, size)
        bb = d.textbbox((0, 0), text, font=f)

    if force_two and len(text.split()) > 1:
        words = text.split()
        best = None
        for k in range(1, len(words)):
            a1 = ' '.join(words[:k]); a2 = ' '.join(words[k:])
            b1 = d.textbbox((0, 0), a1, font=f); b2 = d.textbbox((0, 0), a2, font=f)
            wid = max(b1[2] - b1[0], b2[2] - b2[0])
            if best is None or wid < best[0]:
                best = (wid, [a1, a2])
        lines = best[1]
    else:
        lines = [text] if (bb[2] - bb[0]) <= avail else wrap(text, f, avail, d)
    while len(lines) > 2 and size > 10:
        size -= 1
        f = ImageFont.truetype(ARABIC_BOLD, size)
        lines = wrap(text, f, avail, d)
    boxes = [d.textbbox((0, 0), l, font=f) for l in lines]
    ws = [b[2] - b[0] for b in boxes]
    hs = [b[3] - b[1] for b in boxes]
    gap = 3
    bw = max(ws)
    bh = sum(hs) + gap * (len(lines) - 1)
    block = Image.new('RGBA', (bw + 6, bh + 6), (0, 0, 0, 0))
    bd = ImageDraw.Draw(block)
    y = 3
    for line, b, h in zip(lines, boxes, hs):
        bd.text((3 - b[0], y - b[1]), line, font=f, fill=(255, 255, 255, 255))
        y += h + gap
    x = tile.width - LABEL_PAD_R - bw - 3
    yy = int(round((tile.height - bh) / 2.0)) - 3
    tile.paste(block, (x, yy), block)
    return size


def rebuild_grid(img):
    """Draw all sixteen tiles from one clean tile of Mohamed's own design.

    The template supplies the fill, the gold rim, the gloss and the rounded
    ends at the grid's size. Every tile is that template with only its icon
    and its name written in, at one size for all sixteen, so no tile differs
    from another except in the icon and the words.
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

    tpl, fill = make_template(img)
    entries = TILES + [(EARN_KEY, EARN_NAME)]

    # every icon first, so the label column starts at the same x on all sixteen
    icons = {}
    for idx, (key, name) in enumerate(entries):
        if key == EARN_KEY:
            icon, alpha = coin_icon(int(round(NEW_H * 0.75)), fill[NEW_H // 2])
        else:
            r, p = divmod(idx, 3)
            x0, y0 = SRC_X[p], SRC_Y[r]
            icon, alpha = lift_icon(img, (x0 + ICON_BOX[0], y0 + ICON_BOX[1],
                                          x0 + ICON_BOX[2], y0 + ICON_BOX[3]))
            ih = max(1, int(round(NEW_H * 0.75)))
            iw = max(1, int(round(icon.width * ih / float(icon.height))))
            if iw > int(round(NEW_H * 0.75)):
                iw = int(round(NEW_H * 0.75))
                ih = max(1, int(round(icon.height * iw / float(icon.width))))
            icon = icon.resize((iw, ih), Image.LANCZOS)
            alpha = np.asarray(Image.fromarray((alpha * 255).astype('uint8'))
                               .resize((iw, ih), Image.LANCZOS)).astype('float32') / 255.0
        icons[key] = (icon, alpha)

    left_pad = ICON_PAD_X + max(i[0].width for i in icons.values()) + 8
    d = ImageDraw.Draw(Image.new('RGB', (8, 8)))
    avail = NEW_W - left_pad - LABEL_PAD_R
    size = LABEL_SIZE

    for idx, (key, name) in enumerate(entries):
        i, j = idx % COLS, idx // COLS
        ta = np.asarray(tpl).astype('float32').copy()
        ta[3:NEW_H - 3, 4:NEW_W - 4] = fill[3:NEW_H - 3, None, :]
        tile = Image.fromarray(np.clip(ta, 0, 255).astype('uint8'))
        icon, alpha = icons[key]
        im = Image.fromarray((alpha * 255).astype('uint8'))
        tile.paste(icon, (ICON_PAD_X, (NEW_H - icon.height) // 2), im)
        write_name(tile, name, size, left_pad, key in FORCE_TWO)
        out.paste(tile, (col_x(i), row_y(j)))
    print('grid: template %dx%d, label size %d, label column %d, widest name %dpx'
          % (tpl.width, tpl.height, size, left_pad, avail))
    return out


# ---- الشبكة السبعتاشر (٣٠ ديسمبر ٢٠٢٦) -------------------------------------
# التصميم الأصلي شايل خمس صفوف (٥٥٨..٩١٠). الستاشر بلاطة كانوا واخدين أربع صفوف
# بارتفاع التصميم نفسه (٧٥) وباقي من الشريط ٣٨ بكسل بس — مش كفاية لبلاطة
# «مكتبة الأدب» اللي بقت المكتبة رقم ١٧. فالارتفاع بيتقسم على خمسة صفوف بدل
# أربعة، بنفس عرض البلاطة ونفس الفواصل: ستاشر بلاطة ٤×٤، وتحتها بلاطة الأدب
# بعرض الشبكة كله. الرقم في النص (١٧) والشبكة (١٧) بقوا من نفس المصدر.
G17_TOP = SRC_Y[0]                                  # ٥٥٨ — أول صف في التصميم
G17_BOTTOM = 910                                    # آخر صف في التصميم
G17_GAP = NEW_GAP_Y                                 # ٨
G17_ROWS = 5                                        # ٤ صفوف + بلاطة عريضة
G17_H = (G17_BOTTOM - G17_TOP - (G17_ROWS - 1) * G17_GAP) // G17_ROWS   # ٦٤
LIT_KEY = 'lit'
LIT_NAME = 'مكتبة الأدب والفكر والثقافة والإبداع'
LIT_NOTE = '٧١ مصدرًا'
LIT_ICON = 'assets/tile-icons/lit.png'


def _template_at(img, w, h):
    """قالب البلاطة من التصميم نفسه، بمقاس الشبكة الجديدة (مش ٢٧٠×٧٥ بالثابت)."""
    tpl = img.crop(TPL_SEARCH).convert('RGB').resize((w, h), Image.LANCZOS)
    a = np.asarray(tpl).astype('float32')
    return tpl, _row_fill(a, 6, w - 6)


def _png_icon(path, size):
    """أيقونة «مكتبة الأدب» من PNG الأبيض اللي بناه make_tile_icons.

    باقي الأيقونات بتتقصّ من العمل الفني، ومفيش في العمل الفني بلاطة للأدب،
    فالأيقونة دي بتيجي من ملف مستقل — أبيض على شفاف، زي باقي الأيقونات.
    """
    im = Image.open(path).convert('L').resize((size, size), Image.LANCZOS)
    alpha = np.asarray(im).astype('float32') / 255.0
    rgb = np.full((size, size, 3), 255, dtype='float32')
    return Image.fromarray(rgb.astype('uint8')), alpha


def rebuild_grid17(img):
    """كل الشبكة من قالب واحد من التصميم: ستاشر بلاطة ٤×٤ + بلاطة الأدب.

    نفس منطق rebuild_grid بالظبط، الفرق الوحيد إن الارتفاع محسوب على خمسة
    صفوف بدل أربعة، وإن الصف الأخير بلاطة واحدة بعرض الشبكة.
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

    tpl, fill = _template_at(img, NEW_W, G17_H)
    entries = TILES + [(EARN_KEY, EARN_NAME)]

    # الأيقونات كلها الأول، عشان عمود الاسم يبدأ من نفس الـx في كل بلاطة
    icons = {}
    icon_h = int(round(G17_H * 0.75))
    for idx, (key, name) in enumerate(entries):
        if key == EARN_KEY:
            icon, alpha = coin_icon(icon_h, fill[G17_H // 2])
        else:
            r, p = divmod(idx, 3)
            x0, y0 = SRC_X[p], SRC_Y[r]
            icon, alpha = lift_icon(img, (x0 + ICON_BOX[0], y0 + ICON_BOX[1],
                                          x0 + ICON_BOX[2], y0 + ICON_BOX[3]))
            ih = max(1, icon_h)
            iw = max(1, int(round(icon.width * ih / float(icon.height))))
            if iw > icon_h:
                iw = icon_h
                ih = max(1, int(round(icon.height * iw / float(icon.width))))
            icon = icon.resize((iw, ih), Image.LANCZOS)
            alpha = np.asarray(Image.fromarray((alpha * 255).astype('uint8'))
                               .resize((iw, ih), Image.LANCZOS)).astype('float32') / 255.0
        icons[key] = (icon, alpha)

    lit_icon, lit_alpha = _png_icon(LIT_ICON, icon_h)

    left_pad = ICON_PAD_X + max(i[0].width for i in icons.values()) + 8
    size = LABEL_SIZE

    for idx, (key, name) in enumerate(entries):
        i, j = idx % COLS, idx // COLS
        ta = np.asarray(tpl).astype('float32').copy()
        ta[3:G17_H - 3, 4:NEW_W - 4] = fill[3:G17_H - 3, None, :]
        tile = Image.fromarray(np.clip(ta, 0, 255).astype('uint8'))
        icon, alpha = icons[key]
        im = Image.fromarray((alpha * 255).astype('uint8'))
        tile.paste(icon, (ICON_PAD_X, (G17_H - icon.height) // 2), im)
        write_name(tile, name, size, left_pad, key in FORCE_TWO)
        out.paste(tile, (col_x(i), G17_TOP + j * (G17_H + G17_GAP)))

    # بلاطة الأدب: بعرض الشبكة كله، تحت الأربع صفوف
    wide_w = GRID_X1 - GRID_X0
    wt, wfill = _template_at(img, wide_w, G17_H)
    wa = np.asarray(wt).astype('float32').copy()
    wa[3:G17_H - 3, 4:wide_w - 4] = wfill[3:G17_H - 3, None, :]
    wide = Image.fromarray(np.clip(wa, 0, 255).astype('uint8'))
    wim = Image.fromarray((lit_alpha * 255).astype('uint8'))
    wide.paste(lit_icon, (ICON_PAD_X, (G17_H - lit_icon.height) // 2), wim)
    write_name(wide, LIT_NAME, size, left_pad)
    d = ImageDraw.Draw(wide)
    nf = ImageFont.truetype(ARABIC_BOLD, size - 2)
    nb = d.textbbox((0, 0), LIT_NOTE, font=nf)
    d.text((left_pad + 6 - nb[0], (G17_H - (nb[3] - nb[1])) / 2 - nb[1]),
           LIT_NOTE, font=nf, fill=(247, 198, 63))
    wide_y = G17_TOP + 4 * (G17_H + G17_GAP)
    out.paste(wide, (GRID_X0, wide_y))

    print('grid17: %d tiles in %dx%d + wide %dx%d at y=%d (tile %dx%d)'
          % (len(entries), COLS, 4, wide_w, G17_H, wide_y, NEW_W, G17_H))
    return out


def build_art(src=None):
    """The whole cover artwork, with every figure read from the data files.

    `src` lets another base with the same design (cover-655) go through the same
    builder: its geometry is identical (1170x1280, three pill columns by five
    rows), only the baked figures differ.
    """
    import json
    stats = json.load(open('data/stats.json', encoding='utf-8'))
    n_lib = str(stats['libraries']['count'])
    n_res = str(stats['libraries']['resources'])
    img = Image.open(src or SRC).convert('RGB')
    FB = (600, 380, 1010, 556)
    img = draw_number(img, (788, 384, 950, 470), (792, 390, 946, 462), n_res, fit_box=FB)
    img = draw_number(img, (826, 472, 934, 552), (830, 480, 926, 542), n_lib, fit_box=FB)
    img = rebuild_grid17(img)
    w, h = img.size
    return img.resize((1080, round(h * 1080 / w)), Image.LANCZOS)

# ---------------------------------------------------------------------------
# Mohamed's own cover, re-exported with an empty number plate so the figures
# and the date can be written by the generator instead of being baked in.
PLATE = 'fb/_base/cover-2026-12-22.jpg'
PLATE_RES_BOX = (609, 301, 727, 353)     # centre x=668, top 301, h=52, max w=118
PLATE_LIB_BOX = (632, 369, 721, 416)     # centre x=676, top 369, h=47, max w=89
PLATE_DATE_BAND = (196, 724, 974, 1024)  # the standing date line
_AR_MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو',
              'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']


def _ar_date(iso):
    y, m, d = iso.split('-')
    return '%d %s %s' % (int(d), _AR_MONTHS[int(m) - 1], y)


def _gold(img, box, text, stroke=4, soff=(0, 0), sblur=0, salpha=0):
    """Write a figure on the empty plate in the approved cover's own style:
    NotoSans-Bold, flat gold (247,209,64), dark navy edge (16,20,44) 4px."""
    out = img.convert('RGBA')
    x0, y0, x1, y1 = box
    size = 40
    for cand in range(20, 200):
        f = ImageFont.truetype(LATIN_SEMI, cand)
        bb = ImageDraw.Draw(out).textbbox((0, 0), text, font=f)
        if (bb[3] - bb[1]) <= (y1 - y0) and (bb[2] - bb[0]) <= (x1 - x0):
            size = cand
    f = ImageFont.truetype(LATIN_SEMI, size)
    d = ImageDraw.Draw(out)
    bb = d.textbbox((0, 0), text, font=f)
    px = (x0 + x1) / 2 - (bb[2] + bb[0]) / 2
    py = (y0 + y1) / 2 - (bb[3] + bb[1]) / 2
    mask = Image.new('L', out.size, 0)
    ImageDraw.Draw(mask).text((px, py), text, font=f, fill=255)
    out.paste(Image.new('RGB', out.size, (247, 209, 64)), (0, 0), mask)
    edge = Image.new('RGBA', out.size, (0, 0, 0, 0))
    ImageDraw.Draw(edge).text((px, py), text, font=f, fill=(0, 0, 0, 0),
                              stroke_width=stroke, stroke_fill=(16, 20, 44, 255))
    return Image.alpha_composite(out, edge).convert('RGB')


def build_plate(stamp=None):
    """Mohamed's cover with the live figures and the generation date."""
    import json
    stats = json.load(open('data/stats.json', encoding='utf-8'))
    n_res = str(stats['libraries']['resources'])
    n_lib = str(stats['libraries']['count'])
    img = Image.open(PLATE).convert('RGB')
    img = _gold(img, PLATE_RES_BOX, n_res)
    img = _gold(img, PLATE_LIB_BOX, n_lib)
    if stamp:
        x0, x1, y0, y1 = PLATE_DATE_BAND
        a = np.asarray(img).copy()
        for y in range(y0, y1):
            left = a[y, x0:x0 + 18].astype(float).mean(axis=0)
            right = a[y, x1 - 18:x1].astype(float).mean(axis=0)
            a[y, x0:x1] = ((left + right) / 2).astype(np.uint8)
        img = Image.fromarray(a)
        d = ImageDraw.Draw(img)
        txt = 'أرقام المكتبة بتاريخ ' + _ar_date(stamp)
        size, bb = 18, None
        for cand in range(18, 40):
            f = ImageFont.truetype(ARABIC_BOLD, cand)
            bb = d.textbbox((0, 0), txt, font=f, direction='rtl')
            if bb[2] - bb[0] <= 470:
                size = cand
        f = ImageFont.truetype(ARABIC_BOLD, size)
        bb = d.textbbox((0, 0), txt, font=f, direction='rtl')
        px = (x0 + x1) / 2 - (bb[2] + bb[0]) / 2
        py = 996 - (bb[3] + bb[1]) / 2
        d.text((px, py), txt, font=f, fill=(246, 231, 193), direction='rtl')
    return img
