#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""أصل تيك توك لكل سلوت: فيديو رأسي ١٠٨٠×١٩٢٠ + كابشن، وحقلين في الطابور.

  python3 tools/gen_tiktok.py --write                  # يولّد الناقص ويكتب الحقول
  python3 tools/gen_tiktok.py --check                  # بوابة: سلوت في النافذة بلا أصل = فشل
  python3 tools/gen_tiktok.py --write --days 4         # نافذة أوسع
  python3 tools/gen_tiktok.py --guid G --write --force # سلوت واحد
  python3 tools/gen_tiktok.py --selftest

ليه فيديو مش صورة: تيك توك منصة فيديو، وصورة ثابتة مرفوعة كفيديو بتبان
مُعاد استخدامها. الشكل: البوستر المعتمد نفسه (بنفس أرقامه اللي اتولدت من
canonical.json) على خلفية مموّهة منه، بحركة زووم هادية، وشريط عنوان فوقه.

مفيش رقم ولا جملة جديدة من هنا:
  - الأرقام كلها جوه البوستر، ومحدش بيرسمها في السكربت ده.
  - الكابشن مقصوص من description المعتمد (أول فقرة + الروابط + الهاشتاجات).

الحقول اللي بتتكتب في السلوت (ثابتة، Publisher بيقراها من اللايف):
  tiktok_video   مسار الفيديو داخل الريبو
  tiktok_caption مسار الكابشن داخل الريبو
  tiktok_state   pending → بينشرها الناشر ويكتب published
