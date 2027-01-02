#!/usr/bin/env python3
"""Generate sitemap.xml from the pages that actually exist in the tree.

Rules:
  * every public .html page is listed once
  * redirect stubs (meta refresh) are skipped: their target is listed instead
  * admin tools, the 404 page and CI folders are never listed

Usage (repo root):
  python3 tools/gen_sitemap.py            # write sitemap.xml
  python3 tools/gen_sitemap.py --check    # compare only, exit 1 on any difference
"""
import json
import os
import re
import sys

BASE = 'https://ezz-library.pages.dev'
SKIP_FILES = {'404.html', 'admin.html', 'opps/admin.html'}
# (٢ يناير ٢٠٢٧، محمد) صفحات /assistants/ مالهاش أي ظهور في المكتبة: مش في
# الـsitemap ومش متوصّلة من أي صفحة — بتفضل شغالة بالرابط المباشر بس.
SKIP_DIRS = {'.git', '.github', '.surge', 'node_modules', 'tools', 'data', 'assistants'}


def page_url(rel):
    # Cloudflare Pages answers /x.html with a 308 to /x, so the sitemap lists the
    # final URL a visitor and a crawler actually land on (never a redirecting one).
    rel = rel.replace(os.sep, '/')
    if rel == 'index.html':
        return BASE + '/'
    if rel.endswith('/index.html'):
        return BASE + '/' + rel[:-len('index.html')]
    if rel.endswith('.html'):
        return BASE + '/' + rel[:-len('.html')]
    return BASE + '/' + rel


def collect(root):
    pages = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            if not name.endswith('.html'):
                continue
            rel = os.path.relpath(os.path.join(dirpath, name), root)
            relposix = rel.replace(os.sep, '/')
            if relposix in SKIP_FILES:
                continue
            if os.path.basename(relposix).startswith('google') and relposix.endswith('.html'):
                continue  # search-engine verification files are not pages
            try:
                head = open(os.path.join(dirpath, name), encoding='utf-8', errors='ignore').read(4000)
            except OSError:
                continue
            if re.search(r'http-equiv=["\']refresh', head, re.I):
                continue
            if re.search(r'name=["\']robots["\'][^>]*noindex', head, re.I):
                continue
            pages.append(rel)
    return sorted(set(pages))


def data_lastmods(root):
    """The real last-modified date of every page, taken from the data behind it.

    A section page is as fresh as its newest record, a library page as fresh as
    its newest verified card, and a static page as fresh as its last commit.
    `datetime.now()` is never used: a sitemap that says "everything changed
    today, every day" tells a crawler nothing.
    """
    out = {}
    try:
        cat = json.load(open(os.path.join(root, 'catalog', 'data', 'catalog.json'), encoding='utf-8'))
    except Exception:
        cat = {'records': [], 'sections': []}
    by_sec = {}
    for r in cat.get('records') or []:
        d = (r.get('checked') or '')[:10]
        if d:
            by_sec.setdefault(r.get('sec'), []).append(d)
    for s in cat.get('sections') or []:
        slug, key = s.get('slug'), s.get('key')
        dates = by_sec.get(key) or []
        if slug and dates:
            out['catalog/s/%s.html' % slug] = max(dates)
    try:
        lib = json.load(open(os.path.join(root, 'resources.json'), encoding='utf-8'))
    except Exception:
        lib = {'resources': []}
    by_lib = {}
    for r in lib.get('resources') or []:
        d = (r.get('v') or '')[:10]
        if d:
            by_lib.setdefault(r.get('s'), []).append(d)
    for sid, dates in by_lib.items():
        out['%s.html' % sid] = max(dates)
    try:
        canon = json.load(open(os.path.join(root, 'data', 'canonical.json'), encoding='utf-8'))
        by_lit = {}
        for e in canon['entries']:
            cv = e['views'].get('catalog') or {}
            if cv.get('lit'):
                d = (cv.get('review') or cv.get('checked') or '')[:10]
                if d:
                    by_lit.setdefault(cv['lit'], []).append(d)
        for sid, dates in by_lit.items():
            out['lit/s/%s.html' % sid] = max(dates)
        if by_lit:
            out['lit/index.html'] = max(max(v) for v in by_lit.values())
    except Exception:
        pass
    return out


def git_last_commit(root, rel):
    try:
        import subprocess
        out = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', rel],
                             cwd=root, capture_output=True, text=True, timeout=10)
        d = (out.stdout or '').strip()
        return d or None
    except Exception:
        return None


