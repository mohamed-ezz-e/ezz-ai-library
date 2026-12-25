#!/usr/bin/env python3
"""Add the «تابعنا» block (site, page, channel, group) to every page.

The four public addresses of the library belong on the site itself, not only in
the posts: the site, the Facebook page, the Telegram channel and the Facebook
group. This puts one compact block in the footer of every page, and a larger one
on the homepage, and it is safe to run again - a page that already carries the
block is left alone.

    python3 tools/add_follow_block.py            # every *.html in the repo
    python3 tools/add_follow_block.py --check    # exit 1 if any page is missing it
"""
import os
import re
import sys

SITE = 'https://ezz-library.pages.dev/'
PAGE = ('https://www.facebook.com/people/'
        '%D9%85%D9%83%D8%AA%D8%A8%D8%A9-%D8%B9%D8%B2-'
        '%D9%84%D9%84%D8%B0%D9%83%D8%A7%D8%A1-'
        '%D8%A7%D9%84%D8%A7%D8%B5%D8%B7%D9%86%D8%A7%D8%B9%D9%89/61597504927658/')
CHANNEL = 'https://t.me/Ezz_library'
GROUP = 'https://www.facebook.com/groups/2669027500204753/'
INSTA = 'https://www.instagram.com/ezzailibrary'
YOUTUBE = 'https://www.youtube.com/@ezzlibrary'
TIKTOK = 'https://www.tiktok.com/@ezzlibrary'

FOOTER = '''
<div class="ezz-follow" data-ezz-follow style="margin:18px auto 6px;max-width:980px;padding:14px 16px;border:1px solid rgba(212,175,55,.35);border-radius:14px;background:rgba(255,255,255,.03)">
  <div style="font-weight:700;margin-bottom:10px;font-size:15px">تابعنا</div>
  <div style="display:flex;flex-wrap:wrap;gap:10px">
    <a href="{site}" style="flex:1 1 160px;text-align:center;padding:9px 12px;border-radius:10px;border:1px solid rgba(212,175,55,.45);text-decoration:none;font-size:14px">المكتبة</a>
    <a href="{page}" target="_blank" rel="noopener noreferrer" style="flex:1 1 160px;text-align:center;padding:9px 12px;border-radius:10px;border:1px solid rgba(212,175,55,.45);text-decoration:none;font-size:14px">صفحة فيسبوك</a>
    <a href="{channel}" target="_blank" rel="noopener noreferrer" style="flex:1 1 160px;text-align:center;padding:9px 12px;border-radius:10px;border:1px solid rgba(212,175,55,.45);text-decoration:none;font-size:14px">قناة تليجرام</a>
    <a href="{group}" target="_blank" rel="noopener noreferrer" style="flex:1 1 160px;text-align:center;padding:9px 12px;border-radius:10px;border:1px solid rgba(212,175,55,.45);text-decoration:none;font-size:14px">المجموعة</a>
    <a href="{insta}" target="_blank" rel="noopener noreferrer" style="flex:1 1 160px;text-align:center;padding:9px 12px;border-radius:10px;border:1px solid rgba(212,175,55,.45);text-decoration:none;font-size:14px">إنستجرام</a>
    <a href="{youtube}" target="_blank" rel="noopener noreferrer" style="flex:1 1 160px;text-align:center;padding:9px 12px;border-radius:10px;border:1px solid rgba(212,175,55,.45);text-decoration:none;font-size:14px">يوتيوب</a>
    <a href="{tiktok}" target="_blank" rel="noopener noreferrer" style="flex:1 1 160px;text-align:center;padding:9px 12px;border-radius:10px;border:1px solid rgba(212,175,55,.45);text-decoration:none;font-size:14px">تيك توك</a>
  </div>
</div>
'''.format(site=SITE, page=PAGE, channel=CHANNEL, group=GROUP, insta=INSTA, youtube=YOUTUBE, tiktok=TIKTOK)

