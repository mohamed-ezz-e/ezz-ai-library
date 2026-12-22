from PIL import Image
import numpy as np

o = Image.open('fb/_base/cover-official.jpg').convert('RGB')
a = np.asarray(o).astype('int16')
h, w = a.shape[:2]
print('orig', w, h)
# gold-ish rim mask
r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
gold = (r > 140) & (g > 95) & (b < 170) & (r - b > 40)
# vertical profile over a wide x window covering the grid (approx 60..1100)
prof = gold[:, 60:1100].sum(1)
rows = []
inrun = False
for y in range(h):
    hit = prof[y] > 400
    if hit and not inrun:
        s = y; inrun = True
    if not hit and inrun:
        rows.append((s, y - 1)); inrun = False
print('wide gold rows:', rows)
# horizontal profile inside one row band to get column edges
def cols(y0, y1):
    p = gold[y0:y1, :].sum(0)
    out = []
    inrun = False
    for x in range(w):
        hit = p[x] > (y1 - y0) * 0.5
        if hit and not inrun:
            s = x; inrun = True
        if not hit and inrun:
            out.append((s, x - 1)); inrun = False
    return out
if rows:
    y0, y1 = rows[0]
    print('cols in row1 band', y0, y1, cols(y0, y1 + 1)[:20])
