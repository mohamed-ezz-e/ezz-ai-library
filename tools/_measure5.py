from PIL import Image
import numpy as np

o = Image.open('fb/_base/cover-official.jpg').convert('RGB')
a = np.asarray(o).astype('int16')
h, w = a.shape[:2]
r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
# dark navy pill interior: low red, blue dominant, not too bright
navy = (r < 80) & (g < 105) & (b < 160)
prof = navy[:, 100:380].sum(1)   # left column only
frac = prof / 280.0
runs = []
inrun = False
for y in range(560, 1020):
    hit = frac[y] > 0.55
    if hit and not inrun:
        s = y; inrun = True
    if (not hit) and inrun:
        runs.append((s, y - 1, y - s)); inrun = False
if inrun:
    runs.append((s, 1019, 1020 - s))
print('navy runs (left column, y560-1020):')
for t in runs:
    print('  ', t)

# column extents: navy profile across x for one row band
if runs:
    y0, y1 = runs[0][0], runs[0][1]
    p2 = navy[y0:y1, :].sum(0)
    f2 = p2 / float(y1 - y0)
    cr = []
    inrun = False
    for x in range(w):
        hit = f2[x] > 0.5
        if hit and not inrun:
            s = x; inrun = True
        if (not hit) and inrun:
            cr.append((s, x - 1, x - s)); inrun = False
    if inrun:
        cr.append((s, w - 1, w - s))
    print('navy column runs in row band %d-%d:' % (y0, y1), [t for t in cr if t[2] > 40])
