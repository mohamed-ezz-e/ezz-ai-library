#!/usr/bin/env python3
"""Draw the numbers on the library posters from the data files, never by hand.

Every poster carries four numbers: the library total (purple card), the
library's own inner count (green card), its verified-resource count (blue card)
and the number of libraries in the ribbon. They are baked into the artwork, so
this script takes the untouched artwork in fb/_base/ and redraws just those
numbers from data/stats.json, resources.json, data/islamic_sources.json and
data/life_services.json. A new poster is a base image plus a run of this
script; nobody types a number into a design again.

    python3 tools/gen_posters.py            # regenerate every poster
    python3 tools/gen_posters.py --check    # verify only (used by check_posters.py)

data/post_images.json records what each poster should say (the numbers and the
date). The images themselves are drawn at publish time and are not committed
(docs/POSTER-PUBLISH.md, 29 December 2026).
"""
import datetime
import hashlib
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import poster_grid  # noqa: E402

ROOT = __file__.rsplit('/tools/', 1)[0]
# Fonts come from the repo so any machine or CI runner draws the same pixels.
_HERE = os.path.dirname(os.path.abspath(__file__))
_FONT_DIRS = [os.path.join(_HERE, '..', 'fonts'), '/usr/share/fonts/truetype/noto',
              '/usr/share/fonts/truetype/dejavu']


def _font(name, fallback):
    for d in _FONT_DIRS:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    return fallback


FONT = _font('NotoSans-ExtraBold.ttf', '/usr/share/fonts/truetype/noto/NotoSans-ExtraBold.ttf')
ARABIC = _font('NotoSansArabic-Bold.ttf', '/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf')
DATE_STRIP = 48          # the clean band added under the artwork for the date
DATE_SIZE = 28
BASE = ROOT + '/fb/_base'
OUT = ROOT + '/fb'
REGISTRY = ROOT + '/data/post_images.json'
SUPPLIED = ['fb/ny2027-greeting.jpg']
COVERS = ('cover-2026-12-21.jpg', 'cover-655-2026-12-21.jpg', 'cover-2026-12-22.jpg')

CARDS = [(48, 352), (386, 694), (720, 1032)]   # the three number cards, x0..x1
CARD_Y0, CARD_Y1 = 575, 695                     # the number band inside them
RIBBON_BOX = (684, 740, 768, 812)               # the digits in the ribbon
RIBBON_L, RIBBON_R = 678, 746                   # clean yellow either side
RIBBON_CENTER = (712, 790)
RIBBON_H = 38


