NEW_GRID = '''# ---- one clean tile of the design is the template for all sixteen ------
# measured from the artwork: the gold rim of the «مكتبة البحث العلمي» tile,
# which carries no correction of any kind
TPL_SEARCH = (786, 774, 1142, 845)
TPL_LABEL = 'مكتبة البحث العلمي'
ICON_PAD_X = 6
ICON_BOX = (10, 4, 122, 68)     # generous: the icon's own strokes are found
                                # inside it, then trimmed to their bounds
LABEL_PAD_R = 9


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


def write_name(tile, text, size, left_pad):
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


def rebuild_grid(img):
    """Draw all sixteen tiles from one clean tile of Mohamed's own design.

    The template supplies the fill, the gold rim, the gloss and the rounded
    ends at the grid's size. Every tile is that template with only its icon
    and its name written in, so no tile differs from another except in the
    icon and the words.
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
    size = template_label_size(img)
    sizes = []
    for idx, (key, name) in enumerate(TILES + [(EARN_KEY, EARN_NAME)]):
        i, j = idx % COLS, idx // COLS
        ta = np.asarray(tpl).astype('float32').copy()
        ta[3:NEW_H - 3, 4:NEW_W - 4] = fill[3:NEW_H - 3, None, :]
        tile = Image.fromarray(np.clip(ta, 0, 255).astype('uint8'))
        if key == EARN_KEY:
            icon, alpha = coin_icon(NEW_H - 16, fill[NEW_H // 2])
        else:
            r, p = divmod(idx, 3)
            x0 = SRC_X[p]
            y0 = SRC_Y[r]
            icon, alpha = lift_icon(img, (x0 + ICON_BOX[0], y0 + ICON_BOX[1],
                                          x0 + ICON_BOX[2], y0 + ICON_BOX[3]))
            ih = int(round(NEW_H * 0.62))
            iw = int(round(icon.width * ih / float(icon.height)))
            icon = icon.resize((iw, ih), Image.LANCZOS)
            alpha = np.asarray(Image.fromarray((alpha * 255).astype('uint8'))
                               .resize((iw, ih), Image.LANCZOS)).astype('float32') / 255.0
        im = Image.fromarray((alpha * 255).astype('uint8'))
        tile.paste(icon, (ICON_PAD_X, (NEW_H - icon.height) // 2), im)
        sizes.append(write_name(tile, name, size, ICON_PAD_X + icon.width + 9))
        out.paste(tile, (col_x(i), row_y(j)))
    print('grid: template %dx%d, label size %d, sizes %s'
          % (tpl.width, tpl.height, size, sorted(set(sizes))))
    return out


'''

src = open('tools/cover_official.py', encoding='utf-8').read()
i = src.index('def rebuild_grid(img):')
j = src.index('def build_art():')
src = src[:i] + NEW_GRID + src[j:]

# measured tile origins in the artwork (left rim / top rim)
src = src.replace("SRC_X = [790, 400, 15]          # right, middle, left column (RTL reading order)\nSRC_Y0, SRC_PITCH, PILL_H = 569, 66, 62",
                  "SRC_X = [790, 413, 30]          # left gold rim of each column (RTL reading order)\nSRC_Y = [558, 633, 707, 775, 842]   # top gold rim of each of the five rows")
src = src.replace("ICON_BOX = (28, 6, 132, 58)   # the icon inside a source tile\nICON_SCALE = 0.66\n", "")
open('tools/cover_official.py', 'w', encoding='utf-8').write(src)
print('patched')
