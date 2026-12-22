from PIL import Image
import numpy as np

# original artwork
o = Image.open('fb/_base/cover-official.jpg').convert('RGB')
print('orig', o.size)
a = np.asarray(o).astype('int16')
h, w = a.shape[:2]
# find rows where the artwork has the feature bar (light-blue rounded pills with white text)
# instead: print gold rim row profile for the left column band
g = (a[:, :, 0] > 150) & (a[:, :, 1] > 100) & (a[:, :, 2] < 165)
prof = g[:, 30:270].sum(1)
ys = [y for y in range(h) if prof[y] > 150]
# group
groups = []
for y in ys:
    if groups and y - groups[-1][-1] <= 2:
        groups[-1].append(y)
    else:
        groups.append([y])
print('gold rims in orig (x 30..270):', [(gg[0], gg[-1]) for gg in groups][:14])

# mine
m = Image.open('/tmp/cover_h.jpg').convert('RGB')
print('mine', m.size)
b = np.asarray(m).astype('int16')
gm = (b[:, :, 0] > 150) & (b[:, :, 1] > 100) & (b[:, :, 2] < 165)
pm = gm[:, 30:270].sum(1)
ysm = [y for y in range(m.size[1]) if pm[y] > 150]
gr = []
for y in ysm:
    if gr and y - gr[-1][-1] <= 2:
        gr[-1].append(y)
    else:
        gr.append([y])
print('gold rims in mine:', [(gg[0], gg[-1]) for gg in gr][:14])