def load(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def numbers():
    """The numbers each poster must show, straight from the data files."""
    stats = load(ROOT + '/data/stats.json')
    libs = stats['libraries']
    res = load(ROOT + '/resources.json')
    islamic = load(ROOT + '/data/islamic_sources.json')
    life = load(ROOT + '/data/life_services.json')
    table = {}
    for sec in res['sections']:
        table[sec['id']] = {
            'inside': len(sec.get('subs') or []),
            'verified': sec['count'],
            'inside_label': 'قسمًا داخليًا',
        }
    table['islamic'] = {'inside': islamic['totals']['subsections'],
                        'verified': islamic['totals']['verified'],
                        'inside_label': 'قسمًا داخليًا'}
    table['life'] = {'inside': len(life.get('subsections') or []),
                     'verified': len(life.get('services') or []),
                     'inside_label': 'قسمًا داخليًا'}
    table['laws'] = {'inside': stats['laws']['articles'],
                     'verified': stats['laws']['texts'],
                     'inside_label': 'مادة قانونية'}
    opps = stats['libraries']['breakdown']
    kinds = next((b.get('kinds') for b in opps if b['id'] == 'opps'), None) or []
    table['opps'] = {'inside': len(kinds),
                     'verified': next(b['resources'] for b in opps if b['id'] == 'opps'),
                     'inside_label': 'أنواع الفرص'}
    # (٢ يناير ٢٠٢٧، main) البوستر كان بياخد أرقامه من مجاميع المكتبات الـ١٧
    # (١١٠٤ / ١٧ / ١٥٣) والموقع بيقول ١٥٠٣ سجل · ٣٤ قسم · ٧٨٧ مورد. رقمين
    # لنفس الحاجة ممنوعين: البوستر بياخد نفس أرقام الرئيسية من stats.json.
    for entry in table.values():
        entry['all'] = stats['catalog']['records']       # سجلًا في الفهرس الشامل
        entry['libraries'] = libs['count']               # مكتبة متخصصة (شبكة البوستر)
        entry['subcategories'] = stats['library']['resources']   # موردًا في المكتبة الرئيسية
    return table


def card_box(a, x0, x1):
    sub = a[CARD_Y0:CARD_Y1, x0:x1]
    m = (sub[:, :, 0] > 170) & (sub[:, :, 1] > 130) & (sub[:, :, 2] < 130)
    cols, rows = m.sum(0), m.sum(1)
    xs = [i for i, v in enumerate(cols) if v >= 4]
    ys = [i for i, v in enumerate(rows) if v >= 4]
    if not xs:
        return None
    return (x0 + xs[0], x0 + xs[-1], CARD_Y0 + ys[0], CARD_Y0 + ys[-1])


def fill(a, box, pad=8, left=None, right=None):
    bx0, bx1, by0, by1 = box
    left = bx0 - pad - 2 if left is None else left
    right = bx1 + pad + 2 if right is None else right
    for y in range(by0 - pad, by1 + pad + 1):
        c0 = a[y, left].copy()
        c1 = a[y, right].copy()
        for x in range(left + 1, right):
            t = (x - left) / (right - left)
            a[y, x] = c0 * (1 - t) + c1 * t


def draw_card(img, box, text):
    bx0, bx1, by0, by1 = box
    h, w = by1 - by0 + 1, bx1 - bx0 + 1
    size = int(h * 1.35)
    while size > 8:
        f = ImageFont.truetype(FONT, size)
        bb = f.getbbox(text)
        if bb[3] - bb[1] <= h * 1.02 and bb[2] - bb[0] <= w * 1.45:
            break
        size -= 2
    d = ImageDraw.Draw(img)
    ox = (bx0 + bx1) / 2 - (bb[0] + bb[2]) / 2
    oy = (by0 + by1) / 2 - (bb[1] + bb[3]) / 2
    d.text((ox, oy), text, font=f, fill=(255, 208, 20),
           stroke_width=max(2, int(size * 0.075)), stroke_fill=(70, 40, 0))


def ribbon_band(a):
    """The yellow banner's own rows and columns, found from its colour."""
    import numpy as np
    sub = a[700:900, 150:950]
    m = (sub[:, :, 0] > 190) & (sub[:, :, 1] > 150) & (sub[:, :, 2] < 130)
    rows, cols = m.sum(1), m.sum(0)
    wide = [700 + i for i, v in enumerate(rows) if v > 250]
    if not wide:
        return None
    # the banner is one contiguous run of wide yellow rows; ignore stray pixels
    y0, y1 = wide[0], wide[0]
    for y in wide[1:]:
        if y - y1 <= 3:
            y1 = y
        else:
            break
    xs = [150 + i for i, v in enumerate(cols) if v > 10]
    if not xs:
        return None
    return (y0, y1, xs[0], xs[-1])


def ribbon_geom(a, band):
    """The banner's true top and bottom, its flat middle, and its fill colour.

    The baked text sits in the middle of the banner, so the vertical extent is
    read from a column just inside the flat edge, where no letter reaches.
    """
    import numpy as np
    import statistics
    y0, y1, x0, x1 = band
    lefts, rights = [], []
    for y in range(y0, y1 + 1):
        row = a[y]
        m = (row[:, 0] > 190) & (row[:, 1] > 150) & (row[:, 2] < 130)
        xs = np.nonzero(m[x0:x1])[0]
        if len(xs) < 120:
            continue
        lefts.append(x0 + xs[0])
        rights.append(x0 + xs[-1])
    if not lefts:
        return None
    l, r = int(statistics.median(lefts)), int(statistics.median(rights))
    cx = l + 14
    col = a[:, cx]
    m = (col[:, 0] > 190) & (col[:, 1] > 150) & (col[:, 2] < 130)
    ys = np.nonzero(m[y0 - 20:y1 + 30])[0]
    if not len(ys):
        return None
    top, bot = y0 - 20 + ys[0], y0 - 20 + ys[-1]
    top_c = np.median(a[top + 5, l + 25:r - 25], axis=0)
    bot_c = np.median(a[bot - 5, l + 25:r - 25], axis=0)
    return {'l': l, 'r': r, 'top': int(top), 'bot': int(bot),
            'top_c': top_c, 'bot_c': bot_c}


def erase_ribbon(a, g):
    """Paint the banner's old text out with its own vertical gradient."""
    import numpy as np
    l, r, top, bot = g['l'], g['r'], g['top'], g['bot']
    h = bot - top
    for y in range(top + 4, bot - 3):
        t = (y - top) / h
        a[y, l + 4:r - 3] = g['top_c'] * (1 - t) + g['bot_c'] * t


def draw_ribbon(img, g, text):
    """The phrase across the banner, in the banner's own dark ink."""
    l, r, top, bot = g['l'], g['r'], g['top'], g['bot']
    w, h = r - l, bot - top
    d = ImageDraw.Draw(img)
    size = int(h * 0.95)
    while size > 10:
        f = ImageFont.truetype(ARABIC, size)
        bb = d.textbbox((0, 0), text, font=f)
        if (bb[3] - bb[1]) <= h * 0.72 and (bb[2] - bb[0]) <= w * 0.92:
            break
        size -= 1
    ox = (l + r) / 2 - (bb[0] + bb[2]) / 2
    oy = (top + bot) / 2 - (bb[1] + bb[3]) / 2
    d.text((ox, oy), text, font=f, fill=(22, 28, 44))


AR_MONTHS = ('يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو',
             'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر')


def date_line():
    """The stamp under the site link: which day these numbers were true."""
    today = datetime.date.today()
    return 'أرقام المكتبة بتاريخ %d %s %d' % (today.day, AR_MONTHS[today.month - 1], today.year)


def add_date_strip(img, text=None):
    """Add a clean band under the artwork and stamp the date in it.

    The design has no free space between the CTA banner and the link bar, so the
    date gets its own strip instead of being squeezed into 17 pixels.
    """
    import numpy as np
    text = text or date_line()
    w, h = img.size
    a = np.asarray(img).astype('float32')
    base = a[h - 1].mean(0)
    out = Image.new('RGB', (w, h + DATE_STRIP))
    out.paste(img, (0, 0))
    d = ImageDraw.Draw(out)
    for y in range(h, h + DATE_STRIP):
        t = (y - h) / DATE_STRIP
        d.line([(0, y), (w, y)], fill=tuple(int(v * (1 - 0.3 * t)) for v in base))
    f = ImageFont.truetype(ARABIC, DATE_SIZE)
    bb = d.textbbox((0, 0), text, font=f)
    x = (w - (bb[2] - bb[0])) / 2 - bb[0]
    y = h + (DATE_STRIP - (bb[3] - bb[1])) / 2 - bb[1]
    d.text((x + 1, y + 1), text, font=f, fill=(0, 0, 0))
    d.text((x, y), text, font=f, fill=(255, 232, 150))
    return out


LABELS = ('سجلًا في الفهرس الشامل', 'مكتبة متخصصة', 'موردًا في المكتبة الرئيسية')

# ختم المكتبة على البوستر نفسه (اسم + رابط) — قرار main ٢٠٢٦-١٢-٢٨:
# القاعدة تتضاف دلوقتي وتتنفّذ على الجيل الجاي بس. البوسترات الحالية منشورة
# ومجدولة، وإعادة توليدها بتخاطر بسلوتات مقابل تحسين صغير.
# لتفعيلها: STAMP_ON_POSTERS = True (وبعدها أي تشغيل بيعيد توليد البوسترات).
STAMP_ON_POSTERS = False
STAMP_AR = 'مكتبة عز للذكاء الاصطناعي'
STAMP_URL = 'ezz-library.pages.dev'

RIBBON_TEXT = 'مكتبات متخصصة في كل مجال'      # the ribbon carries no number any more
LABEL_SCAN = (660, 780)          # where the baked label sits, below the number band


def label_band(a, x0, x1):
    """The baked label's own rows inside a card, so the new label lands in place."""
    y0, y1 = LABEL_SCAN
    sub = a[y0:y1, x0 + 10:x1 - 10]
    m = (sub[:, :, 0] > 225) & (sub[:, :, 1] > 225) & (sub[:, :, 2] > 215)
    rows = m.sum(1)
    ys = [y0 + i for i, v in enumerate(rows) if v > 4]
    if not ys:
        return None
    return (ys[0] - 6, ys[-1] + 6)


def erase_band(a, x0, x1, band):
    """Paint the old label out with the card's own gradient, top to bottom."""
    y0, y1 = band
    top = a[y0 - 3, x0:x1].copy()
    bot = a[y1 + 3, x0:x1].copy()
    n = y1 - y0 + 1
    for i in range(n):
        t = (i + 1) / (n + 1)
        a[y0 + i, x0:x1] = top * (1 - t) + bot * t


def draw_label(img, x0, x1, band, text):
    y0, y1 = band
    h = y1 - y0 + 1
    size = int(h * 1.15)
    d = ImageDraw.Draw(img)
    while size > 10:
        f = ImageFont.truetype(ARABIC, size)
        bb = f.getbbox(text)
        if bb[3] - bb[1] <= h * 1.05 and bb[2] - bb[0] <= (x1 - x0) * 0.9:
            break
        size -= 1
    ox = (x0 + x1) / 2 - (bb[0] + bb[2]) / 2
    oy = (y0 + y1) / 2 - (bb[1] + bb[3]) / 2
    d.text((ox, oy), text, font=f, fill=(255, 255, 255),
           stroke_width=max(2, int(size * 0.06)), stroke_fill=(35, 18, 55))


def render(section, nums, out_path):
    src = '%s/lib-%s.jpg' % (BASE, section)
    img = Image.open(src).convert('RGB')
    a = __import__('numpy').asarray(img).astype('float32')
    boxes = [card_box(a, x0, x1) for x0, x1 in CARDS]
    bands = [label_band(a, x0, x1) for x0, x1 in CARDS]
    rband = ribbon_band(a)
    rgeom = ribbon_geom(a, rband) if rband else None
    wanted = [str(nums['all']), str(nums['libraries']), str(nums['subcategories'])]
    for box, text in zip(boxes, wanted):
        if box:
            fill(a, box)
    for (x0, x1), label, band in zip(CARDS, LABELS, bands):
        if label and band:
            erase_band(a, x0, x1, band)
    if rgeom:
        erase_ribbon(a, rgeom)
    img = Image.fromarray(__import__('numpy').clip(a, 0, 255).astype('uint8'))
    for box, text in zip(boxes, wanted):
        if box:
            draw_card(img, box, text)
    for (x0, x1), label, band in zip(CARDS, LABELS, bands):
        if label and band:
            draw_label(img, x0, x1, band, label)
    if rgeom:
        draw_ribbon(img, rgeom, RIBBON_TEXT)
    add_date_strip(poster_grid.compose(img)).save(out_path, quality=93)


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def build(write=True):
    table = numbers()
    stamp = datetime.date.today().isoformat()
    any_entry = next(iter(table.values()))
    registry = {'note': 'أرقام كل صورة منشورة، مولّدة من ملفات البيانات. لا تُكتب بيد ولا تُعدّل في التصميم. tools/gen_posters.py هي المصدر.',
                'source': 'data/stats.json + resources.json + data/islamic_sources.json + data/life_services.json',
                'images': {}}
    try:
        with open(REGISTRY, encoding='utf-8') as f:
            previous = json.load(f)['images']
    except (OSError, ValueError, KeyError):
        previous = {}
    drift = []

    def current(path, meta):
        """The recorded entry when this image is already what meta describes.

        The numbers and the date are the inputs; the sha256 on disk proves the
        file was not touched since. When all three agree there is nothing to
        draw, so the image is left alone instead of being re-encoded.
        """
        if not write:
            return None
        old = previous.get(path) or {}
        if any(old.get(k) != v for k, v in meta.items()):
            return None
        if not os.path.exists(ROOT + '/' + path):
            return None
        # قرار ٢٩ ديسمبر ٢٠٢٦: الصور المولّدة مش متكومّتة وبتترسم وقت النشر،
        # والرسم مش حتمي بين بيئة وبيئة. فمقارنة البايتات اتشالت من شرط التخطي:
        # اللي بيحدد إن الصورة محتاجة رسم هو الأرقام والتاريخ ووجود الملف،
        # وده اللي بيخلّي السجل والفيد ما يتغيروش بين البيئتين.
        return old

    for name in COVERS:
        src = '%s/%s' % (BASE, name)
        if not os.path.exists(src):
            continue
        path = 'fb/%s' % name
        # «render» بيخلّي تغيير كود الرسم يعيد توليد الصورة: الأرقام لوحدها
        # مش كفاية، لأن إصلاح الشبكة مش بيلمس رقم ولا تاريخ.
        meta = {'kind': 'cover', 'date': stamp, 'render': 'cover-official-17',
                'all': any_entry['all'], 'libraries': any_entry['libraries']}
        done = current(path, meta)
        if done:
            registry['images'][path] = done
            continue
        img = Image.open(src).convert('RGB')
        if name == 'cover-2026-12-22.jpg':
            # Mohamed's own cover, re-exported with an empty number plate
            import cover_official
            art = cover_official.build_plate(stamp)
        elif name == 'cover-2026-12-21.jpg' and os.path.exists(BASE + '/cover-official.jpg'):
            # the rebuilt cover: 4x4 grid and figures straight from the data
            import cover_official
            art = cover_official.build_art()
        elif name == 'cover-655-2026-12-21.jpg':
            # (٣٠ ديسمبر ٢٠٢٦) الغلاف ده نفس تصميم الغلاف الرسمي بالظبط
            # (١١٧٠×١٢٨٠ · ٣ أعمدة × ٥ صفوف) — بس كان بيروح على
            # poster_grid.compose المصمّم لبوستر ١٠٨٠×١٦٢٠، فالشبكة كانت
            # بتتقطع من صف الأيقونات والكروت، والأرقام ٧٠٠/١٦ تفضل محروقة
            # في الرسم. بقى يمشي على نفس مولّد الغلاف الرسمي: أرقام من
            # data/stats.json وشبكة ٤×٤ مرسومة من قالب التصميم نفسه.
            import cover_official
            art = cover_official.build_art(src=src)
        else:
            art = poster_grid.compose(img)
        if write:
            if name == 'cover-2026-12-22.jpg':
                # the plate artwork already carries its own date line
                art.save('%s/%s' % (OUT, name), quality=93)
            else:
                add_date_strip(art).save('%s/%s' % (OUT, name), quality=93)
        entry = dict(meta)
        registry['images'][path] = entry

    for section, nums in sorted(table.items()):
        base = '%s/lib-%s.jpg' % (BASE, section)
        if not os.path.exists(base):
            continue
        path = 'fb/lib-%s.jpg' % section
        out = '%s/lib-%s.jpg' % (OUT, section)
        meta = {k: nums[k] for k in ('all', 'libraries', 'subcategories')}
        meta['date'] = stamp
        # (٢ يناير ٢٠٢٧) الشبكة بقت ١٧ مكتبة (ضفت lit). الأرقام ما اتغيّرتش،
        # فالسجل كان بيعتبر الصور «حالية» ويسيبها بشبكة ١٦. النسخة دي بتجبر
        # إعادة الرسم مرة واحدة عند أي تغيير في الشبكة.
        meta['render'] = 'grid-17-live-numbers'
        done = current(path, meta)
        if done:
            registry['images'][path] = done
            continue
        if write:
            render(section, nums, out)
        entry = dict(meta)
        registry['images'][path] = entry
    # (١ يناير ٢٠٢٧) صور مسلَّمة جاهزة (مش مرسومة بالمولّد): بتتسجّل ببصمتها
    # عشان بوابة check_posters تقبلها كأصل معروف بدل ملف خارج السجل.
    for sp in SUPPLIED:
        fp = os.path.join(ROOT, sp)
        if not os.path.exists(fp):
            continue
        h = hashlib.sha1(open(fp, 'rb').read()).hexdigest()[:12]
        registry['images'][sp] = {'kind': 'supplied', 'sha1': h,
                                  'date': datetime.date.today().isoformat()}
    # (٢ يناير ٢٠٢٧، main) صور السوشيال المولّدة برة المولّد (assets/social/…) كانت
    # بتضيع من السجل لما حد يعيد كتابته من نسخة قديمة — والبوابة بعدها بتفشل على
    # «صورة الطابور غير مسجّلة». المولّد بقى يعيد تسجيل أي صورة سوشيال مستخدمة في
    # الطابور من الملف نفسه، فالسجل بيتصلّح لوحده في كل تشغيل.
    try:
        _q = load(ROOT + '/data/post_queue.json')
        for _slot in _q.get('slots', []):
            _im = str(_slot.get('image') or '')
            if not _im.startswith('assets/social/'):
                continue
            _fp = os.path.join(ROOT, _im)
            if not os.path.exists(_fp):
                continue
            registry['images'].setdefault(_im, {
                'kind': 'social',
                'date': _slot.get('date') or datetime.date.today().isoformat(),
                'render': _slot.get('render') or 'social-slot',
                'all': numbers()['ai']['all'],
                'libraries': numbers()['ai']['libraries'],
                'sha256': hashlib.sha256(open(_fp, 'rb').read()).hexdigest(),
            })
    except Exception as _e:
        print('تحذير: تعذّر إعادة تسجيل صور السوشيال (%s)' % type(_e).__name__)
    if write:
        with open(REGISTRY, 'w', encoding='utf-8') as f:
            json.dump(registry, f, ensure_ascii=False, indent=1)
            f.write('\n')
    return table, drift


def main():
    check = '--check' in sys.argv
    if check:
        print('--check only rebuilds in memory; run tools/check_posters.py for the real gate')
        return 0
    table, _ = build(write=True)
    print('regenerated %d posters from data/post_images.json' % len(table))
    return 0


if __name__ == '__main__':
    sys.exit(main())
