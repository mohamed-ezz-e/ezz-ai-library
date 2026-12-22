#!/usr/bin/env python3
"""Rebuild the library grid on a poster: 16 tiles, four rows of four.

The posters were drawn with fifteen tiles in five columns. A sixteenth library
would sit alone on a fourth row, so the grid is rebuilt as 4x4 at the same tile
size, and the artwork below it moves down to make room. Tiles are lifted from
the untouched artwork (fb/_base) and the missing one is drawn here from the
library's own name, icon and colour, so a new library is data, not design work.
"""
from PIL import Image, ImageDraw, ImageFont
import numpy as np

ARABIC_BOLD = '/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf'
LATIN_BOLD = '/usr/share/fonts/truetype/noto/NotoSans-ExtraBold.ttf'

# where the fifteen tiles sit in the untouched artwork
SRC_COLS = [30, 240, 445, 650, 860]
SRC_ROWS = [828, 966, 1098]
TILE_W, TILE_H = 196, 124

GAP = 18
COLS = 4
BAND_TOP = 828
EXTRA = 4 * TILE_H + 3 * GAP - (SRC_ROWS[-1] + TILE_H - BAND_TOP)   # 156
BAND_BOTTOM = BAND_TOP + 4 * TILE_H + 3 * GAP

ORDER = ['islamic', 'life', 'laws', 'opps', 'ai',
         'design', 'dev', 'marketing', 'management', 'research',
         'education', 'engineering', 'languages', 'selfdev', 'templates',
         'earn']

EARN = {'name': ('مكتبة طرق الربح', 'من الإنترنت'), 'icon': '$',
        'top': (18, 165, 200), 'bottom': (10, 96, 140)}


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
    tile = Image.new('RGB', (w, h), spec['bottom'])
    d = ImageDraw.Draw(tile)
    for y in range(h):
        t = y / max(1, h - 1)
        c = tuple(int(spec['top'][k] * (1 - t) + spec['bottom'][k] * t) for k in range(3))
        d.line([(0, y), (w, y)], fill=c)
    d.rounded_rectangle([1, 1, w - 2, h - 2], radius=15, outline=(255, 255, 255), width=2)
    icon = ImageFont.truetype(LATIN_BOLD, 46)
    bb = d.textbbox((0, 0), spec['icon'], font=icon)
    d.text(((w - (bb[2] - bb[0])) / 2 - bb[0], 8 - bb[1]), spec['icon'], font=icon, fill=(255, 255, 255))
    f = ImageFont.truetype(ARABIC_BOLD, 18)
    for k, line in enumerate(spec['name']):
        bb = d.textbbox((0, 0), line, font=f)
        d.text(((w - (bb[2] - bb[0])) / 2 - bb[0], 70 + k * 23 - bb[1]), line, font=f, fill=(255, 255, 255))
    out = tile.convert('RGBA')
    out.putalpha(rounded_mask(w, h))
    return out


def compose(img):
    """Return a copy of `img` with the grid rebuilt as 4x4 including the earn tile."""
    a = np.asarray(img.convert('RGB')).astype('float32')
    H, W = a.shape[:2]
    tiles = []
    for key in ORDER[:15]:
        i = ORDER.index(key) % 5
        j = ORDER.index(key) // 5
        x, y = SRC_COLS[i], SRC_ROWS[j]
        crop = img.crop((x, y, x + TILE_W, y + TILE_H)).convert('RGBA')
        crop.putalpha(rounded_mask(TILE_W, TILE_H))
        tiles.append(crop)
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
        out.paste(tile, (col_x(i), row_y(j)), tile)
    return out
