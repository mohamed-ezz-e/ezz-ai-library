s = open('tools/cover_official.py', encoding='utf-8').read()

s = s.replace("GRID_X0, GRID_X1 = 15, 1150", "GRID_X0, GRID_X1 = 12, 1158")
s = s.replace("NEW_GAP_X, NEW_GAP_Y = 18, 46", "NEW_GAP_X, NEW_GAP_Y = 12, 8")
s = s.replace("NEW_H = 47", "NEW_H = 75          # the design's own tile height: 6.4% of the image width")
s = s.replace("BAND_TOP = NEW_TOP - 6\nBAND_BOTTOM = 912",
              "BAND_TOP = NEW_TOP - 8\nBAND_BOTTOM = NEW_TOP + ROWS * NEW_H + (ROWS - 1) * NEW_GAP_Y + 8")

# icon and label sizes follow the original tile's own proportions
s = s.replace("            ih = int(round(NEW_H * 0.62))", "            ih = int(round(NEW_H * 0.63))")
s = s.replace("LABEL_SIZE = 13", "LABEL_SIZE = 20")

# uniform label size: the design's own size, never shrinking below it, and a
# name too long for one line is set on two lines like the design's own tiles
old = """    left_pad = ICON_PAD_X + max(i[0].width for i in icons.values()) + 9
    d = ImageDraw.Draw(Image.new('RGB', (8, 8)))
    avail = NEW_W - left_pad - LABEL_PAD_R
    size = 9
    for s in range(20, 8, -1):
        f = ImageFont.truetype(ARABIC_BOLD, s)
        if all(d.textbbox((0, 0), n, font=f)[2] - d.textbbox((0, 0), n, font=f)[0] <= avail
               for _, n in entries):
            size = s
            break
"""
new = """    left_pad = ICON_PAD_X + max(i[0].width for i in icons.values()) + 9
    d = ImageDraw.Draw(Image.new('RGB', (8, 8)))
    avail = NEW_W - left_pad - LABEL_PAD_R
    size = LABEL_SIZE
"""
assert old in s
s = s.replace(old, new)

# write_name: keep the design's size, wrap a long name onto two lines
old2 = '''def write_name(tile, text, size, left_pad):
    d = ImageDraw.Draw(tile)
    avail = tile.width - left_pad - LABEL_PAD_R
    f = ImageFont.truetype(ARABIC_BOLD, size)
    bb = d.textbbox((0, 0), text, font=f)
    while (bb[2] - bb[0]) > avail and size > 8:
        size -= 1
        f = ImageFont.truetype(ARABIC_BOLD, size)
        bb = d.textbbox((0, 0), text, font=f)
    x = tile.width - LABEL_PAD_R - (bb[2] - bb[0]) - bb[0]
    y = (tile.height - (bb[3] - bb[1])) / 2.0 - bb[1]
    d.text((x, y), text, font=f, fill=(255, 255, 255))
    return size
'''
new2 = '''def write_name(tile, text, size, left_pad):
    """The library's name inside the tile at the design's own type size, on two
    lines when one line cannot hold it - the way the design sets a long name."""
    d = ImageDraw.Draw(tile)
    avail = tile.width - left_pad - LABEL_PAD_R
    f = ImageFont.truetype(ARABIC_BOLD, size)
    bb = d.textbbox((0, 0), text, font=f)
    if (bb[2] - bb[0]) <= avail:
        x = tile.width - LABEL_PAD_R - (bb[2] - bb[0]) - bb[0]
        y = (tile.height - (bb[3] - bb[1])) / 2.0 - bb[1]
        d.text((x, y), text, font=f, fill=(255, 255, 255))
        return size
    lines = wrap(text, f, avail, d)
    while len(lines) > 2 and size > 10:
        size -= 1
        f = ImageFont.truetype(ARABIC_BOLD, size)
        lines = wrap(text, f, avail, d)
    boxes = [d.textbbox((0, 0), l, font=f) for l in lines]
    hs = [b[3] - b[1] for b in boxes]
    gap = 2
    total = sum(hs) + gap * (len(lines) - 1)
    y = (tile.height - total) / 2.0
    for line, b, h in zip(lines, boxes, hs):
        x = tile.width - LABEL_PAD_R - (b[2] - b[0]) - b[0]
        d.text((x, y - b[1]), line, font=f, fill=(255, 255, 255))
        y += h + gap
    return size
'''
assert old2 in s
s = s.replace(old2, new2)
open('tools/cover_official.py', 'w', encoding='utf-8').write(s)
print('patched geometry')
