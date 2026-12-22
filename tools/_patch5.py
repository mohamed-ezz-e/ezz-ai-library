NEW = '''NAMES = {
    'islamic': 'مكتبة إسلامية',
    'life': 'مكتبة الخدمات اليومية',
    'laws': 'مكتبة قانونية',
    'opps': 'مكتبة الفرص',
    'ai': 'مكتبة الذكاء الاصطناعي',
    'design': 'مكتبة التصميم والجرافيك',
    'dev': 'مكتبة البرمجة والتكنولوجيا',
    'marketing': 'مكتبة التسويق والأعمال',
    'management': 'مكتبة الإدارة والقيادة',
    'research': 'مكتبة البحث العلمي',
    'education': 'مكتبة التعليم والتدريب',
    'engineering': 'مكتبة الهندسة والعلوم',
    'languages': 'مكتبة اللغات والثقافة',
    'selfdev': 'مكتبة تطوير الذات والمهارات',
    'templates': 'مكتبة القوالب والموارد الجاهزة',
    'earn': 'مكتبة الربح من الإنترنت',
}

LABEL_TOP = 58          # the tile's label band starts under the icon
LABEL_SIZE, LABEL_PITCH = 18, 23


def label_lines(text, f, max_w, d):
    """The name on as few lines as the tile allows, split on word boundaries."""
    bb = d.textbbox((0, 0), text, font=f)
    if (bb[2] - bb[0]) <= max_w:
        return [text]
    lines, cur = [], ''
    for word in text.split():
        t = (cur + ' ' + word).strip()
        bb = d.textbbox((0, 0), t, font=f)
        if (bb[2] - bb[0]) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = word
    lines.append(cur)
    return lines


def relabel_tile(tile, name):
    """Replace the name under a tile's icon, keeping the tile's own colours.

    The band under the icon carries nothing but the fill, so each row of it is
    rebuilt between the tile's own left and right margins: no glyph survives,
    no patch is left, and the tile's colour and icon are untouched.
    """
    a = np.asarray(tile.convert('RGB')).astype('float32')
    h, w = a.shape[:2]
    t = np.linspace(0, 1, w - 8)[:, None]
    for y in range(LABEL_TOP, h - 5):
        left = a[y, 4:14].mean(axis=0)
        right = a[y, w - 14:w - 4].mean(axis=0)
        a[y, 4:w - 4] = left[None, :] * (1 - t) + right[None, :] * t
    img = Image.fromarray(np.clip(a, 0, 255).astype('uint8'))
    d = ImageDraw.Draw(img)
    size = LABEL_SIZE
    f = ImageFont.truetype(ARABIC_BOLD, size)
    lines = label_lines(name, f, w - 22, d)
    while len(lines) > 2 and size > 13:
        size -= 1
        f = ImageFont.truetype(ARABIC_BOLD, size)
        lines = label_lines(name, f, w - 22, d)
    top = 70 if len(lines) == 1 else 66
    for k, line in enumerate(lines):
        bb = d.textbbox((0, 0), line, font=f)
        x = (w - (bb[2] - bb[0])) / 2 - bb[0]
        d.text((x, top + k * LABEL_PITCH - bb[1]), line, font=f, fill=(255, 255, 255))
    return img


def compose(img):
    """Return a copy of `img` with the grid rebuilt as 4x4 including the earn tile."""
    a = np.asarray(img.convert('RGB')).astype('float32')
    H, W = a.shape[:2]
    tiles = []
    for key in ORDER[:15]:
        i = ORDER.index(key) % 5
        j = ORDER.index(key) // 5
        x, y = SRC_COLS[i], SRC_ROWS[j]
        crop = relabel_tile(img.crop((x, y, x + TILE_W, y + TILE_H)), NAMES[key])
        crop = crop.convert('RGBA')
        crop.putalpha(rounded_mask(TILE_W, TILE_H))
        tiles.append(crop)
    tiles.append(make_tile(EARN))
'''

src = open('tools/poster_grid.py', encoding='utf-8').read()
i = src.index('def compose(img):')
j = src.index('    # background of the grid band:')
src = src[:i] + NEW + '\n' + src[j:]
# the sixteenth tile carries the same unified name
src = src.replace("EARN = {'name': ('مكتبة طرق الربح', 'من الإنترنت'), 'icon': '$',",
                  "EARN = {'name': ('مكتبة الربح', 'من الإنترنت'), 'icon': '$',")
open('tools/poster_grid.py', 'w', encoding='utf-8').write(src)
print('patched poster_grid')
