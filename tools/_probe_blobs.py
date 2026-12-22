import sys
sys.path.insert(0, 'tools')
import numpy as np
from PIL import Image
import cover_official as co

img = Image.open('fb/_base/cover-official.jpg').convert('RGB')
idx = 13  # selfdev
r, p = divmod(idx, 3)
x0, y0 = co.SRC_X[p], co.SRC_Y[r]
box = (x0 + 0, y0 + 0, x0 + 140, y0 + 71)
crop = img.crop(box).convert('RGB')
a = np.asarray(crop).astype('float32')
bg = co._row_fill(a, 0, a.shape[1], pct=40)[:, None, :]
dist = np.sqrt(((a - bg) ** 2).sum(2))
alpha = np.clip((dist - 16.0) / 46.0, 0, 1)
Image.fromarray((alpha * 255).astype('uint8')).resize((140 * 6, 71 * 6), Image.NEAREST).save('/tmp/alpha_selfdev.png')
crop.resize((140 * 6, 71 * 6), Image.LANCZOS).save('/tmp/crop_selfdev.png')
print('written', crop.size)
