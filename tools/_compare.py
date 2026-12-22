from PIL import Image

art = Image.open('fb/_base/cover-official.jpg').convert('RGB')
mine = Image.open('/tmp/cover_h.jpg').convert('RGB')

# the artwork's own tile band, scaled to the same width as the rebuilt cover
a_band = art.crop((0, 548, 1170, 915))
a_band = a_band.resize((1080, int(a_band.height * 1080 / 1170)), Image.LANCZOS)

# the rebuilt band in the cover
m_band = mine.crop((0, 500, 1080, 835))

W = 1080
H = a_band.height + m_band.height + 30
out = Image.new('RGB', (W, H), (0, 0, 0))
out.paste(a_band, (0, 0))
out.paste(m_band, (0, a_band.height + 30))
out.save('/tmp/compare_bands.jpg', quality=92)
print('art band', a_band.size, 'mine', m_band.size, 'out', out.size)
