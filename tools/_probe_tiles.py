from PIL import Image, ImageDraw, ImageFont
import numpy as np

img = Image.open('fb/_base/cover-official.jpg').convert('RGB')
tpl = img.crop((786, 774, 1142, 845))
a = np.asarray(tpl).astype('int16')
# text zone: right 2/3 of the tile
sub = a[:, 140:]
white = (sub[:, :, 0] > 190) & (sub[:, :, 1] > 190) & (sub[:, :, 2] > 185)
ys, xs = np.nonzero(white)
print('artwork label bbox y %d..%d (h=%d)  x %d..%d (w=%d) in tile of %dx%d'
      % (ys.min(), ys.max(), ys.max() - ys.min() + 1,
         xs.min() + 140, xs.max() + 140, xs.max() - xs.min() + 1,
         tpl.width, tpl.height))
target = (ys.max() - ys.min() + 1) * 47.0 / tpl.height
print('target height at grid size: %.1f' % target)

d = ImageDraw.Draw(Image.new('RGB', (8, 8)))
names = ['مكتبة البحث العلمي', 'مكتبة تطوير الذات والمهارات',
         'مكتبة القوالب والموارد الجاهزة', 'مكتبة الخدمات اليومية',
         'مكتبة الربح من الإنترنت']
for s in range(10, 19):
    f = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf', s)
    b = d.textbbox((0, 0), 'مكتبة البحث العلمي', font=f)
    print('size %d  tpl h=%d  w=%d' % (s, b[3] - b[1], b[2] - b[0]))
print('widths at size 14:')
f = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf', 14)
for n in names:
    b = d.textbbox((0, 0), n, font=f)
    print('   %-34s %d' % (n, b[2] - b[0]))