"""
import datetime
import json
import os
import re
import subprocess
import sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUEUE = os.path.join(ROOT, 'data/post_queue.json')
OUTDIR = 'media/tiktok'          # مسار نسبي للريبو، بيتخدم من الدومين زي أي ملف
# (١ يناير ٢٠٢٧، main) فيديو صامت ضعف حقيقي: الناشر أكّد إن مفيش إضافة صوت
# بضغطتين على تيك توك ويب، فالصامت بيفضل صامت. البيديو الموسيقي بيتحط هنا مرة
# واحدة (مع ترخيصه) والبايپلاين بيمزجه تلقائيًا تحت كل كارت — من غير ما حد
# يفتكره كل يوم.
BED = 'media/audio/bed.mp3'
# مستوى البيديو: الكارت مفيهوش كلام، فالموسيقى هي الصوت الوحيد — مش خلفية تحت
# فويس. 0.16 كانت بتطلع -39dB متوسط (مش مسموع)، 0.45 بتطلع حوالي -28dB.
BED_VOLUME = 0.7
TZ = datetime.timezone(datetime.timedelta(hours=2))   # القاهرة

W, H = 1080, 1920                 # ٩:١٦
FPS = 30
SECONDS = 7.0
BOX_W, BOX_H = 870, 1400          # أقصى مساحة للبوستر
CHIP_Y, CHIP_H = 92, 112          # شريط العنوان فوق
POSTER_TOP = 232                  # تحت الشريط
# مناطق واجهة تيك توك: تحت ~٢٦٠ بكسل (الكابشن والأزرار) ويمين ~١٥٠ (أزرار التفاعل).
# البوستر مابيدخلش فيها: أقصى ارتفاع ليه ٢٣٢+١٤٠٠ = ١٦٣٢، والباقي تحت فاضي.
SAFE_BOTTOM = 260

NAVY = (12, 24, 46)
GOLD = (200, 164, 92)
GOLD_LIGHT = (232, 206, 148)
WHITE = (240, 243, 250)

ARABIC_RANGE = re.compile(r'[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]')


def f_ar(size):
    return ImageFont.truetype(os.path.join(ROOT, 'fonts', 'NotoSansArabic-Bold.ttf'), size)


def f_lat(size):
    return ImageFont.truetype(os.path.join(ROOT, 'fonts', 'NotoSans-Bold.ttf'), size)


def _runs(text):
    """يقسّم النص عربي/لاتيني — نفس منطق gen_section_card: خط عربي مالوش جليف لاتيني."""
    out, cur, kind = [], '', None
    for ch in text:
        k = 'ar' if ARABIC_RANGE.match(ch) else ('sp' if ch == ' ' else 'lat')
        if k != kind and cur:
            out.append((kind, cur))
            cur = ''
        kind = k
        cur += ch
    if cur:
        out.append((kind, cur))
    return out


def _run(text, kind, size):
    f = f_ar(size) if kind == 'ar' else f_lat(size)
    return f


def _run_w(d, text, kind, size):
    f = _run(text, kind, size)
    kw = {'direction': 'rtl', 'language': 'ar'} if kind == 'ar' else {}
    return d.textbbox((0, 0), text, font=f, **kw)[2]


def measure(d, text, size):
    return sum(_run_w(d, chunk, kind, size) for kind, chunk in _runs(text))


def draw_mixed(d, x_right, y, text, size, fill):
    """يرسم نص مختلط من اليمين للشمال، كل مقطع بخطه."""
    x = x_right
    for kind, chunk in _runs(text):
        w = _run_w(d, chunk, kind, size)
        f = _run(chunk, kind, size)
        kw = {'direction': 'rtl', 'language': 'ar'} if kind == 'ar' else {}
        x -= w
        d.text((x, y), chunk, font=f, fill=fill, **kw)


def fit_size(d, text, max_w, start=64, floor=30):
    size = start
    while size > floor and measure(d, text, size) > max_w:
        size -= 2
    return size


# ---------------------------------------------------------------- الكابشن

URL_RE = re.compile(r'https?://[^\s)»"،]+')
TAG_RE = re.compile(r'#[^\s#]+')


def caption_for(slot):
    """كابشن تيك توك = مقصوص من description المعتمد. مفيش جملة جديدة.

    أول فقرة مش رابط ومفهاش هاشتاج (الخطّاف) + أول رابطين + الهاشتاجات.
    لو الوصف مفيهوش رابط، بناخد link بتاع السلوت — القاعدة: كل منشور بلينك
    لصفحة محددة، مفيش منشور بلا لينك.
    """
    desc = (slot.get('description') or '').replace('\r', '')
    paras = [p.strip() for p in re.split(r'\n\s*\n', desc) if p.strip()]
    # الخطّاف: أول فقرة بتذكر اسم المكتبة نفسها (السلوتات الطويلة بتبدأ بسطر
    # البراند العام «مش مجرد مكتبة إلكترونية…» وده مش بيقول حاجة عن المكتبة
    # اللي المنشور عنها). لو مفيش، أول فقرة عادية.
    title_words = ' '.join((slot.get('title') or '').split()[:3])
    hook = ''
    if title_words:
        for p in paras:
            if URL_RE.match(p) or TAG_RE.search(p):
                continue
            if title_words in p:
                hook = p
                break
    if not hook:
        for p in paras:
            if URL_RE.match(p) or TAG_RE.search(p):
                continue
            hook = p
            break
    # فقرة بتنتهي بنقطتين («اكتشف ماذا يوجد داخل…:») ناقصة لوحدها — بنضمّ اللي بعدها.
    if hook.endswith(':') and hook in paras:
        i = paras.index(hook)
        if i + 1 < len(paras) and not URL_RE.match(paras[i + 1]):
            hook = hook + '\n' + paras[i + 1]
    links = []
    for u in URL_RE.findall(desc):
        u = u.rstrip('.,،')
        if u not in links:
            links.append(u)
    # لينك المكتبة الأول (الصفحة اللي المنشور بيدعو لها)، وبعده لينك المصدر.
    # روابط القنوات التانية (تليجرام/فيسبوك) مابتتحطش: مش دعوة، دي تعريف بالنفس.
    lib = [u for u in links if 'ezz-library.pages.dev' in u][:1]
    ext = [u for u in links if u not in lib and 't.me/' not in u and 'facebook.com' not in u][:1]
    links = lib + ext
    if not links and slot.get('link'):
        links = [slot['link']]
    tags = []
    for t in TAG_RE.findall(desc):
        if t not in tags:
            tags.append(t)
    hook = '\n'.join(no_numbers(l) for l in hook.split('\n')) if hook else hook
    out = [hook] if hook else []
    if links:
        out.append('\n'.join(links[:2]))
    if tags:
        out.append(' '.join(tags[:6]))
    return '\n\n'.join(out).strip()


# ---------------------------------------------------------------- التصميم

KEEP = re.compile(r"[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF"
                  r"A-Za-z0-9\u0660-\u0669\u06F0-\u06F9\s.,:!?؟،·\-–—()\[\]/'\"«»%+]")


def plain(text):
    """يشيل الإيموجي والرموز اللي الخط مابيرسمهاش (بتطلع مربع فاضي)."""
    return ' '.join(''.join(ch for ch in (text or '') if KEEP.match(ch)).split())


def wrap(d, text, size, max_w, max_lines=3):
    """يقسّم النص لأسطر بعرض أقصى، من غير ما يقطع كلمة."""
    words = text.split()
    lines, cur = [], ''
    for w in words:
        trial = (cur + ' ' + w).strip()
        if measure(d, trial, size) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
            if len(lines) == max_lines:
                break
    if cur and len(lines) < max_lines:
        lines.append(cur)
    return lines


def _poster_box(im):
    """مقاس البوستر جوه الإطار: الطولاني بيتاخد بعرض الإطار كله، والعريض بيتوسّط."""
    full_w = W
    h_full = int(im.height * full_w / im.width + 0.5)
    return full_w, h_full


def _bg(canvas, poster_path):
    """خلفية: تدرّج كحلي + البوستر مموّه ومغمّق جدًا (نسيج لوني مش محتوى مقروء).

    (١ يناير ٢٠٢٧، main) البوستر نفسه مينفعش يبقى متن الفيديو: جواه أرقام
    بتتغيّر (١١٠٥ مورد · ١٧ مكتبة · ١٥٣ تصنيف)، والفيديو بيفضل على المنصة
    شهور بعد ما الرقم يبقى غلط، ومفيش طريقة تصحّحه بعد النشر. التاريخ اللي تحت
    البوستر مايصلّحش حاجة، لأن المشاهد بيقرا الرقم مش التاريخ.
    """
    im = Image.open(poster_path).convert('RGB')
    sw, sh = max(1, W // 10), max(1, H // 10)
    k = max(sw / im.width, sh / im.height)
    bg = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)
    bg = bg.crop(((bg.width - sw) // 2, (bg.height - sh) // 2,
                  (bg.width - sw) // 2 + sw, (bg.height - sh) // 2 + sh))
    bg = bg.filter(ImageFilter.GaussianBlur(8)).resize((W, H), Image.BICUBIC)
    bg = ImageEnhance.Brightness(bg).enhance(0.30)
    bg = ImageEnhance.Color(bg).enhance(0.75)
    canvas.paste(bg, (0, 0))
    # تدرّج كحلي فوقه: الفيديو يبان من هوية المكتبة مش من صورة البوستر.
    grad = Image.new('L', (1, H))
    for y in range(H):
        t = y / (H - 1)
        grad.putpixel((0, y), int(150 - 90 * t))
    mask = grad.resize((W, H))
    navy = Image.new('RGB', (W, H), NAVY)
    canvas.paste(Image.composite(navy, canvas, mask), (0, 0))


DIGITS = re.compile(r'[0-9\u0660-\u0669\u06F0-\u06F9]')


def no_numbers(line):
    """(١ يناير ٢٠٢٧، main) الفيديو بيفضل على المنصة شهور، فأي رقم فيه بيبقى غلط
    ومفيش طريقة تصحّحه. القاعدة الميكانيكية: لو الجزء اللي قبل النقطتين فيه رقم،
    ناخد اللي بعده (المحتوى نفسه)؛ ولو الرقم في سطر مالوش نقطتين، السطر يتشال.
    """
    if not DIGITS.search(line):
        return line
    if ':' in line:
        head, tail = line.split(':', 1)
        if DIGITS.search(head) and not DIGITS.search(tail):
            return tail.strip()
        if DIGITS.search(head):
            return ''
        return line
    return ''


def body_for(slot):
    """نص الفيديو من وصف السلوت المعتمد — مفيش جملة من عندي.

    فقرة المكتبة نفسها (اللي فيها اسم المكتبة)، ولو بتنتهي بنقطتين نضمّ اللي
    بعدها لأنها مكمّلة لها. ولو المجموع قصير (سلوت فرصة/أداة عنوانه سطر واحد)
    نضمّ الفقرة اللي بعده. مابنضمّش أكتر من كده: القوائم بعدها بتكرر اللي فوقها
    والنسخ المتكرر بيقرا كأنه خطأ.
    """
    desc = (slot.get('description') or '').replace('\r', '')
    paras = [p.strip() for p in re.split(r'\n\s*\n', desc) if p.strip()]
    clean = [p for p in paras if not URL_RE.match(p) and not TAG_RE.search(p)]
    title_words = ' '.join((slot.get('title') or '').split()[:3])
    i = 0
    for j, p in enumerate(clean):
        if title_words and title_words in p:
            i = j
            break
    out = [plain(clean[i])] if clean else []
    if out and out[0].rstrip().endswith(':') and i + 1 < len(clean):
        out.append(plain(clean[i + 1]))
    if len(' '.join(out)) < 120 and i + len(out) < len(clean):
        nxt = plain(clean[i + len(out)])
        if nxt not in ' '.join(out):
            out.append(nxt)
    out = [no_numbers(x) for x in out]
    return '\n'.join(x for x in out if x.strip())


def compose(poster_path, title, out_png, hook=''):
    """إطار ١٠٨٠×١٩٢٠: شعار المكتبة + عنوان السلوت + سطر المحتوى + الموقع.

    كل حاجة مقروءة بتيجي من نص معتمد (title ووصف السلوت) — مفيش رقم متحرك
    مرسوم في الفيديو، ومفيش لوحة فاضية.
    """
    canvas = Image.new('RGB', (W, H), NAVY)
    _bg(canvas, poster_path)
    d = ImageDraw.Draw(canvas, 'RGBA')
    info = {'layout': 'card'}

    # هالة ذهبية خفيفة ورا الشعار
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for i, r in enumerate(range(360, 60, -30)):
        a = int(7 + i * 1.5)
        gd.ellipse([W // 2 - r, 330 - r, W // 2 + r, 330 + r], fill=(200, 164, 92, a))
    canvas.paste(Image.alpha_composite(canvas.convert('RGBA'), glow).convert('RGB'), (0, 0))
    d = ImageDraw.Draw(canvas, 'RGBA')

    logo_p = os.path.join(ROOT, 'logo-512.png')
    y = 210
    if os.path.exists(logo_p):
        logo = Image.open(logo_p).convert('RGBA')
        ls = 150
        logo = logo.resize((ls, ls), Image.LANCZOS)
        canvas.paste(logo, ((W - ls) // 2, y), logo)
        y += ls + 70

    t = plain(title)
    body = plain(hook)
    t_size = fit_size(d, t, W - 160, start=76, floor=44) if t else 0
    t_lines = wrap(d, t, t_size, W - 160, max_lines=2) if t else []
    b_size = 46
    b_lines = wrap(d, body, b_size, W - 180, max_lines=9) if body else []
    while b_lines and len(b_lines) * int(b_size * 1.5) > 760 and b_size > 36:
        b_size -= 2
        b_lines = wrap(d, body, b_size, W - 180, max_lines=9)

    block = (len(t_lines) * int(t_size * 1.42) if t_lines else 0) + 74 + \
            (len(b_lines) * int(b_size * 1.5) if b_lines else 0)
    area_top, area_bottom = y + 40, H - SAFE_BOTTOM - 60
    ty = area_top + max(0, (area_bottom - area_top - block) // 2)

    for ln in t_lines:
        w = measure(d, ln, t_size)
        draw_mixed(d, (W + w) / 2, ty, ln, t_size, GOLD_LIGHT)
        ty += int(t_size * 1.42)
    if t_lines:
        d.rectangle([W // 2 - 70, ty + 24, W // 2 + 70, ty + 28], fill=GOLD)
        ty += 74
    for ln in b_lines:
        w = measure(d, ln, b_size)
        draw_mixed(d, (W + w) / 2, ty, ln, b_size, WHITE)
        ty += int(b_size * 1.5)
    info['hook_lines'] = len(b_lines)
    info['text_top'] = area_top

    # التذييل: اسم المكتبة والموقع — ثابتين مهما اتغيّرت الأرقام.
    fy = H - SAFE_BOTTOM + 30
    for text, size, fill in (('مكتبة عز للذكاء الاصطناعي', 40, GOLD),
                             ('ezz-library.pages.dev', 46, WHITE)):
        w = measure(d, text, size)
        draw_mixed(d, (W + w) / 2, fy, text, size, fill)
        fy += int(size * 1.6)
    info['text_bottom'] = fy
    canvas.save(out_png)
    return info


def has_audio(path):
    try:
        out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a',
                              '-show_entries', 'stream=codec_type', '-of', 'csv=p=0', path],
                             capture_output=True, text=True, check=False)
        return 'audio' in out.stdout
    except OSError:
        return False


def render(base_png, out_mp4):
    """زووم هادي ٥٪ على ٧ ثواني + دخول ناعم + بيديو موسيقي لو موجود."""
    frames = int(FPS * SECONDS)
    vf = (
        "zoompan=z='1+0.05*on/{last}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
        ":d={frames}:s={w}x{h}:fps={fps},fade=t=in:st=0:d=0.35,format=yuv420p"
    ).format(last=max(1, frames - 1), frames=frames, w=W, h=H, fps=FPS)
    base = ['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', base_png]
    enc = ['-frames:v', str(frames), '-r', str(FPS), '-c:v', 'libx264',
           '-profile:v', 'high', '-preset', 'medium', '-crf', '29',
           '-tune', 'stillimage', '-g', '60', '-movflags', '+faststart']
    bed = os.path.join(ROOT, BED)
    if os.path.exists(bed):
        af = ("[1:a]atrim=0:{sec},volume={vol},afade=t=in:st=0:d=0.6,"
              "afade=t=out:st={fo:.2f}:d=0.8[a]").format(sec=SECONDS, fo=SECONDS - 0.8,
                                                         vol=BED_VOLUME)
        cmd = base + ['-stream_loop', '-1', '-i', bed,
                      '-filter_complex', vf + '[v];' + af,
                      '-map', '[v]', '-map', '[a]', '-t', str(SECONDS),
                      '-c:a', 'aac', '-b:a', '96k', '-ar', '44100'] + enc + [out_mp4]
    else:
        cmd = base + ['-vf', vf, '-an'] + enc + [out_mp4]
    subprocess.run(cmd, check=True)
    return {'audio': os.path.exists(bed)}


# ---------------------------------------------------------------- الطابور

def load_queue(path=QUEUE):
    with open(path, encoding='utf-8') as fh:
        return json.load(fh)


def save_queue(q, path=QUEUE):
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(q, fh, ensure_ascii=False, indent=1)
        fh.write('\n')


def slot_time(slot):
    return datetime.datetime.fromisoformat(slot['slot'])


def in_window(slot, now, days):
    """(١ يناير ٢٠٢٧) النهاية بقت آخر اليوم مش نفس الساعة.

    كانت `now + days`: تشغيل الساعة ٨ الصبح بيغطي لحد ٨ الصبح بعد يومين،
    فسلوتات اليوم التالت (١١:٠٠ · ١٢:٠٠ · ١٦:٠٠ · ٢٠:٠٠) كانت **برّه**
    النافذة وهي لسه جاية — والبوابة كانت بتطلبها. النتيجة: يوم كامل بلا أصول
    (٣ يناير: ٠/٤) والبوابة تفشل كل تشغيل. دلوقتي بتغطي اليوم + يومين كاملين.
    """
    if slot.get('state') in ('cancelled', 'superseded'):
        return False
    t = slot_time(slot)
    end = datetime.datetime.combine((now + datetime.timedelta(days=days)).date(),
                                    datetime.time(23, 59, 59), tzinfo=now.tzinfo)
    return (now - datetime.timedelta(hours=2)) <= t <= end


def publishable(slot, queue):
    """هل السلوت ده هيتنشر على قناة فيديو أصلاً؟

    (١ يناير ٢٠٢٧، main) البوابة كانت بتطلب أصل لكل سلوت في النافذة، بينما
    النشر متدرّج: `tiktok.publish_slots` (١٢:٠٠ و٢٠:٠٠) لحد `ramp_until`،
    وبعدها كل السلوتات. الطلب أوسع من الوعد مرتين = فشل بلا سبب.
    """
    cfg = queue.get('tiktok') or {}
    slots = cfg.get('publish_slots') or []
    if not slots:
        return True
    t = slot_time(slot)
    ramp = cfg.get('ramp_until')
    if ramp:
        try:
            if t.date() >= datetime.date.fromisoformat(ramp):
                return True
        except (ValueError, TypeError):
            pass
    return t.strftime('%H:%M') in slots


def asset_paths(guid):
    return ('%s/%s.mp4' % (OUTDIR, guid), '%s/%s.caption.txt' % (OUTDIR, guid))


def build_one(slot, force=False, dry=False):
    guid = slot['guid']
    video, caption = asset_paths(guid)
    vabs, cabs = os.path.join(ROOT, video), os.path.join(ROOT, caption)
    if os.path.exists(vabs) and not force:
        bed = os.path.join(ROOT, BED)
        if os.path.exists(bed) and not has_audio(vabs):
            pass          # الفيديو اتولد قبل البيديو: يتعاد بصوت
        else:
            return {'guid': guid, 'skipped': 'exists'}
    poster = slot.get('tiktok_image') or slot.get('image')
    if not poster:
        return {'guid': guid, 'error': 'مفيش صورة للسلوت'}
    pabs = os.path.join(ROOT, poster)
    if not os.path.exists(pabs):
        return {'guid': guid, 'error': 'الصورة مش موجودة: %s' % poster}
    if dry:
        return {'guid': guid, 'would_build': poster}
    os.makedirs(os.path.dirname(vabs), exist_ok=True)
    base = os.path.join('/tmp', 'tiktok-%s.png' % guid)
    box = compose(pabs, slot.get('title'), base, hook=body_for(slot))
    render(base, vabs)
    with open(cabs, 'w', encoding='utf-8') as fh:
        fh.write(caption_for(slot) + '\n')
    return {'guid': guid, 'video': video, 'caption': caption,
            'bytes': os.path.getsize(vabs), 'box': box}


def write_fields(slot, res):
    slot['tiktok_video'] = res['video']
    slot['tiktok_caption'] = res['caption']
    if not slot.get('tiktok_state'):
        slot['tiktok_state'] = 'pending'
    # يوتيوب شورتس بنفس الماستر العمودي: نفس الملف، مفيش نسخة تانية تتفرّع
    # وتختلف. الحقول بتتكتب دلوقتي والنشر مستني (قناة المكتبة موجودة، بس
    # الرفع بيتسلسل على جلسة متصفح واحدة).
    slot['youtube_video'] = res['video']
    slot['youtube_title'] = slot.get('title') or ''
    slot['youtube_description'] = (slot.get('description') or '').strip()
    if not slot.get('youtube_state'):
        slot['youtube_state'] = 'staged'


def prune(days, now=None, dry=False):
    """يمسح أصول تيك توك لسلوتات قديمة ات نشرت خلاص.

    الفيديو عمره في الريبو مش محتاج يبقى للأبد: بعد ما اتنشر على المنصة،
    الملف مش مستخدم تاني. من غير التنضيف ده، ٣ أصول × ٢ ميجا × ٣٠ يوم =
    ١٨٠ ميجا في الريبو في شهر.
    """
    now = now or datetime.datetime.now(TZ)
    q = load_queue()
    cut = now - datetime.timedelta(days=days)
    gone, kept = [], 0
    for s in q['slots']:
        v = s.get('tiktok_video')
        if not v:
            continue
        try:
            t = slot_time(s)
        except (KeyError, ValueError):
            continue
        if t >= cut or s.get('tiktok_state') != 'published':
            kept += 1
            continue
        p = os.path.join(ROOT, v)
        if os.path.exists(p) and not dry:
            os.remove(p)
        gone.append(s['guid'])
    return {'removed': gone, 'kept': kept}


def main(argv):
    args = argv[1:]
    if '--selftest' in args:
        return selftest()
    force = '--force' in args
    dry = '--dry' in args
    days = 2
    if '--days' in args:
        days = int(args[args.index('--days') + 1])
    only = args[args.index('--guid') + 1] if '--guid' in args else None
    now = datetime.datetime.now(TZ)
    q = load_queue()
    slots = [s for s in q['slots'] if in_window(s, now, days)]
    if only:
        slots = [s for s in slots if s['guid'] == only]

    if '--prune' in args:
        days = int(args[args.index('--prune') + 1])
        res = prune(days, now, dry=dry)
        print('prune: %d ملف قديم %s · %d لسه في النافذة' % (
            len(res['removed']), 'اتشال' if not dry else 'هيتشال', res['kept']))
        if not dry:
            save_queue(q)
        return 0

    if '--check' in args:
        missing = []
        checked = 0
        for s in slots:
            if s.get('tiktok_state') == 'skipped' or s.get('greeting'):
                continue
            if not publishable(s, q):
                continue
            checked += 1
            v = s.get('tiktok_video')
            c = s.get('tiktok_caption')
            if not v or not c:
                missing.append('%s — الحقول ناقصة' % s['guid'])
            elif not os.path.exists(os.path.join(ROOT, v)) or os.path.getsize(os.path.join(ROOT, v)) < 50000:
                missing.append('%s — الفيديو مش موجود أو صغير: %s' % (s['guid'], v))
            elif not os.path.exists(os.path.join(ROOT, c)):
                missing.append('%s — الكابشن مش موجود: %s' % (s['guid'], c))
        if missing:
            print('::error::سلوتات في النافذة بلا أصل تيك توك (%d):' % len(missing))
            for m in missing:
                print('  ' + m)
            return 1
        print('OK: كل السلوتات اللي هتتنشر عندها أصل تيك توك (%d من %d في النافذة)'
              % (checked, len(slots)))
        return 0

    changed = 0
    status = {'at': now.isoformat(timespec='seconds'), 'slots': []}
    for s in slots:
        try:
            res = build_one(s, force=force, dry=dry)
        except Exception as exc:      # سلوت واحد واقع مايوقفش الباقي
            print('::error::%s: %s' % (s.get('guid'), exc))
            status['slots'].append({'guid': s.get('guid'), 'error': '%s: %s' % (type(exc).__name__, exc)})
            continue
        if 'error' in res:
            print('::error::%s: %s' % (res['guid'], res['error']))
            continue
        status['slots'].append({'guid': s.get('guid'), 'result': res.get('video') or 'exists',
                                'error': res.get('error')})
        if res.get('skipped'):
            if not s.get('tiktok_video') or not s.get('youtube_video'):
                write_fields(s, {'video': asset_paths(s['guid'])[0],
                                 'caption': asset_paths(s['guid'])[1]})
                changed += 1
            print('%s: موجود' % res['guid'])
            continue
        print('%s: %s (%s بايت)' % (res['guid'], res.get('video'), res.get('bytes')))
        if not dry:
            write_fields(s, res)
            changed += 1
    if not dry:
        try:
            os.makedirs(os.path.join(ROOT, OUTDIR), exist_ok=True)
            with open(os.path.join(ROOT, OUTDIR, '_status.json'), 'w', encoding='utf-8') as fh:
                json.dump(status, fh, ensure_ascii=False, indent=1)
        except OSError:
            pass
    if changed and not dry and '--write' in args:
        save_queue(q)
        print('اتكتبت حقول %d سلوت في data/post_queue.json' % changed)
    elif changed:
        print('%d سلوت محتاج كتابة — شغّل --write' % changed)
    return 0


def selftest():
    q = {'slots': [
        {'guid': 'a', 'slot': '2027-01-01T12:00:00+02:00', 'state': 'pending',
         'title': 'مكتبة تطوير الذات والمهارات', 'link': 'https://x/y',
         'description': '🚀 سطر أول\n\nكلام تاني\n\n🌐 https://ezz-library.pages.dev/selfdev\n\n#مكتبة_عز #تعلم'},
        {'guid': 'b', 'slot': '2027-01-01T12:00:00+02:00', 'state': 'cancelled',
         'description': 'x'},
        {'guid': 'c', 'slot': '2026-12-01T12:00:00+02:00', 'state': 'pending',
         'description': 'x'},
    ]}
    now = datetime.datetime(2027, 1, 1, 10, 0, tzinfo=TZ)
    assert in_window(q['slots'][0], now, 3)
    assert not in_window(q['slots'][1], now, 3), 'ملغي مايدخلش'
    assert not in_window(q['slots'][2], now, 3), 'سلوت قديم مايدخلش'
    cap = caption_for(q['slots'][0])
    assert cap.startswith('🚀 سطر أول'), cap   # العنوان مش موجود في الفقرة، فبياخد الأولى
    assert 'https://ezz-library.pages.dev/selfdev' in cap, cap
    assert '#مكتبة_عز' in cap, cap
    assert caption_for({'description': 'سطر', 'link': 'https://a/b'}) == 'سطر\n\nhttps://a/b'
    print('selftest ok')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
