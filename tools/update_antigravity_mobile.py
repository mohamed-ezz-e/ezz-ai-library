#!/usr/bin/env python3
"""Update the existing Google Antigravity card (DEV-0101) with the mobile app facts.

  python3 tools/update_antigravity_mobile.py

Idempotent: rewrites the description of DEV-0101 in both views from the official
docs (antigravity.google/blog/antigravity-mobile, /docs/mobile/overview,
/docs/remote-agents, /pricing), checked 2026-12-22.
"""
import json

CANON = 'data/canonical.json'
EID = 'DEV-0101'

DESC = ('منصة تطوير بالوكلاء من جوجل: تطبيق وطرفية وإضافات للمحررات، ووكلاء بيشتغلوا في الخلفية '
        'ويستخدموا المتصفح. الخطة الأساسية ٠ دولار بحصة وكلاء أسبوعية. من ٢١ ديسمبر ٢٠٢٦ بقى فيه '
        'تطبيق موبايل رسمي لأندرويد وiOS وiPadOS (أندرويد ١٤+ وiOS 26+)، وRemote Agents متاحة '
        'لكل حسابات جوجل الشخصية بما فيها المجانية مع حصة أساسية بتتجدد أسبوعيًا (Pro وUltra '
        'حصة أعلى). التطبيق مش متاح في الاتحاد الأوروبي وبريطانيا وسويسرا.')


def main():
    canon = json.load(open(CANON, encoding='utf-8'))
    hit = None
    for e in canon['entries']:
        if e['eid'] == EID:
            hit = e
            break
    if not hit:
        raise SystemExit('entry %s not found' % EID)
    for view in ('catalog', 'library'):
        rec = hit['views'].get(view)
        if not rec:
            continue
        rec['desc' if view == 'catalog' else 'd'] = DESC
        if view == 'catalog':
            rec['checked'] = '2026-12-22'
        else:
            rec['v'] = '2026-12-22'
    open(CANON, 'w', encoding='utf-8').write(json.dumps(canon, ensure_ascii=False, indent=1))
    print('updated %s: mobile app + Remote Agents on Free + EEA/UK/CH exclusion' % EID)


if __name__ == '__main__':
    main()
