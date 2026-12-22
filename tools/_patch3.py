NEW = '''def _main_blob(alpha, thr=0.25):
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


'''

src = open('tools/cover_official.py', encoding='utf-8').read()
i = src.index('def lift_icon(img, box):')
j = src.index('def coin_icon(')
src = src[:i] + NEW + src[j:]
src = src.replace('ICON_BOX = (14, 11, 116, 61)', 'ICON_BOX = (14, 11, 104, 61)')
open('tools/cover_official.py', 'w', encoding='utf-8').write(src)
print('patched lift_icon')