HOME = '''
<section class="ezz-follow-home" data-ezz-follow style="max-width:1100px;margin:34px auto;padding:22px 18px;border:1px solid rgba(212,175,55,.4);border-radius:18px;background:linear-gradient(180deg,rgba(212,175,55,.10),rgba(255,255,255,.02))">
  <h2 style="margin:0 0 6px;font-size:22px">تابعنا</h2>
  <p style="margin:0 0 16px;opacity:.85;font-size:15px">كل جديد في المكتبة بينزل الأول على القناة والصفحة والمجموعة.</p>
  <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px">
    <a href="{site}" style="display:block;padding:16px;border-radius:14px;border:1px solid rgba(212,175,55,.45);text-decoration:none"><strong style="display:block;font-size:16px;margin-bottom:4px">المكتبة</strong><span style="font-size:13px;opacity:.8">ezz-library.pages.dev</span></a>
    <a href="{page}" target="_blank" rel="noopener noreferrer" style="display:block;padding:16px;border-radius:14px;border:1px solid rgba(212,175,55,.45);text-decoration:none"><strong style="display:block;font-size:16px;margin-bottom:4px">صفحة فيسبوك</strong><span style="font-size:13px;opacity:.8">مكتبة عز للذكاء الاصطناعى</span></a>
    <a href="{channel}" target="_blank" rel="noopener noreferrer" style="display:block;padding:16px;border-radius:14px;border:1px solid rgba(212,175,55,.45);text-decoration:none"><strong style="display:block;font-size:16px;margin-bottom:4px">قناة تليجرام</strong><span style="font-size:13px;opacity:.8">t.me/Ezz_library</span></a>
    <a href="{group}" target="_blank" rel="noopener noreferrer" style="display:block;padding:16px;border-radius:14px;border:1px solid rgba(212,175,55,.45);text-decoration:none"><strong style="display:block;font-size:16px;margin-bottom:4px">المجموعة</strong><span style="font-size:13px;opacity:.8">جروب مكتبة عز</span></a>
    <a href="{insta}" target="_blank" rel="noopener noreferrer" style="display:block;padding:16px;border-radius:14px;border:1px solid rgba(212,175,55,.45);text-decoration:none"><strong style="display:block;font-size:16px;margin-bottom:4px">إنستجرام</strong><span style="font-size:13px;opacity:.8">ezzailibrary@</span></a>
    <a href="{youtube}" target="_blank" rel="noopener noreferrer" style="display:block;padding:16px;border-radius:14px;border:1px solid rgba(212,175,55,.45);text-decoration:none"><strong style="display:block;font-size:16px;margin-bottom:4px">يوتيوب</strong><span style="font-size:13px;opacity:.8">youtube.com/@ezzlibrary</span></a>
    <a href="{tiktok}" target="_blank" rel="noopener noreferrer" style="display:block;padding:16px;border-radius:14px;border:1px solid rgba(212,175,55,.45);text-decoration:none"><strong style="display:block;font-size:16px;margin-bottom:4px">تيك توك</strong><span style="font-size:13px;opacity:.8">tiktok.com/@ezzlibrary</span></a>
  </div>
</section>
'''.format(site=SITE, page=PAGE, channel=CHANNEL, group=GROUP, insta=INSTA, youtube=YOUTUBE, tiktok=TIKTOK)


def pages(root='.'):
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in ('.git', 'node_modules', 'pagefind')]
        for f in files:
            if f.endswith('.html'):
                yield os.path.join(base, f)


def strip_blocks(html):
    """Remove every existing copy of the block, so a run moves it or replaces it
    with a newer version instead of stacking a second one. Walks the div/section
    nesting from the marker rather than matching the block text, which changes
    whenever an address is added."""
    while True:
        i = html.find('data-ezz-follow')
        if i == -1:
            return html
        start = html.rfind('<', 0, i)
        if start == -1:
            return html
        depth, pos = 0, start
        while True:
            m = re.compile(r'<(/?)(div|section)\b', re.I).search(html, pos)
            if not m:
                return html
            depth += -1 if m.group(1) else 1
            pos = m.end()
            if depth == 0:
                end = html.find('>', pos) + 1
                html = html[:start] + html[end:]
                break


def anchor(html):
    """Where the block goes: right before the copyright line, so the footer ends
    on the copyright and not on the block. Falls back to the end of the footer,
    then to the end of the body, for a page with no copyright line."""
    i = html.rfind('\u00a9')
    if i != -1:
        # the block goes before the element that carries the copyright, not
        # inside it: take the nearest block-level tag that opens before it
        best = -1
        for m in re.finditer(r'<(div|p|section)[\s>]', html[:i]):
            best = m.start()
        if best != -1:
            return best
        j = html.rfind('<', 0, i)
        if j != -1:
            return j
    j = html.rfind('</footer>')
    if j != -1:
        return j
    return html.rfind('</body>')


def main(argv):
    check = '--check' in argv
    missing, done, skipped = [], 0, 0
    for path in sorted(pages('.')):
        with open(path, encoding='utf-8') as f:
            html = f.read()
        if check:
            if '</body>' not in html and '</footer>' not in html:
                continue
            if 'data-ezz-follow' not in html or INSTA not in html or YOUTUBE not in html or TIKTOK not in html:
                missing.append(path)
            continue
        before = html
        # drop an older copy of the block, so the run can move it
        html = strip_blocks(html)
        pos = anchor(html)
        if pos == -1:
            continue
        block = HOME if path == './index.html' else FOOTER
        html = html[:pos] + block + html[pos:]
        if html == before:
            continue
        missing.append(path)
        if check:
            continue
        with open(path, 'w', encoding='utf-8') as f:
            f.write(html)
        done += 1
    if check:
        print('%d page(s) would change' % len(missing))
        for m in missing[:20]:
            print('  ', m)
        return 1 if missing else 0
    print('placed the block on %d page(s)' % done)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
