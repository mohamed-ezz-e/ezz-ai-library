import sys
sys.path.insert(0, 'tools')
from cover_official import build_art
from PIL import Image

img = build_art()
img.save('/tmp/cover_h.jpg', quality=92)
print('cover', img.size)
# band crops at 2x for the eye
band = img.crop((0, 400, img.width, img.height))
for k in range(2):
    y0 = 400 + k * (band.height // 2)
    c = img.crop((0, y0, img.width, min(img.height, y0 + band.height // 2)))
    c.resize((c.width * 2, c.height * 2), Image.LANCZOS).save('/tmp/cz%d.png' % k)
print('crops written')