def build(root):
    as_of = None
    try:
        _stats = json.load(open(os.path.join(root, 'data', 'stats.json'), encoding='utf-8'))
        # lastmod follows the data's own build/update dates, not the newest
        # verification date: as_of moves whenever any record is re-checked, and a
        # site-wide lastmod bump every day is noise for crawlers.
        _dates = [d for d in ((_stats.get('library') or {}).get('updated'),
                              (_stats.get('catalog') or {}).get('built')) if d]
        as_of = max(_dates) if _dates else _stats.get('as_of')
    except Exception:
        pass
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    entries = []
    per_page = data_lastmods(root)
    # تاريخ آخر تعديل فعلي للصفحة (data/page_dates.json) بياخد الأولوية على
    # تاريخ البيانات: ده اللي بيتغير لما الصفحة نفسها تتغير.
    try:
        _pd = json.load(open(os.path.join(root, 'data', 'page_dates.json'), encoding='utf-8'))
        for _rel, _rec in (_pd.get('pages') or {}).items():
            if _rec.get('date'):
                per_page[_rel] = _rec['date']
    except Exception:
        pass
    for rel in collect(root):
        relposix = rel.replace(os.sep, '/')
        # a page with data behind it carries its data's date; a static page
        # carries the data build date. Never a git date: a shallow CI clone has
        # no history, so the same tree would produce a different sitemap there
        # and the drift gate would fail on a clean checkout.
        lastmod = per_page.get(relposix) or as_of
        out.append('  <url>')
        out.append('    <loc>%s</loc>' % page_url(rel))
        if lastmod:
            out.append('    <lastmod>%s</lastmod>' % lastmod)
        out.append('  </url>')
        entries.append((page_url(rel), lastmod))
    out.append('</urlset>')
    return '\n'.join(out) + '\n', entries


# --- تقسيم الـsitemap -------------------------------------------------------
# Google رجّع «تعذّر جلب الملف» على sitemap.xml (٤٦٥ رابط / ٥٤ ك.ب) رغم إنه
# سليم حسب المواصفات. التقسيم بيدي ملفات أصغر (تحت ١٥٠ رابط) وبيوضّح أي جزء
# بيرفضه الزاحف، وده اللي موصى بيه في sitemaps.org فوق ٥٠ ألف رابط/٥٠ ميجا.
GROUPS = ('main', 'catalog', 'laws', 'records', 'edu-1', 'edu-2')


def group_of(url):
    path = url[len(BASE):] if url.startswith(BASE) else url
    head = path.strip('/').split('/')[0]
    if head == 'law':
        return 'laws'
    if head in ('catalog', 'lit', 'islamic'):
        return 'catalog'
    if head in ('life', 'assistants', 'opps', 'studies'):
        return 'laws'
    if head == 'r':
        return 'records'  # صفحات السجل /r/<ID> — ملف sitemap خاص بيها
    if head == 'edu':
        return 'edu'      # بيتقسم بعد كده على ملفين
    return 'main'


def write_parts(root, entries):
    """يكتب sitemap-index.xml + الملفات الجزئية، ويرجّع عدد الروابط في كل ملف."""
    buckets = {g: [] for g in GROUPS}
    edu = []
    for url, lastmod in entries:
        g = group_of(url)
        if g == 'edu':
            edu.append((url, lastmod))
        else:
            buckets[g].append((url, lastmod))
    # التعليم أكبر من ١٥٠، فبيتقسم على ملفين
    half = (len(edu) + 1) // 2
    buckets['edu-1'] = edu[:half]
    buckets['edu-2'] = edu[half:]
    written = {}
    for g in GROUPS:
        items = buckets[g]
        if not items:
            continue
        out = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
        for url, lastmod in items:
            out.append('  <url>')
            out.append('    <loc>%s</loc>' % url)
            if lastmod:
                out.append('    <lastmod>%s</lastmod>' % lastmod)
            out.append('  </url>')
        out.append('</urlset>')
        name = 'sitemap-%s.xml' % g
        open(os.path.join(root, name), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
        written[name] = len(items)
    idx = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for name in written:
        idx.append('  <sitemap>')
        idx.append('    <loc>%s/%s</loc>' % (BASE, name))
        idx.append('  </sitemap>')
    idx.append('</sitemapindex>')
    open(os.path.join(root, 'sitemap-index.xml'), 'w', encoding='utf-8').write('\n'.join(idx) + '\n')
    return written


def main(argv):
    check = '--check' in argv
    root = [a for a in argv[1:] if not a.startswith('--')]
    root = root[0] if root else '.'
    xml, entries = build(root)
    path = os.path.join(root, 'sitemap.xml')
    if check:
        try:
            cur = open(path, encoding='utf-8').read()
        except OSError:
            cur = None
        if cur != xml:
            print('FAIL  sitemap.xml is out of date (run: python3 tools/gen_sitemap.py .)')
            return 1
        print('PASS  sitemap.xml is up to date')
        return 0
    open(path, 'w', encoding='utf-8').write(xml)
    parts = write_parts(root, entries)
    print('wrote %s (%d urls) + sitemap-index.xml' % (path, xml.count('<loc>')))
    for name, n in parts.items():
        print('  %-22s %d urls' % (name, n))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
