#!/usr/bin/env python3
"""حكم صريح للسجلات اللي سعرها مش معروف — بدل ما تفضل unknown للأبد.

قاعدة ٢٧ ديسمبر ٢٠٢٦: دورات التكلفة اتقفلت بعد إصابة ٠٪ في ٣ دورات متتالية.
كل سجل متبقي بياخد حكم مكتوب، وممنوع يتكتب «مجاني» لأي سجل مش متحقق إنه مجاني.

  لا يوجد سعر معلن — فُحص بتاريخ <التاريخ>     (الصفحة اتقرت ومفيش فيها سعر)
  ممنوع الفحص الآلي — مفيش تأكيد للسعر         (403/429/503/robots)

الاستخدام: python3 tools/cost_verdicts.py . [--date YYYY-MM-DD] [--apply]
"""
import json
import sys

CAT = 'catalog/data/catalog.json'
CANON = 'data/canonical.json'
BLOCKED_HINTS = ('503', '502', '429', '403', 'محجوب', 'robots', 'ممنوع')


def is_blocked(reason):
    r = (reason or '').lower()
    return any(h in r for h in BLOCKED_HINTS)


def verdict(reason, date):
    if is_blocked(reason):
        return ('blocked_auto', 'ممنوع الفحص الآلي',
                'الصفحة بتمنع الفحص الآلي — مفيش تأكيد للسعر (فُحص %s)' % date)
    return ('no_price_listed', 'لا يوجد سعر معلن',
            'لا يوجد سعر معلن — فُحص بتاريخ %s' % date)


def main(argv):
    date = '2026-12-27'
    if '--date' in argv:
        date = argv[argv.index('--date') + 1]
    apply = '--apply' in argv

    canon = json.load(open(CANON, encoding='utf-8'))
    counts = {'no_price_listed': 0, 'blocked_auto': 0}
    for e in canon.get('entries', []):
        v = (e.get('views') or {}).get('catalog') or {}
        if v.get('cost') != 'unknown':
            continue
        cls, ar, reason = verdict(v.get('cost_reason'), date)
        v['cost_class'] = cls
        v['cost_ar'] = ar
        v['cost_reason'] = reason
        v['cost_checked'] = date
        counts[cls] += 1
    print('سجلات اتكتب لها حكم: %d (لا يوجد سعر %d · ممنوع الفحص %d)'
          % (sum(counts.values()), counts['no_price_listed'], counts['blocked_auto']))
    if apply:
        json.dump(canon, open(CANON, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('اتكتب في %s — شغّل gen_views بعدها' % CANON)
    else:
        print('(تجربة — استخدم --apply)')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
