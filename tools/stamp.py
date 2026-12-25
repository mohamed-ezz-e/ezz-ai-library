#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Stamp a file the library produces with its name and address.

Every file the library makes carries «مكتبة عز للذكاء الاصطناعي — ezz-library.pages.dev»:
a footer on every PDF page, a bar at the bottom of every image, and the same
name in the file's own metadata (Title/Author/Subject/Keywords for a PDF,
EXIF/IPTC for an image). Files hosted somewhere else are never touched: the name
goes on our page that describes them, not on their file.

    python3 tools/stamp.py --pdf src.html out.pdf --title "قالب خطة أسبوعية"
    python3 tools/stamp.py --image in.png out.png
    python3 tools/stamp.py --check out.pdf          # is the stamp there?
    python3 tools/stamp.py --check out.png

The PDF path needs google-chrome (print-to-pdf) and pypdf; the image path needs
Pillow. Both are on the box that builds the files, not on the site.
"""
import os
import re
import subprocess
import sys
import tempfile

NAME = 'مكتبة عز للذكاء الاصطناعي'
URL = 'ezz-library.pages.dev'
FULL = NAME + ' — ' + URL
QR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'qr-library.png')

STAMP_CSS = """
@page { margin: 16mm 14mm 26mm 14mm; }
body { padding-bottom: 6mm; }
.ezz-stamp { position: fixed; bottom: 4mm; inset-inline: 0; border-top: 1.5px solid #C8A45C;
  padding-top: 9px; font-size: 11pt; color: #3A4A66; display: flex; justify-content: space-between;
  font-family: 'Cairo', 'Amiri', sans-serif; }
.ezz-stamp b { color: #0A1A33; }
"""

STAMP_HTML = ('<div class="ezz-stamp"><span><b>%s</b> — %s</span>'
              '<span>صفحة من مستندات المكتبة</span></div>' % (NAME, URL))


def inject(html):
    """Put the footer CSS in the head and the footer element at the top of the
    body, unless the source already carries them."""
    if 'ezz-stamp' not in html:
        html = html.replace('</style>', STAMP_CSS + '</style>', 1) if '</style>' in html \
            else html.replace('</head>', '<style>%s</style></head>' % STAMP_CSS, 1)
        html = re.sub(r'(<body[^>]*>)', r'\1\n' + STAMP_HTML, html, count=1)
    return html


def pdf(src, out, title, subject='', keywords=''):
    html = open(src, encoding='utf-8').read()
    html = inject(html)
    tmp = tempfile.NamedTemporaryFile('w', suffix='.html', delete=False, encoding='utf-8')
    tmp.write(html)
    tmp.close()
    raw = out + '.raw.pdf'
    subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--no-sandbox',
                    '--hide-scrollbars', '--no-pdf-header-footer', '--virtual-time-budget=4000',
                    '--print-to-pdf=' + raw, 'file://' + tmp.name],
                   check=True, capture_output=True)
    from pypdf import PdfReader, PdfWriter
    reader = PdfReader(raw)
    writer = PdfWriter()
    for page in reader.pages:
        writer.add_page(page)
    writer.add_metadata({
        '/Title': title,
        '/Author': NAME,
        '/Subject': subject or title,
        '/Keywords': (keywords + ', ' if keywords else '') + URL,
        '/Creator': FULL,
        '/Producer': NAME,
    })
    with open(out, 'wb') as f:
        writer.write(f)
    os.unlink(tmp.name)
    os.unlink(raw)
    return len(reader.pages)


def image(src, out):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.open(src).convert('RGB')
    w = im.width
    bar_h = max(84, int(w * 0.085))
    bar = Image.new('RGB', (w, bar_h), (10, 26, 51))
    d = ImageDraw.Draw(bar)
    d.rectangle([0, 0, w, 4], fill=(200, 164, 92))
    font = None
    for path in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',):
        if os.path.exists(path):
            font = ImageFont.truetype(path, int(bar_h * 0.30))
    pad = int(bar_h * 0.14)
    qr_size = bar_h - 2 * pad
    if os.path.exists(QR):
        qr = Image.open(QR).convert('RGB').resize((qr_size, qr_size), Image.LANCZOS)
        bar.paste(qr, (pad, pad))
    text = '%s — %s' % (NAME, URL)
    if font:
        d.text((w - pad, bar_h // 2), text, font=font, fill=(255, 255, 255), anchor='rm')
    out_im = Image.new('RGB', (w, im.height + bar_h), (255, 255, 255))
    out_im.paste(im, (0, 0))
    out_im.paste(bar, (0, im.height))
    # الاسم والرابط في وصف الملف نفسه كمان
    exif = out_im.getexif()
    exif[0x010E] = text            # ImageDescription
    exif[0x013B] = NAME            # Artist
    exif[0x8298] = 'ezz-library.pages.dev'  # Copyright
    out_im.save(out, exif=exif, quality=92)
    return out_im.size


def check(path):
    if path.lower().endswith('.pdf'):
        from pypdf import PdfReader
        r = PdfReader(path)
        md = r.metadata or {}
        text = (r.pages[0].extract_text() or '') if r.pages else ''
        ok = bool(md.get('/Author')) and URL in str(md.get('/Title', '')) + str(md.get('/Creator', ''))
        return ok and (URL in text or NAME in text)
    from PIL import Image
    im = Image.open(path)
    exif = im.getexif()
    return bool(exif.get(0x010E)) and URL in str(exif.get(0x010E))


def main(argv):
    if '--check' in argv:
        path = argv[argv.index('--check') + 1]
        ok = check(path)
        print('%s: %s' % (path, 'stamped' if ok else 'MISSING stamp'))
        return 0 if ok else 1
    if '--pdf' in argv:
        i = argv.index('--pdf')
        src, out = argv[i + 1], argv[i + 2]
        title = argv[argv.index('--title') + 1] if '--title' in argv else os.path.basename(out)
        subject = argv[argv.index('--subject') + 1] if '--subject' in argv else ''
        keywords = argv[argv.index('--keywords') + 1] if '--keywords' in argv else ''
        n = pdf(src, out, title, subject, keywords)
        print('stamped %s (%d pages) + metadata' % (out, n))
        return 0
    if '--image' in argv:
        i = argv.index('--image')
        src, out = argv[i + 1], argv[i + 2]
        size = image(src, out)
        print('stamped %s %sx%s + metadata' % (out, size[0], size[1]))
        return 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
