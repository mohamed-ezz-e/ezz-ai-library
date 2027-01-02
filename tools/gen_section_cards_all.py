#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يولّد كروت كل الأقسام دفعة واحدة من البيانات الحالية.

    python3 tools/gen_section_cards_all.py          # يكتب fb/section-<slug>.png
    python3 tools/gen_section_cards_all.py --check  # يقول بس مين محتاج توليد

(٢ يناير ٢٠٢٧، main) الكروت مابقتش تتكومّت: رقم متجمّد في صورة ممنوع يخرج
للناس. بتتولّد وقت النشر من canonical داخل chain.py، وأي نسخة قديمة في
data/no_publish.json ممنوعة تتنشر.
"""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def slugs():
    with open(os.path.join(ROOT, 'resources.json'), encoding='utf-8') as f:
        return [s['id'] for s in json.load(f)['sections']]


def main(argv):
    check = '--check' in argv
    stale = []
    for slug in slugs():
        out = os.path.join(ROOT, 'fb', 'section-%s.png' % slug)
        needs = not os.path.exists(out)
        if not needs:
            for src in ('resources.json', 'data/canonical.json'):
                if os.path.getmtime(os.path.join(ROOT, src)) > os.path.getmtime(out) + 1:
                    needs = True
                    break
        if needs:
            stale.append(slug)
            if not check:
                r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'gen_section_card.py'),
                                    slug, out], cwd=ROOT, capture_output=True, text=True)
                if r.returncode != 0:
                    print('FAIL %s: %s' % (slug, (r.stderr or r.stdout)[-200:]))
                    return 1
    if check:
        print('كروت محتاجة توليد: %d%s' % (len(stale), (' — ' + ', '.join(stale)) if stale else ''))
        return 0
    print('كروت الأقسام: %d قسم · اتولّد %d' % (len(slugs()), len(stale)))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
