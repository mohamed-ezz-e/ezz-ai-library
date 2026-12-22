from PIL import Image, ImageDraw, ImageFont
import numpy as np

img = Image.open('fb/_base/cover-official.jpg').convert('RGB')
A = np.asarray(img).astype('float32')
SRC_X = [790, 413, 30]
SRC_Y = [558, 633, 707, 775, 842]
ORDER = ['islamic', 'life', 'laws', 'opps', 'ai', 'design', 'dev', 'marketing', 'management',
         'research', 'education', 'engineering', 'languages', 'selfdev', 'templates']

print('--- the artwork tiles: text bbox and line count ---')
for idx, key in enumerate(ORDER):
    r, p = divmod(idx, 3)
    x, y = SRC_X[p], SRC_Y[r]
    t = A[y:y + 71, x:x + 356]
    # the tile's own fill per row, from its left margin
    fill = t[:, 4:14].mean(1)[:, None, :]
    dist = np.sqrt(((t - fill) ** 2).sum(2))
    m = dist > 70
    # text zone: right of the icon, inside the rim
    m[:, :120] = False
    m[:6, :] = m[-6:, :] = False
    m[:, -8:] = False
    rows = m.sum(1)
    lines, prev, start = [], False, 0
    for i, c in enumerate(rows):
        hit = c > 3
        if hit and not prev:
            start = i
        if (not hit) and prev:
            lines.append((start, i - 1))
        prev = hit
    if prev:
        lines.append((start, len(rows) - 1))
    lines = [l for l in lines if l[1] - l[0] >= 5]
    cols = np.nonzero(m.any(0))[0]
    h = max([l[1] - l[0] + 1 for l in lines]) if lines else 0
    print('%-11s lines=%d %-24s text w=%3d h=%2d' % (
        key, len(lines), str(lines), (cols.max() - cols.min() + 1) if len(cols) else 0, h))

print('--- widths of the new names at candidate sizes (icon 53 wide) ---')
names = ['مكتبة إسلامية', 'مكتبة الخدمات اليومية', 'مكتبة قانونية', 'مكتبة الفرص',
         'مكتبة الذكاء الاصطناعي', 'مكتبة التصميم والجرافيك', 'مكتبة البرمجة والتكنولوجيا',
         'مكتبة التسويق والأعمال', 'مكتبة الإدارة والقيادة', 'مكتبة البحث العلمي',
         'مكتبة التعليم والتدريب', 'مكتبة الهندسة والعلوم', 'مكتبة اللغات والثقافة',
         'مكتبة تطوير الذات والمهارات', 'مكتبة القوالب والموارد الجاهزة', 'مكتبة الربح من الإنترنت']
d = ImageDraw.Draw(Image.new('RGB', (8, 8)))
for s in (18, 19, 20, 21, 22):
    f = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf', s)
    avail = 277 - (4 + 53 + 6) - 8
    over = [n for n in names if (d.textbbox((0, 0), n, font=f)[2] - d.textbbox((0, 0), n, font=f)[0]) > avail]
    print('size %d  avail %d  two-line names: %d %s' % (s, avail, len(over), over))
