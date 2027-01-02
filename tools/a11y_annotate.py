#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يقرا تقرير axe-core (JSON من @axe-core/cli --save) ويطبع الفشل كـannotations.

السبب (٣١ ديسمبر ٢٠٢٦): حارس الإتاحة كان بيفشل بـ«Process completed with exit
code 1» وبس، لأن اللوجات محتاجة توكن. حارس مش عارفين ليه أحمر ملوش قيمة —
الملف ده بيحوّل التقرير لسطور مقروءة بدون توكن: الصفحة + القاعدة + العنصر.

  python3 tools/a11y_annotate.py axe-report.json      # يطبع ::error لكل مخالفة
  python3 tools/a11y_annotate.py axe-report.json --limit 20

التقرير اللي بيجي من الـCLI: مصفوفة، كل عنصر صفحة فيها url وviolations، وكل
مخالفة فيها id/impact/help/nodes، وكل عقدة فيها target وhtml.
"""
import json
import sys


def load(path):
    with open(path, encoding='utf-8') as f:
        data = json.load(f)
    if isinstance(data, dict):
        data = data.get('results') or data.get('violations') or [data]
    return data


def main(argv):
    args = [a for a in argv[1:] if not a.startswith('--')]
    if not args:
        print('::error::محتاج مسار تقرير axe')
        return 2
    limit = 20
    if '--limit' in argv:
        try:
            limit = int(argv[argv.index('--limit') + 1])
        except (ValueError, IndexError):
            pass
    try:
        pages = load(args[0])
    except (OSError, ValueError) as e:
        print('::error::مش قادر أقرا تقرير axe: %s' % str(e)[:120])
        return 2

    total = 0
    printed = 0
    summary = []
    for page in pages:
        url = page.get('url') or page.get('page') or '?'
        for v in page.get('violations') or []:
            nodes = v.get('nodes') or []
            total += len(nodes)
            targets = ', '.join(
                ' '.join(n.get('target') or []) if isinstance(n.get('target'), list) else str(n.get('target'))
                for n in nodes[:3])
            summary.append('%s → %s (%s) ×%d: %s'
                           % (url, v.get('id'), v.get('impact') or '-', len(nodes), targets[:120]))
            if printed < limit:
                print('::error file=%s,title=axe %s::%s | %s | عناصر: %s'
                      % (url, v.get('id'), v.get('id'), (v.get('help') or '')[:120], targets[:160]))
                printed += 1

    for line in summary[:40]:
        print(line)
    if total:
        print('::error::axe: %d مخالفة على %d صفحة — الأسماء فوق' % (total, len(pages)))
        return 1
    print('axe: صفر مخالفة على %d صفحة' % len(pages))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
