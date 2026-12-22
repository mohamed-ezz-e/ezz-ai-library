from PIL import Image
import numpy as np

o = Image.open('fb/_base/cover-official.jpg').convert('RGB')
a = np.asarray(o).astype('int16')
h, w = a.shape[:2]
r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
gold = (r > 140) & (g > 95) & (b < 170) & (r - b > 40)
dark = (r < 90) & (g < 110) & (b < 150) & (b >= r)

# vertical slice through the middle of the left column (avoid icon and text)
for x in (60, 70, 80):
    col = gold[:, x]
    runs = []
    inrun = False
    for y in range(560, 1020):
        if col[y] and not inrun:
            s = y; inrun = True
        if (not col[y]) and inrun:
            runs.append((s, y - 1)); inrun = False
    print('x=%d gold runs 560-1020:' % x, runs)

# horizontal slice through the vertical middle of row 4 to get column edges
for y in (870, 875):
    rowm = gold[y, :]
    runs = []
    inrun = False
    for x in range(0, w):
        if rowm[x] and not inrun:
            s = x; inrun = True
        if (not rowm[x]) and inrun:
            runs.append((s, x - 1)); inrun = False
    print('y=%d gold runs:' % y, [t for t in runs if t[1] - t[0] >= 1])
