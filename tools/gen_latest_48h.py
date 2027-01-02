#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""data/latest-48h.json — أحدث دفعة إضافات في المكتبة كملف JSON ثابت.

المستهلك (وكيل الجودة، أي أتمتة، أي حد عايز يتابع) بيقرأ مسار واحد ثابت بدل
ما يفتح الصفحات: id · name · description · official_url · added_at.

الملف مشتق من data/canonical.json بس. النافذة بتتحسب من أحدث تاريخ إضافة في
البيانات (زي new/index.html) عشان الناتج يبقى حتمي في أي يوم — بوابة
canonical-drift بتقارن الملف بالبيانات في كل push، وساعة الخادم كانت هتخليها
تفشل بكرة من غير أي تغيير في الداتا.

Usage (repo root):
  python3 tools/gen_latest_48h.py            # write data/latest-48h.json
  python3 tools/gen_latest_48h.py --check    # compare only, exit 1 on drift
"""
import json
import os
import sys
from datetime import date, datetime, timedelta, timezone

OUT = os.path.join('data', 'latest-48h.json')
# الإضافة مسجلة بتاريخ يوم مش بساعة، فالنافذة = أحدث تاريخ إضافة + اليوم اللي
# قبله. مفيش ادعاء «٤٨ ساعة» في الملف: الرقم ده نافذة مش موجودة في الداتا —
# الملف بيقول «أحدث دفعة» وبيذكر تاريخي النافذة صراحةً.
DAYS = 2


def build(root):
    canon = json.load(open(os.path.join(root, 'data', 'canonical.json'), encoding='utf-8'))

    rows = []
    for e in canon['entries']:
        v = e.get('views') or {}
        c = v.get('catalog') or {}
        lr = v.get('library') or {}
        added = c.get('added') or lr.get('v')
        if not added:
            continue
        rows.append((added, e, c, lr))

    anchor = max((r[0] for r in rows), default=date.today().isoformat())
    anchor_d = date.fromisoformat(anchor)
    start = (anchor_d - timedelta(days=DAYS - 1)).isoformat()

    out = []
    for added, e, c, lr in rows:
        if added < start:
            continue
        # has_page: صفحة /r/ بتتولد للسجلات اللي ليها عرض في المكتبة بس.
        # السجلات اللي في الفهرس لوحده مالهاش صفحة، فلينك /r/<id> بيرجّع ٤٠٤
        # (٧ كروت على /latest كانت كده — ٣٠ ديسمبر ٢٠٢٦). البطاقة لازم تعرف
        # قبل ما ترسم، و`sec` عشان تقدر تشاور على مكانها في الفهرس.
        eid = e.get('eid') or c.get('id') or lr.get('id')
        out.append({
            'id': eid,
            'name': c.get('name') or lr.get('n'),
            'description': c.get('desc') or lr.get('d'),
            'official_url': c.get('url') or lr.get('u') or c.get('source_url'),
            'added_at': added,
            'has_page': bool(lr),
            'sec': (c.get('sec') or '').lower(),
        })
    out.sort(key=lambda r: (r['added_at'], r['id'] or ''), reverse=True)

    return {
        'generated_at': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'label': 'أحدث دفعة',
        'window': {'from': start, 'to': anchor},
        'count': len(out),
        'records': out,
    }


def main(argv):
    root = argv[1] if len(argv) > 1 and not argv[1].startswith('-') else '.'
    check = '--check' in argv
    data = build(root)
    text = json.dumps(data, ensure_ascii=False, indent=1) + '\n'
    path = os.path.join(root, OUT)
    if check:
        cur = open(path, encoding='utf-8').read() if os.path.exists(path) else ''
        try:
            cur_obj = json.loads(cur)
            cur_obj.pop('generated_at', None)
        except Exception:
            cur_obj = None
        cmp_obj = dict(data)
        cmp_obj.pop('generated_at', None)
        if cur_obj != cmp_obj:
            print('DIFFERS  %s — run python3 tools/gen_latest_48h.py' % OUT)
            return 1
        print('PASS  %s مطابق للبيانات (%d سجل، %s → %s)'
              % (OUT, data['count'], data['window']['from'], data['window']['to']))
        return 0
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)
    print('wrote %s with %d records (%s → %s)'
          % (OUT, data['count'], data['window']['from'], data['window']['to']))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
