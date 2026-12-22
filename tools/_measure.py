from PIL import Image
import numpy as np

im = Image.open('fb/cover-2026-12-21.jpg').convert('RGB')
a = np.asarray(im).astype('int16')
w, h = im.size
g = (a[:, :, 0] > 150) & (a[:, :, 1] > 100) & (a[:, :, 2] < 165)
prof = g[:, 40:240].sum(1)
lines = []
prev = False
for y, c in enumerate(prof):
    hit = c > 60
    if hit and not prev:
        start = y
    if (not hit) and prev:
        lines.append((start, y - 1))
    prev = hit
print('image', im.size)
print('horizontal gold lines (first 12):', lines[:12])
if len(lines) >= 2:
    print('tile height = %d px, ratio of width = %.4f' % (lines[1][1] - lines[0][0] + 1,
                                                          (lines[1][1] - lines[0][0] + 1) / w))
