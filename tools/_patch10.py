s = open('tools/cover_official.py', encoding='utf-8').read()
s = s.replace("iw = max(1, int(round(NEW_W * 0.128)))", "iw = max(1, int(round(NEW_W * 0.142)))")
s = s.replace("icon, alpha = coin_icon(int(round(NEW_W * 0.128)), fill[NEW_H // 2])",
              "icon, alpha = coin_icon(int(round(NEW_W * 0.142)), fill[NEW_H // 2])")

old = """    bb = d.textbbox((0, 0), text, font=f)
    lines = [text] if (bb[2] - bb[0]) <= avail else wrap(text, f, avail, d)
    while len(lines) > 2 and size > 10:
        size -= 1
        f = ImageFont.truetype(ARABIC_BOLD, size)
        lines = wrap(text, f, avail, d)"""
new = """    bb = d.textbbox((0, 0), text, font=f)
    # the design sets every name on one line and lets a long one run to two;
    # a name a hair too wide is set a point smaller rather than wrapped, the
    # way the design's own tiles fit theirs
    while (bb[2] - bb[0]) > avail and size > LABEL_SIZE - 3:
        size -= 1
        f = ImageFont.truetype(ARABIC_BOLD, size)
        bb = d.textbbox((0, 0), text, font=f)
    lines = [text] if (bb[2] - bb[0]) <= avail else wrap(text, f, avail, d)
    while len(lines) > 2 and size > 10:
        size -= 1
        f = ImageFont.truetype(ARABIC_BOLD, size)
        lines = wrap(text, f, avail, d)"""
assert old in s
s = s.replace(old, new)
open('tools/cover_official.py', 'w', encoding='utf-8').write(s)
print('patched label ladder')
