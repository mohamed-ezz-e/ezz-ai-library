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

BAND = r'''<nav class="soc" data-ezz-follow aria-label="تابعنا على قنوات المكتبة">
<style>.soc{background:#0A1A33;border-bottom:1px solid rgba(200,164,92,.35);font-family:inherit}.soc .soc-in{max-width:1180px;margin:0 auto;display:flex;flex-wrap:wrap;align-items:center;gap:8px;padding:8px 14px}.soc .soc-ttl{color:#E7CE94;font-weight:800;font-size:14px;margin-inline-end:4px}.soc .soc-b{display:inline-flex;align-items:center;gap:7px;min-height:44px;min-width:44px;padding:0 14px;border-radius:10px;color:#fff;text-decoration:none;font-size:14px;font-weight:700;line-height:1;white-space:nowrap;border:1px solid rgba(255,255,255,.16)}.soc .soc-b:hover,.soc .soc-b:focus-visible{filter:brightness(1.14);color:#fff}.soc .soc-b svg{flex:0 0 auto}.soc .soc-b--tg{background:#1C7AB0}.soc .soc-b--fb{background:#1461C7}.soc .soc-b--grp{background:#1155A8}.soc .soc-b--yt{background:#C4302B}.soc .soc-b--tt{background:#010101}.soc .soc-b--ig{background:#C13584}@media(max-width:520px){.soc .soc-in{gap:6px;padding:7px 10px}.soc .soc-ttl{font-size:13px;flex:1 0 100%;margin:0 0 2px}.soc .soc-b{font-size:12.5px;padding:0 9px;gap:5px}.soc .soc-b svg{width:16px;height:16px}}</style>
  <div class="soc-in">
    <span class="soc-ttl">تابعنا</span>
    <a class="soc-b soc-b--tg" href="https://t.me/Ezz_library" target="_blank" rel="noopener noreferrer" aria-label="قناة مكتبة عز على تليجرام"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false"><path fill="currentColor" d="M11.944 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0a12 12 0 0 0-.056 0zm4.962 7.224c.1-.002.321.023.465.14a.506.506 0 0 1 .171.325c.016.093.036.306.02.472-.18 1.898-.962 6.502-1.36 8.627-.168.9-.499 1.201-.82 1.23-.696.065-1.225-.46-1.9-.902-1.056-.693-1.653-1.124-2.678-1.8-1.185-.78-.417-1.21.258-1.91.177-.184 3.247-2.977 3.307-3.23.007-.032.014-.15-.056-.212s-.174-.041-.249-.024c-.106.024-1.793 1.14-5.061 3.345-.48.33-.913.49-1.302.48-.428-.008-1.252-.241-1.865-.44-.752-.245-1.349-.374-1.297-.789.027-.216.325-.437.893-.663 3.498-1.524 5.83-2.529 6.998-3.014 3.332-1.386 4.025-1.627 4.476-1.635z"/></svg><span>تليجرام</span></a>
    <a class="soc-b soc-b--fb" href="https://www.facebook.com/people/%D9%85%D9%83%D8%AA%D8%A8%D8%A9-%D8%B9%D8%B2-%D9%84%D9%84%D8%B0%D9%83%D8%A7%D8%A1-%D8%A7%D9%84%D8%A7%D8%B5%D8%B7%D9%86%D8%A7%D8%B9%D9%89/61597504927658/" target="_blank" rel="noopener noreferrer" aria-label="صفحة مكتبة عز على فيسبوك"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false"><path fill="currentColor" d="M9.101 23.691v-7.98H6.627v-3.667h2.474v-1.58c0-4.085 1.848-5.978 5.858-5.978.401 0 .955.042 1.468.103a8.68 8.68 0 0 1 1.141.195v3.325a8.623 8.623 0 0 0-.653-.036 26.805 26.805 0 0 0-.733-.009c-.707 0-1.259.096-1.675.309a1.686 1.686 0 0 0-.679.622c-.258.42-.374.995-.374 1.752v1.297h3.919l-.386 2.103-.287 1.564h-3.246v8.245C19.396 23.238 24 18.179 24 12.044c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.628 3.874 10.35 9.101 11.647Z"/></svg><span>صفحة فيسبوك</span></a>
    <a class="soc-b soc-b--grp" href="https://www.facebook.com/groups/2669027500204753/" target="_blank" rel="noopener noreferrer" aria-label="مجموعة مكتبة عز على فيسبوك"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false"><path fill="currentColor" d="M9.101 23.691v-7.98H6.627v-3.667h2.474v-1.58c0-4.085 1.848-5.978 5.858-5.978.401 0 .955.042 1.468.103a8.68 8.68 0 0 1 1.141.195v3.325a8.623 8.623 0 0 0-.653-.036 26.805 26.805 0 0 0-.733-.009c-.707 0-1.259.096-1.675.309a1.686 1.686 0 0 0-.679.622c-.258.42-.374.995-.374 1.752v1.297h3.919l-.386 2.103-.287 1.564h-3.246v8.245C19.396 23.238 24 18.179 24 12.044c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.628 3.874 10.35 9.101 11.647Z"/></svg><span>المجموعة</span></a>
    <a class="soc-b soc-b--yt" href="https://www.youtube.com/@ezzlibrary" target="_blank" rel="noopener noreferrer" aria-label="قناة مكتبة عز على يوتيوب"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false"><path fill="currentColor" d="M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z"/></svg><span>يوتيوب</span></a>
    <a class="soc-b soc-b--tt" href="https://www.tiktok.com/@ezzlibrary" target="_blank" rel="noopener noreferrer" aria-label="حساب مكتبة عز على تيك توك"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false"><path fill="currentColor" d="M12.525.02c1.31-.02 2.61-.01 3.91-.02.08 1.53.63 3.09 1.75 4.17 1.12 1.11 2.7 1.62 4.24 1.79v4.03c-1.44-.05-2.89-.35-4.2-.97-.57-.26-1.1-.59-1.62-.93-.01 2.92.01 5.84-.02 8.75-.08 1.4-.54 2.79-1.35 3.94-1.31 1.92-3.58 3.17-5.91 3.21-1.43.08-2.86-.31-4.08-1.03-2.02-1.19-3.44-3.37-3.65-5.71-.02-.5-.03-1-.01-1.49.18-1.9 1.12-3.72 2.58-4.96 1.66-1.44 3.98-2.13 6.15-1.72.02 1.48-.04 2.96-.04 4.44-.99-.32-2.15-.23-3.02.37-.63.41-1.11 1.04-1.36 1.75-.21.51-.15 1.07-.14 1.61.24 1.64 1.82 3.02 3.5 2.87 1.12-.01 2.19-.66 2.77-1.61.19-.33.4-.67.41-1.06.1-1.79.06-3.57.07-5.36.01-4.03-.01-8.05.02-12.07z"/></svg><span>تيك توك</span></a>
    <a class="soc-b soc-b--ig" href="https://www.instagram.com/ezzailibrary" target="_blank" rel="noopener noreferrer" aria-label="حساب مكتبة عز على إنستجرام"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false"><path fill="currentColor" d="M7.0301.084c-1.2768.0602-2.1487.264-2.911.5634-.7888.3075-1.4575.72-2.1228 1.3877-.6652.6677-1.075 1.3368-1.3802 2.127-.2954.7638-.4956 1.6365-.552 2.914-.0564 1.2775-.0689 1.6882-.0626 4.947.0062 3.2586.0206 3.6671.0825 4.9473.061 1.2765.264 2.1482.5635 2.9107.308.7889.72 1.4573 1.388 2.1228.6679.6655 1.3365 1.0743 2.1285 1.38.7632.295 1.6361.4961 2.9134.552 1.2773.056 1.6884.069 4.9462.0627 3.2578-.0062 3.668-.0207 4.9478-.0814 1.28-.0607 2.147-.2652 2.9098-.5633.7889-.3086 1.4578-.72 2.1228-1.3881.665-.6682 1.0745-1.3378 1.3795-2.1284.2957-.7632.4966-1.636.552-2.9124.056-1.2809.0692-1.6898.063-4.948-.0063-3.2583-.021-3.6668-.0817-4.9465-.0607-1.2797-.264-2.1487-.5633-2.9117-.3084-.7889-.72-1.4568-1.3876-2.1228C21.2982 1.33 20.628.9208 19.8378.6165 19.074.321 18.2017.1197 16.9244.0645 15.6471.0093 15.236-.005 11.977.0014 8.718.0076 8.31.0215 7.0301.0839m.1402 21.6932c-1.17-.0509-1.8053-.2453-2.2287-.408-.5606-.216-.96-.4771-1.3819-.895-.422-.4178-.6811-.8186-.9-1.378-.1644-.4234-.3624-1.058-.4171-2.228-.0595-1.2645-.072-1.6442-.079-4.848-.007-3.2037.0053-3.583.0607-4.848.05-1.169.2456-1.805.408-2.2282.216-.5613.4762-.96.895-1.3816.4188-.4217.8184-.6814 1.3783-.9003.423-.1651 1.0575-.3614 2.227-.4171 1.2655-.06 1.6447-.072 4.848-.079 3.2033-.007 3.5835.005 4.8495.0608 1.169.0508 1.8053.2445 2.228.408.5608.216.96.4754 1.3816.895.4217.4194.6816.8176.9005 1.3787.1653.4217.3617 1.056.4169 2.2263.0602 1.2655.0739 1.645.0796 4.848.0058 3.203-.0055 3.5834-.061 4.848-.051 1.17-.245 1.8055-.408 2.2294-.216.5604-.4763.96-.8954 1.3814-.419.4215-.8181.6811-1.3783.9-.4224.1649-1.0577.3617-2.2262.4174-1.2656.0595-1.6448.072-4.8493.079-3.2045.007-3.5825-.006-4.848-.0608M16.953 5.5864A1.44 1.44 0 1 0 18.39 4.144a1.44 1.44 0 0 0-1.437 1.4424M5.8385 12.012c.0067 3.4032 2.7706 6.1557 6.173 6.1493 3.4026-.0065 6.157-2.7701 6.1506-6.1733-.0065-3.4032-2.771-6.1565-6.174-6.1498-3.403.0067-6.156 2.771-6.1496 6.1738M8 12.0077a4 4 0 1 1 4.008 3.9921A3.9996 3.9996 0 0 1 8 12.0077"/></svg><span>إنستجرام</span></a>
  </div>
</nav>
'''

# نفس الشريط في كل صفحة (الرئيسية وغيرها) — مفيش نسختين بأشكال مختلفة.
FOOTER = BAND
HOME = BAND


def pages(root='.'):
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in ('.git', 'node_modules', 'pagefind', 'data')]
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
            m = re.compile(r'<(/?)(div|section|nav)\b', re.I).search(html, pos)
            if not m:
                return html
            depth += -1 if m.group(1) else 1
            pos = m.end()
            if depth == 0:
                end = html.find('>', pos) + 1
                html = html[:start] + html[end:]
                break


def anchor(html):
    """Where the block goes: right after the page header, so the channel row is
    the first thing under the nav and looks the same on every page. Falls back
    to the footer for a page with no <header>."""
    h = html.find('</header>')
    if h != -1:
        return h + len('</header>')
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
