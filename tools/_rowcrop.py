from PIL import Image

img = Image.open('/tmp/cover_h.jpg')
for name, (y0, y1) in {'r1': (495, 560), 'r4': (740, 810)}.items():
    c = img.crop((0, y0, img.width, y1))
    c.resize((int(c.width * 2.2), int(c.height * 2.2)), Image.LANCZOS).save('/tmp/%s.png' % name)
print('written')
