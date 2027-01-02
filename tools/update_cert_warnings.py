#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""شهادة أمان منتهية = مشكلة للزائر، مش للفاحص.

الفحص اليومي بيشوف الشهادة منتهية على المواقع دي، ومعناه إن أي حد بيضغط على
الرابط من المكتبة هيتعرض لتحذير أمان قبل ما الصفحة تفتح. الحقيقة دي مكانها
بيانات المكتبة (ملاحظة على البطاقة)، مش بلاغ GitHub محدش بيقراه.

Idempotent: تشغيله أكتر من مرة بيسيب نفس النتيجة.
"""
import json

DATA = 'data/canonical.json'

# المواقع اللي شهادتها منتهية — اتأكدنا منها من تقرير الفحص (2026-12-25).
EXPIRED = {
    'https://mld.gov.eg/': 'وزارة التنمية المحلية',
    'https://naid.gov.eg/': 'الأكاديمية الوطنية لتكنولوجيا المعلومات للأشخاص ذوي الإعاقة',
    'https://www.psm.gov.eg/': 'دليل الخدمات العامة',
}

DETAIL = 'شهادة الموقع منتهية — المتصفح هيعرض تحذير أمان قبل ما الصفحة تفتح'
NOTE = 'شهادة أمان الموقع منتهية؛ هتشوف تحذير في المتصفح قبل ما الصفحة تفتح.'


def main():
    doc = json.load(open(DATA, encoding='utf-8'))
    changed = 0
    for e in doc['entries']:
        for view in (e.get('views') or {}).values():
            url = (view.get('url') or '').strip()
            if url not in EXPIRED:
                continue
            before = (view.get('link'), view.get('link_detail'), view.get('notes'), view.get('status3'))
            view['link'] = 'cert'
            # نفس سابقة LAW-0037/0040/0041: الحالة على البطاقة "قيد المراجعة"
            # عشان الزائر يشوف إن فيه حاجة مش طبيعية قبل ما يضغط.
            if view.get('status3') in (None, 'works', 'ok'):
                view['status3'] = 'review'
            view['link_detail'] = DETAIL
            notes = (view.get('notes') or '').rstrip()
            if NOTE not in notes:
                view['notes'] = (notes + ' ' + NOTE).strip()
            after = (view.get('link'), view.get('link_detail'), view.get('notes'), view.get('status3'))
            if before != after:
                changed += 1
                print('%s: %s' % (e['eid'], EXPIRED[url]))
    if changed:
        json.dump(doc, open(DATA, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        open(DATA, 'a', encoding='utf-8').write('\n')
    print('اتغيّر %d سجل' % changed)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
