NEW = '''def rebuild_grid(img):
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
            icon, alpha = coin_icon(NEW_H - 16, fill[NEW_H // 2])
        else:
            r, p = divmod(idx, 3)
            x0, y0 = SRC_X[p], SRC_Y[r]
            icon, alpha = lift_icon(img, (x0 + ICON_BOX[0], y0 + ICON_BOX[1],
                                          x0 + ICON_BOX[2], y0 + ICON_BOX[3]))
            ih = int(round(NEW_H * 0.62))
            iw = max(1, int(round(icon.width * ih / float(icon.height))))
            icon = icon.resize((iw, ih), Image.LANCZOS)
            alpha = np.asarray(Image.fromarray((alpha * 255).astype('uint8'))
                               .resize((iw, ih), Image.LANCZOS)).astype('float32') / 255.0
        icons[key] = (icon, alpha)

    left_pad = ICON_PAD_X + max(i[0].width for i in icons.values()) + 9
    d = ImageDraw.Draw(Image.new('RGB', (8, 8)))
    avail = NEW_W - left_pad - LABEL_PAD_R
    size = 9
    for s in range(20, 8, -1):
        f = ImageFont.truetype(ARABIC_BOLD, s)
        if all(d.textbbox((0, 0), n, font=f)[2] - d.textbbox((0, 0), n, font=f)[0] <= avail
               for _, n in entries):
            size = s
            break

    for idx, (key, name) in enumerate(entries):
        i, j = idx % COLS, idx // COLS
        ta = np.asarray(tpl).astype('float32').copy()
        ta[3:NEW_H - 3, 4:NEW_W - 4] = fill[3:NEW_H - 3, None, :]
        tile = Image.fromarray(np.clip(ta, 0, 255).astype('uint8'))
        icon, alpha = icons[key]
        im = Image.fromarray((alpha * 255).astype('uint8'))
        tile.paste(icon, (ICON_PAD_X, (NEW_H - icon.height) // 2), im)
        write_name(tile, name, size, left_pad)
        out.paste(tile, (col_x(i), row_y(j)))
    print('grid: template %dx%d, label size %d, label column %d, widest name %dpx'
          % (tpl.width, tpl.height, size, left_pad, avail))
    return out


'''

src = open('tools/cover_official.py', encoding='utf-8').read()
i = src.index('def rebuild_grid(img):')
j = src.index('def build_art():')
src = src[:i] + NEW + src[j:]
open('tools/cover_official.py', 'w', encoding='utf-8').write(src)
print('patched rebuild_grid')
