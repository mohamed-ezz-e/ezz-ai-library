NEW = '''def _keep_icon_blobs(alpha, thr=0.25, margin=10):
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


'''

src = open('tools/cover_official.py', encoding='utf-8').read()
i = src.index('def _main_blob(')
j = src.index('def coin_icon(')
src = src[:i] + NEW + src[j:]
src = src.replace('ICON_BOX = (14, 11, 104, 61)', 'ICON_BOX = (14, 11, 120, 61)')
open('tools/cover_official.py', 'w', encoding='utf-8').write(src)
print('patched')
