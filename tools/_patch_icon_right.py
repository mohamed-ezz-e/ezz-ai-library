import re

p = 'tools/poster_grid.py'
s = open(p, encoding='utf-8').read()

NEW_FUNCS = '''
def lift_icon(tile):
    """The tile's own icon, lifted off its fill and returned as RGBA."""
    a = np.asarray(tile.convert('RGB')).astype('float32')
    h, w = a.shape[:2]
    fill = a[:, w - 40:w - 8].mean(axis=1)
    y0, y1 = 6, h - 6
    x0, x1 = 10, min(104, w)
    sub = a[y0:y1, x0:x1]
    d = np.sqrt(((sub - fill[y0:y1, None, :]) ** 2).sum(2))
    alpha = np.clip((d - 12) / 45.0, 0, 1)
    m = alpha > 0.30
    ys, xs = np.nonzero(m)
    if len(ys) < 12:
        return None
    ay0, ay1 = max(0, ys.min() - 1), min(y1 - y0, ys.max() + 2)
    ax0, ax1 = max(0, xs.min() - 1), min(x1 - x0, xs.max() + 2)
    icon = Image.fromarray(np.clip(sub[ay0:ay1, ax0:ax1], 0, 255).astype('uint8')).convert('RGBA')
    icon.putalpha(Image.fromarray((alpha[ay0:ay1, ax0:ax1] * 255).astype('uint8')))
    return icon


def relabel_tile(tile, name):
    """Rebuild a tile in the cover's own layout: icon on the right, name on the left.

    The icon is lifted off the artwork's tile first, the whole interior is
    repainted between the tile's own margins so no glyph survives, and the
    icon is put back on the right with the library's name set beside it.
    """
    a = np.asarray(tile.convert('RGB')).astype('float32')
    h, w = a.shape[:2]
    icon = lift_icon(tile)
    t = np.linspace(0, 1, w - 8)[:, None]
    for y in range(3, h - 3):
        left = a[y, 4:14].mean(axis=0)
        right = a[y, w - 14:w - 4].mean(axis=0)
        a[y, 4:w - 4] = left[None, :] * (1 - t) + right[None, :] * t
    img = Image.fromarray(np.clip(a, 0, 255).astype('uint8'))
    if icon is not None:
        img.paste(icon, (w - 7 - icon.width, (h - icon.height) // 2), icon)
    d = ImageDraw.Draw(img)
    right_edge = w - 7 - (icon.width if icon is not None else 0) - 7
    max_w = max(60, right_edge - 8)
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
    return img
'''

i = s.index('def relabel_tile(tile, name):')
j = s.index('def compose(img):')
s = s[:i] + NEW_FUNCS.strip() + '\n\n\n' + s[j:]

NEW_MAKE = '''def make_tile(spec, w=TILE_W, h=TILE_H):
    tile = Image.new('RGB', (w, h), spec['bottom'])
    d = ImageDraw.Draw(tile)
    for y in range(h):
        t = y / max(1, h - 1)
        c = tuple(int(spec['top'][k] * (1 - t) + spec['bottom'][k] * t) for k in range(3))
        d.line([(0, y), (w, y)], fill=c)
    d.rounded_rectangle([1, 1, w - 2, h - 2], radius=15, outline=(255, 255, 255), width=2)
    icon = ImageFont.truetype(LATIN_BOLD, 40)
    bb = d.textbbox((0, 0), spec['icon'], font=icon)
    d.text((w - 14 - (bb[2] - bb[0]) - bb[0], (h - (bb[3] - bb[1])) / 2 - bb[1]),
           spec['icon'], font=icon, fill=(255, 255, 255))
    f = ImageFont.truetype(ARABIC_BOLD, LABEL_SIZE)
    right_edge = w - 14 - (bb[2] - bb[0]) - 10
    lines = label_lines(spec['name'], f, right_edge - 8, d)
    boxes = [d.textbbox((0, 0), l, font=f) for l in lines]
    hs = [b[3] - b[1] for b in boxes]
    bh = sum(hs) + 2 * (len(lines) - 1)
    y = (h - bh) / 2.0
    for line, b, hh in zip(lines, boxes, hs):
        lw = b[2] - b[0]
        d.text((right_edge - lw - b[0], y - b[1]), line, font=f, fill=(255, 255, 255))
        y += hh + 2
    out = tile.convert('RGBA')
    out.putalpha(rounded_mask(w, h))
    return out'''

i = s.index('def make_tile(spec, w=TILE_W, h=TILE_H):')
j = s.index('NAMES = {')
s = s[:i] + NEW_MAKE + '\n\n\n' + s[j:]

s = s.replace("EARN = {'name': ('مكتبة الربح', 'من الإنترنت'), 'icon': '$',",
              "EARN = {'name': 'مكتبة الربح من الإنترنت', 'icon': '$',")
s = s.replace("LABEL_TOP = 58          # the tile's label band starts under the icon",
              "LABEL_TOP = 58          # the tile's label band starts under the icon")
s = s.replace("LABEL_SIZE, LABEL_PITCH = 18, 23", "LABEL_SIZE, LABEL_PITCH = 16, 20")
open(p, 'w', encoding='utf-8').write(s)
print('patched')
