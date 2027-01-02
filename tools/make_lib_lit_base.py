#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني قالب بوستر مكتبة الأدب (fb/_base/lib-lit.jpg) من قالب مكتبة الذكاء
الاصطناعي: نفس التصميم، والنص المكتوب على الشريط الذهبي بيتغيّر لاسم المكتبة.

    python3 tools/make_lib_lit_base.py

(٢ يناير ٢٠٢٧) كان مفيش قالب لمكتبة الأدب خالص، فمكتبة كاملة (٧١ موردًا)
مكانتش موجودة في أي إعلان من بوسترات المكتبات.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'fb', '_base', 'lib-ai.jpg')
DST = os.path.join(ROOT, 'fb', '_base', 'lib-lit.jpg')
TEXT = 'مكتبة الأدب والثقافة والإبداع، مجانية بالكامل'
FONT = os.path.join(ROOT, 'fonts', 'NotoSansArabic-Bold.ttf')


def band_box(a):
    """حدود الشريط الذهبي اللي فيه اسم المكتبة."""
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    gold = (r > 170) & (g > 135) & (b < 120)
    rows = np.where(gold[:, 120:960].sum(axis=1) > 400)[0]
    rows = rows[(rows > 420) & (rows < 620)]
    if len(rows) == 0:
        raise SystemExit('مش لاقي الشريط الذهبي')
    top, bot = int(rows.min()), int(rows.max())
    cols = np.where(gold[top:bot, :].sum(axis=0) > (bot - top) * 0.5)[0]
    return int(cols.min()), top, int(cols.max()), bot


def main():
    img = Image.open(SRC).convert('RGB')
    a = np.asarray(img).astype('uint8').copy()
    x0, y0, x1, y1 = band_box(np.asarray(img).astype(int))
    inner = (x0 + 10, y0 + 8, x1 - 10, y1 - 8)
    # تدرّج رأسي من لونين مأخوذين من حواف الشريط نفسه — أحسن من لون واحد
    # ثابت، لأن الشريط الأصلي متدرّج.
    top_c = np.median(a[y0 + 5:y0 + 10, x0 + 12:x1 - 12].reshape(-1, 3), axis=0)
    bot_c = np.median(a[y1 - 10:y1 - 5, x0 + 12:x1 - 12].reshape(-1, 3), axis=0)
    h = inner[3] - inner[1]
    grad = Image.new('RGB', (inner[2] - inner[0], h))
    gd = ImageDraw.Draw(grad)
    for k in range(h):
        t = k / max(1, h - 1)
        gd.line([(0, k), (grad.width, k)],
                fill=tuple(int(top_c[i] * (1 - t) + bot_c[i] * t) for i in range(3)))
    mask = Image.new('L', grad.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, grad.width - 1, h - 1], radius=14, fill=255)
    img.paste(grad, (inner[0], inner[1]), mask)
    d = ImageDraw.Draw(img)
    size = 40
    while size > 18:
        f = ImageFont.truetype(FONT, size)
        bb = d.textbbox((0, 0), TEXT, font=f)
        if bb[2] - bb[0] <= (inner[2] - inner[0]) - 24:
            break
        size -= 1
    bb = d.textbbox((0, 0), TEXT, font=f)
    tx = inner[0] + ((inner[2] - inner[0]) - (bb[2] - bb[0])) // 2 - bb[0]
    ty = inner[1] + ((inner[3] - inner[1]) - (bb[3] - bb[1])) // 2 - bb[1]
    d.text((tx, ty), TEXT, font=f, fill=(20, 30, 55))
    img.save(DST, quality=95)
    print('wrote %s — الشريط %s · مقاس الخط %d' % (DST, (x0, y0, x1, y1), size))


if __name__ == '__main__':
    sys.exit(main())
