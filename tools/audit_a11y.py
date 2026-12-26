#!/usr/bin/env python3
"""تدقيق إتاحة الوصول: كل صفحة فيها main#main، ورابط تخطّي، وملف a11y.js.

صفحات التحويل (law/*.html القديمة) وملف تحقق جوجل مستثنيين لأنهم مش صفحات محتوى.
التشغيل من جذر المستودع: python3 tools/audit_a11y.py
"""
import os
import re
import sys

SKIP = {'googlea0a53bc22ed3a2c7.html'}
# مجلد مصادر متنزّلة من برّه (مش صفحات من صفحاتنا) — استثناء صريح
SKIP_PREFIX = ('data/downloads/src/',)


def is_redirect(t):
    return 'http-equiv="refresh"' in t


def main():
    no_main, no_skip, no_js, bad_target, nested = [], [], [], [], []
    pages = 0
    for base, dirs, files in os.walk('.'):
        if '.git' in base.split(os.sep):
            continue
        for f in files:
            if not f.endswith('.html') or f in SKIP:
                continue
            rel = os.path.relpath(os.path.join(base, f), '.').replace(os.sep, '/')
            if rel.startswith(SKIP_PREFIX):
                continue
            p = os.path.join(base, f)
            t = open(p, encoding='utf-8').read()
            if is_redirect(t):
                continue
            pages += 1
            if not re.search(r'<main[^>]*id="main"', t):
                no_main.append(p)
            m = re.search(r'<a class="skip" href="#([^"]+)"', t)
            if not m:
                no_skip.append(p)
            elif m.group(1) != 'main':
                bad_target.append(p)
            if 'a11y.js' not in t:
                no_js.append(p)
            if len(re.findall(r'<main\b', t)) > 1:
                nested.append(p)
    print('pages: %d | no main#main: %d | no skip link: %d | skip target wrong: %d | no a11y.js: %d | extra main: %d'
          % (pages, len(no_main), len(no_skip), len(bad_target), len(no_js), len(nested)))
    for label, lst in (('no main', no_main), ('no skip', no_skip), ('wrong target', bad_target),
                       ('no a11y.js', no_js), ('extra main', nested)):
        for p in lst[:8]:
            print('  %s: %s' % (label, p))
    return 1 if (no_main or no_skip or bad_target or no_js or nested) else 0


if __name__ == '__main__':
    sys.exit(main())
