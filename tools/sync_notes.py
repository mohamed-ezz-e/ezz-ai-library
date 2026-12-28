#!/usr/bin/env python3
"""Keep the section notice lines in step with the data.

Each section page carries a sentence telling the reader when the links on that
page were last checked. That date is not typed by hand: it is the newest
`v` (verification date) among that section's records in resources.json.

  python3 tools/sync_notes.py           # rewrite the dates
  python3 tools/sync_notes.py --check   # compare only, exit 1 on any difference
"""
import json
import re
import sys

PAGES = {
    'ai.html': 'ai', 'design.html': 'design', 'dev.html': 'dev',
    'marketing.html': 'marketing', 'management.html': 'management',
    'research.html': 'research', 'education.html': 'education',
    'engineering.html': 'engineering', 'languages.html': 'languages',
    'selfdev.html': 'selfdev', 'templates.html': 'templates',
}
MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو',
          'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
PATTERN = re.compile(r'(تم فتحه والتحقق منه بتاريخ\s+)([^.<]+?)(\.)')


AR_DIGITS = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')


def fmt(iso):
    """تاريخ عربي بأرقام عربية — الأرقام اللاتينية جوه جملة عربية بتقلب ترتيبها
    في الـbidi، فالزائر كان بيقرا «27 2026 ديسمبر» بدل «٢٧ ديسمبر ٢٠٢٦»."""
    y, m, d = (int(x) for x in iso.split('-'))
    return ('%d %s %d' % (d, MONTHS[m - 1], y)).translate(AR_DIGITS)


def latest_dates(resources):
    newest = {}
    for r in resources['resources']:
        s, v = r.get('s'), r.get('v') or ''
        if s and v > newest.get(s, ''):
            newest[s] = v
    return newest


def main():
    check_only = '--check' in sys.argv
    with open('resources.json', encoding='utf-8') as f:
        newest = latest_dates(json.load(f))
    bad, fixed = [], 0
    for page, sec in PAGES.items():
        with open(page, encoding='utf-8') as f:
            html = f.read()
        want = fmt(newest[sec]) if newest.get(sec) else None
        if not want:
            bad.append('%s: no records for section %s' % (page, sec))
            continue
        found = PATTERN.findall(html)
        if not found:
            bad.append('%s: no notice line found' % page)
            continue
        for _, got, _ in found:
            if got.strip() != want:
                if check_only:
                    bad.append('%s: notice says %r, data says %r' % (page, got.strip(), want))
                else:
                    html = PATTERN.sub(lambda m: m.group(1) + want + m.group(3), html)
                    fixed += 1
        if not check_only and found and any(g.strip() != want for _, g, _ in found):
            with open(page, 'w', encoding='utf-8') as f:
                f.write(html)
    if check_only:
        if bad:
            for b in bad:
                print('FAIL  ' + b)
            print('%d page(s) out of step with resources.json' % len(bad))
            return 1
        print('PASS  every section notice date equals the newest check date in its data')
        return 0
    for b in bad:
        print('WARN  ' + b)
    print('updated %d notice line(s)' % fixed)
    return 0


if __name__ == '__main__':
    sys.exit(main())
