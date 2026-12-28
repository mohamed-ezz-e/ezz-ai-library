#!/usr/bin/env python3
"""Render the 1200x630 PNG card that goes with one day's feed item.

    python3 tools/gen_fb_card.py 2026-12-18          # newest date if omitted
    python3 tools/gen_fb_card.py --all               # every date in the feed

Writes fb/YYYY-MM-DD.png (under 400 KB). Needs playwright + chromium:
    npm i playwright && npx playwright install chromium
If playwright is not available, commit any 1200x630 PNG at that path instead;
gen_feed.py only cares that the file exists and reads its byte size.

Run from the repo root, same as the other tools.
"""
import json
import os
import subprocess
import sys
import tempfile

SITE = 'https://ezz-library.pages.dev'
MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو',
          'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')

TEMPLATE = """<!doctype html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="google" content="notranslate">
<link rel="stylesheet" href="../fonts.css">
<style>
  *{margin:0;padding:0;box-sizing:border-box}
  html,body{width:1200px;height:630px;overflow:hidden}
  body{background:#0A1A33;color:#F6F7F9;font-family:'Cairo',sans-serif;
       background-image:radial-gradient(circle at 88% 8%,rgba(200,164,92,.22),transparent 55%)}
  .wrap{width:1200px;height:630px;padding:60px 70px;display:flex;flex-direction:column;justify-content:space-between}
  .top{display:flex;align-items:center;justify-content:space-between}
  .brand{display:flex;align-items:center;gap:18px}
  .brand img{width:72px;height:72px}
  .brand b{font-size:30px;font-weight:800;color:#F6F7F9}
  .brand span{display:block;font-size:17px;color:#9FB0C7;font-weight:600;margin-top:2px}
  .kicker{font-size:22px;color:#C8A45C;font-weight:700;letter-spacing:.5px}
  h1{font-size:74px;font-weight:900;line-height:1.15;color:#F6F7F9}
  h1 em{color:#C8A45C;font-style:normal}
  .count{font-size:40px;font-weight:800;color:#C8A45C;margin-top:6px}
  .bottom{display:flex;align-items:flex-end;justify-content:space-between;
          border-top:2px solid rgba(200,164,92,.35);padding-top:26px}
  .names{font-size:21px;color:#9FB0C7;font-weight:600;max-width:820px;line-height:1.6}
  .url{font-size:21px;color:#C8A45C;font-weight:700;direction:ltr}
</style></head><body><div class="wrap">
  <div class="top">
    <div class="brand"><img src="../logo.svg" alt=""><div><b>مكتبة عز</b><span>للذكاء الاصطناعي</span></div></div>
    <div class="kicker">__KICKER__</div>
  </div>
  <div>
    <h1>جديد <em>مكتبة عز</em></h1>
    <div class="count">__COUNT__</div>
  </div>
  <div class="bottom">
    <div class="names">__NAMES__</div>
    <div class="url">ezz-library.pages.dev</div>
  </div>
</div></body></html>
"""


def ar(n):
    return str(n).translate(AR)


def ar_date(d):
    y, m, day = (int(x) for x in d.split('-'))
    return '%s %s %s' % (ar(day), MONTHS[m - 1], ar(y))


FEED_START = '2026-12-18'


def day_info():
    canon = json.load(open('data/canonical.json', encoding='utf-8'))
    days = {}
    for e in canon['entries']:
        cat = e['views'].get('catalog') or {}
        added = cat.get('added')
        if not added or added < FEED_START or not e['views'].get('library'):
            continue
        d = days.setdefault(added, {'n': 0, 'names': []})
        d['n'] += 1
        name = (cat.get('name') or cat.get('en') or '').strip()
        if name and name not in d['names']:
            d['names'].append(name)
    return days


def render(d, info, out_dir='fb'):
    os.makedirs(out_dir, exist_ok=True)
    try:
        res = json.load(open('resources.json', encoding='utf-8'))
        lib = {(r.get('n') or '').strip() for r in res.get('resources', [])}
    except FileNotFoundError:
        lib = set()
    info = dict(info, names=sorted(info['names'],
                                   key=lambda x: (x not in lib, info['names'].index(x))))
    html = (TEMPLATE
            .replace('__KICKER__', ar_date(d))
            .replace('__COUNT__', ('%s مصادر جديدة في المكتبة' % ar(info['n'])) if info['n'] > 2 else ('%s مصدر جديد في المكتبة' % ar(info['n'])))
            .replace('__NAMES__', ' · '.join(info['names'][:3])))
    # the card lives inside the site tree so ../fonts.css and ../logo.svg resolve
    tmp = os.path.join('tools', '_card_%s.html' % d)
    with open(tmp, 'w', encoding='utf-8') as f:
        f.write(html)
    target = os.path.abspath(os.path.join(out_dir, '%s.png' % d))
    script = r"""
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
  await p.goto('file://' + process.argv[1], { waitUntil: 'load' });
  await p.waitForTimeout(600);
  await p.screenshot({ path: process.argv[2] });
  await b.close();
})();
"""
    try:
        try:
            subprocess.run(['node', '-e', script, os.path.abspath(tmp), target], check=True)
        except (OSError, subprocess.CalledProcessError):
            # No node playwright here: fall back to the chromium that playwright
            # already downloaded, driven directly. Same viewport, same output.
            import glob
            cands = glob.glob(os.path.expanduser(
                '~/.cache/ms-playwright/chromium-*/chrome-linux*/chrome'))
            if not cands:
                raise SystemExit(
                    'no renderer: install playwright (npm i playwright && npx playwright '
                    'install chromium) or drop a 1200x630 PNG at fb/%s.png yourself' % d)
            subprocess.run([sorted(cands)[-1], '--headless', '--no-sandbox', '--disable-gpu',
                            '--hide-scrollbars', '--window-size=1200,630',
                            '--screenshot=' + target, 'file://' + os.path.abspath(tmp)],
                           check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    finally:
        os.remove(tmp)
    print('%s  %d bytes' % (os.path.join(out_dir, '%s.png' % d), os.path.getsize(target)))


def main(argv):
    days = day_info()
    if not days:
        raise SystemExit('no dated records in data/canonical.json')
    if '--all' in argv:
        todo = sorted(days)
    elif argv:
        todo = [argv[0]]
        if todo[0] not in days:
            raise SystemExit('%s has no records in data/canonical.json' % todo[0])
    else:
        todo = [max(days)]
    for d in todo:
        render(d, days[d])
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
