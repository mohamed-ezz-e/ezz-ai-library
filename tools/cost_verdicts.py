#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""حكم صريح للسجلات اللي سعرها مش معروف — بشرط يكون الحكم مسنود بقراءة حقيقية.

قاعدة ٢٧ ديسمبر ٢٠٢٦: دورات التكلفة اتقفلت بعد إصابة ٠٪ في ٣ دورات متتالية.
كل سجل متبقي بياخد حكم مكتوب، وممنوع يتكتب «مجاني» لأي سجل مش متحقق إنه مجاني.

قاعدة ٢٨ ديسمبر ٢٠٢٦ (تصحيح تسجيل الدليل): الحكم مايتكتبش غير لو فيه **قراءة
مسجّلة** للصفحة (data/cost_probe_state.json أو data/verify_source_state.json).
مع كل حكم بيتكتب:
    cost_source   اللينك اللي اتقرأ فعلًا
    cost_checked  تاريخ القراءة
    cost_evidence الجملة اللي اتقرأت (≤١٤٠ حرف) — أو null لو الصفحة مقرتش
                  فيها جملة تسعير، وده جواب صح مش فشل
    cost_reason   سبب الحكم بالعربي
سجل من غير قراءة مسجّلة مابيتكتبش له حكم — بيفضل unknown وبيتطبع في قائمة
«محتاج فحص». الأرقام من غير مصدر ممنوعة.

  غير معلن — الصفحة اتقرت بتاريخ <التاريخ> ومفيش فيها سعر مكتوب
  (قاعدة ٢٩ ديسمبر ٢٠٢٦: الحكم اعتراف مش ادعاء — ممنوع «لا يوجد سعر معلن»)
  ممنوع الفحص الآلي — مفيش تأكيد للسعر         (403/429/503/robots)

الاستخدام: python3 tools/cost_verdicts.py . [--date YYYY-MM-DD] [--apply]
"""
import json
import os
import sys

CAT = 'catalog/data/catalog.json'
CANON = 'data/canonical.json'
PROBE = 'data/cost_probe_state.json'
VERIFY = 'data/verify_source_state.json'
NO_PRICE_MARK = 'مفيش جملة تسعير'
# اللي بيتعرض على الزائر. «ممنوع الفحص الآلي» و«فُحص بتاريخ» كلام داخلي — مكانه
# cost_reason، مش عنوان صفحة ولا شارة على بطاقة. الاتنين بيروحوا لنفس الليبل
# الصادق: إحنا قرينا الصفحة ومفيش سعر معلن.
PUBLIC_UNKNOWN = 'السعر غير معلن'


def load(p, d):
    try:
        return json.load(open(p, encoding='utf-8'))
    except (OSError, ValueError):
        return d


def read_of(eid, probe, verify):
    """آخر قراءة مسجّلة للسجل: (url, status, code, quote) أو None."""
    for src in (probe, verify):
        r = (src.get('results') or {}).get(eid)
        if not r:
            continue
        url = (r.get('url') or r.get('source') or '').strip()
        if not url.startswith('http'):
            continue
        return url, r.get('status'), r.get('code'), (r.get('quote') or r.get('reason') or '').strip()
    return None


def verdict(read, date):
    """بيرجّع dict بالحكم كامل، أو None لو القراءة مش كفاية."""
    url, status, code, quote = read
    verdict = _verdict(url, status, code, quote, date)
    if verdict:
        verdict['cost_reason'] = _guard(verdict['cost_reason'])
    return verdict


def _verdict(url, status, code, quote, date):
    if status == 'blocked':
        return {'cost_class': 'blocked_auto', 'cost_ar': PUBLIC_UNKNOWN,
                'cost_reason': 'الصفحة ردت %s — مفيش تأكيد للسعر (فُحص %s)' % (code or '؟', date),
                'cost_source': url, 'cost_evidence': None, 'cost_checked': date}
    if status == 'robots':
        return {'cost_class': 'blocked_auto', 'cost_ar': PUBLIC_UNKNOWN,
                'cost_reason': 'الصفحة بتمنع الفحص الآلي بالـrobots — مفيش تأكيد للسعر (فُحص %s)' % date,
                'cost_source': url, 'cost_evidence': None, 'cost_checked': date}
    if status in ('no_price', 'error'):
        ev = quote if quote and NO_PRICE_MARK not in quote else None
        return {'cost_class': 'no_price_listed', 'cost_ar': PUBLIC_UNKNOWN,
                'cost_reason': 'غير معلن — الصفحة اتقرت بتاريخ %s ومفيش فيها سعر مكتوب' % date,
                'cost_source': url, 'cost_evidence': ev[:140] if ev else None, 'cost_checked': date}
    return None


CLAIM = 'لا يوجد سعر معلن'


def _guard(reason):
    if CLAIM in (reason or ''):
        raise SystemExit('ممنوع «%s»: الحكم لازم يكون اعتراف («غير معلن») مش ادعاء' % CLAIM)
    return reason


def main(argv):
    root = [a for a in argv[1:] if not a.startswith('--')]
    root = root[0] if root else '.'
    date = '2026-12-28'
    if '--date' in argv:
        date = argv[argv.index('--date') + 1]
    apply = '--apply' in argv

    can = load(os.path.join(root, CANON), None)
    if can is None:
        print('مش لاقي %s' % CANON)
        return 1
    probe = load(os.path.join(root, PROBE), {})
    verify = load(os.path.join(root, VERIFY), {})

    counts = {'no_price_listed': 0, 'blocked_auto': 0}
    no_read = []
    for e in can.get('entries', []):
        v = (e.get('views') or {}).get('catalog') or {}
        if v.get('cost_class') not in (None, '', 'unknown'):
            continue
        read = read_of(e.get('eid'), probe, verify)
        if not read:
            no_read.append(e.get('eid'))
            continue
        got = verdict(read, date)
        if not got:
            no_read.append(e.get('eid'))
            continue
        v.update(got)
        counts[got['cost_class']] += 1

    total = sum(counts.values())
    print('أحكام مسنودة بقراءة: %d (لا يوجد سعر %d · ممنوع الفحص %d)'
          % (total, counts['no_price_listed'], counts['blocked_auto']))
    print('محتاج فحص (مفيش قراءة مسجّلة): %d — دول بيفضلوا unknown عن قصد' % len(no_read))
    if apply:
        json.dump(can, open(os.path.join(root, CANON), 'w', encoding='utf-8'),
                  ensure_ascii=False, indent=1)
        print('اتكتب في %s — شغّل gen_views بعدها' % CANON)
    else:
        print('(تجربة — استخدم --apply)')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
