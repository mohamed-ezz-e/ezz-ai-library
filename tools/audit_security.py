#!/usr/bin/env python3
"""تدقيق أمني بسيط: كل صفحة عندها CSP، وكل رابط خارجي فيه noopener noreferrer.

التشغيل من جذر المستودع: python3 tools/audit_security.py
"""
import os
import re
import sys

CSP = "default-src 'self'; script-src 'self' 'unsafe-inline' https:; style-src 'self' 'unsafe-inline'; img-src 'self' data: https:; connect-src 'self' https: wss:; font-src 'self' data:; object-src 'none'; base-uri 'self'; form-action 'self'"


def main():
    missing_csp, missing_rel = [], []
    pages = 0
    for base, dirs, files in os.walk('.'):
        if '.git' in base.split(os.sep):
            continue
        for f in files:
            if not f.endswith('.html'):
                continue
            p = os.path.join(base, f)
            pages += 1
            t = open(p, encoding='utf-8').read()
            if f == 'googlea0a53bc22ed3a2c7.html':
                continue   # ملف تحقق جوجل، نص خام مش صفحة
            if 'Content-Security-Policy' not in t:
                missing_csp.append(p)
            for m in re.finditer(r'<a\b[^>]*target="_blank"[^>]*>', t):
                if 'noopener' not in m.group(0):
                    missing_rel.append(p)
                    break
    print('pages: %d | without CSP: %d | anchors without noopener: %d'
          % (pages, len(missing_csp), len(missing_rel)))
    for p in missing_csp[:10]:
        print('  no CSP:', p)
    for p in missing_rel[:10]:
        print('  no noopener:', p)
    return 1 if (missing_csp or missing_rel) else 0


if __name__ == '__main__':
    sys.exit(main())
