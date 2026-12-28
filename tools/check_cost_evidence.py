#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة دليل التكلفة: ممنوع دليل من غير مصدر، وممنوع مصدر من غير تاريخ.

  python3 tools/check_cost_evidence.py .           # فحص (FAIL لو فيه مخالفة)
  python3 tools/check_cost_evidence.py . --report  # سرد بلا فشل

القاعدة الدائمة (٢٦ ديسمبر، واتأكدت ٢٨ ديسمبر): أي حقل دليل مايتكتبش غير ومعاه
اللينك اللي اتقرا منه. evidence بلا source = غير متحقق، وممنوع يتصدّر كأنه دليل.

  FAIL  cost_evidence موجود وcost_source مش لينك http
  FAIL  cost_source موجود وcost_checked ناقص (مصدر من غير تاريخ قراءة)
  FAIL  cost_evidence أطول من ١٤٠ حرف (سقف الدليل في المشروع)
  FAIL  cost_evidence مكتوب ومفيهوش أي كلمة من الصفحة (سلسلة قصيرة < ٨ حروف)

  تحذير (مش فشل)  حكم تكلفة من غير دليل ولا مصدر — بيتحسب ويتطبع بالتفصيل،
                  والنسبة لازم تنزل مع دورات إعادة الفحص. الرقم ده هو الوحيد
                  اللي مسموح يبقى مش ١٠٠٪، وبس عشان السجلات القديمة اللي اتكتبت
                  قبل القاعدة (٢٧ ديسمبر) — مش عشان تسجيل جديد.
"""
import json
import os
import re
import sys

CANON = 'data/canonical.json'
HTTP = re.compile(r'^https?://', re.I)
MAX_EV = 140


def main(root, argv):
    report = '--report' in argv
    can = json.load(open(os.path.join(root, CANON), encoding='utf-8'))
    fails, warn_by_class = [], {}
    verdicts = unverified = verified = 0
    for e in can['entries']:
        c = (e.get('views') or {}).get('catalog') or {}
        if not c:
            continue
        cls = c.get('cost_class')
        if cls in (None, '', 'unknown'):
            continue
        verdicts += 1
        ev = (c.get('cost_evidence') or '').strip()
        src = (c.get('cost_source') or '').strip()
        chk = (c.get('cost_checked') or '').strip()
        eid = e.get('eid') or '?'
        if ev and not HTTP.match(src):
            fails.append('%s: cost_evidence موجود ومفيش cost_source' % eid)
        if src and not chk:
            fails.append('%s: cost_source موجود ومفيش cost_checked' % eid)
        if len(ev) > MAX_EV:
            fails.append('%s: cost_evidence %d حرف (السقف %d)' % (eid, len(ev), MAX_EV))
        if ev and len(ev) < 8:
            fails.append('%s: cost_evidence قصير أوي (%r)' % (eid, ev))
        if src and chk:
            verified += 1
        else:
            unverified += 1
            warn_by_class[cls] = warn_by_class.get(cls, 0) + 1

    print('أحكام التكلفة: %d · بمصدر+تاريخ: %d · من غير مصدر: %d (%.0f%% مغطّى)'
          % (verdicts, verified, unverified, 100.0 * verified / max(1, verdicts)))
    if unverified:
        top = sorted(warn_by_class.items(), key=lambda kv: -kv[1])
        print('  تحذير — من غير مصدر: ' + ' · '.join('%s %d' % (k, v) for k, v in top))
    if fails:
        print('FAIL — %d مخالفة:' % len(fails))
        for f in fails[:40]:
            print('  ' + f)
        if len(fails) > 40:
            print('  ... و%d كمان' % (len(fails) - 40))
        return 1
    if not report:
        print('OK: مفيش دليل بلا مصدر، ومفيش مصدر بلا تاريخ')
    return 0


if __name__ == '__main__':
    root = [a for a in sys.argv[1:] if not a.startswith('--')]
    sys.exit(main(root[0] if root else '.', sys.argv))
