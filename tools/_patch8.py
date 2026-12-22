s = open('tools/cover_official.py', encoding='utf-8').read()

s = s.replace("icon, alpha = coin_icon(NEW_H - 16, fill[NEW_H // 2])",
              "icon, alpha = coin_icon(int(round(NEW_W * 0.16)), fill[NEW_H // 2])")

old = s[s.index('def write_name(tile, text, size, left_pad):'):s.index('def rebuild_grid(img):')]
new = '''def write_name(tile, text, size, left_pad):
    """The library's name inside the tile at the design's own type size, on two
    lines when one line cannot hold it - the way the design sets a long name.
    The block of lines is centred on the tile by its own ink, so a name with a
    descender sits exactly like one without."""
    d = ImageDraw.Draw(tile)
    avail = tile.width - left_pad - LABEL_PAD_R
    f = ImageFont.truetype(ARABIC_BOLD, size)
    bb = d.textbbox((0, 0), text, font=f)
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


'''
s = s.replace(old, new)
open('tools/cover_official.py', 'w', encoding='utf-8').write(s)
print('patched write_name + coin')
