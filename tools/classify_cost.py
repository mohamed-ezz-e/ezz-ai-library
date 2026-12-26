#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يصنّف نوع المجانية على ٩ فئات من الأدلة الموجودة في السجل نفسه.

القاعدة: مفيش تخمين. التصنيف بيتحسب من حقول موجودة (license/license_spdx،
rights/rights_code، terms، notes، accr) — واللي مفيش عليه دليل بيفضل
`unknown` وبيتكتب في data/cost_review.json كقائمة عمل للفحص اليدوي.

  python3 tools/classify_cost.py .            # تقرير فروق فقط (مفيش كتابة في canonical)
  python3 tools/classify_cost.py . --apply    # يكتب cost_class في canonical + قائمة المراجعة
"""
import json
import os
import re
import sys

OSS = ('mit', 'apache', 'gpl', 'agpl', 'lgpl', 'bsd', 'mpl', 'isc', 'unlicense', 'cc0')
TRIAL = ('تجربة مجانية', 'تجربة لمدة', 'free trial', 'نسخة تجريبية')
SIGNUP = ('تسجيل', 'حساب', 'sign up', 'signup', 'register', 'account')
NEG_SIGNUP = ('بدون تسجيل', 'لا تسجيل', 'بدون حساب', 'لا يحتاج تسجيل', 'من غير تسجيل', 'بدون إنشاء حساب')
LIMITS = ('كريديت', 'credit', 'رصيد', 'علامة مائية', 'watermark', 'حد أقصى', 'حدود', 'محدود')
EGYPT = ('مصر', 'مصري')
STUDENTS = ('طالب', 'طلاب', 'جامعة', 'جامعات', 'مؤسسة تعليمية', 'student')


def norm(s):
    return (s or '').lower()


def classify(c):
    """يرجّع (الفئة, الدليل) — أو ('unknown', None) لو مفيش دليل كافي."""
    lic = norm(c.get('license_spdx') or c.get('license'))
    rights_code = norm(c.get('rights_code'))
    rights = norm(c.get('rights'))
    text = norm(c.get('terms')) + ' ' + norm(c.get('notes'))
    cost = c.get('cost')
    kind = norm(c.get('type'))

    # ١) مفتوح المصدر: ترخيص برمجي معروف
    if any(k in lic for k in OSS) and 'cc0' not in lic:
        return 'open_source', 'license=%s' % lic
    # ٢) مفتوح الوصول: ملك عام أو محتوى مفتوح
    if rights_code == 'pd' or 'ملك عام' in rights or 'public domain' in lic:
        return 'open_access', 'rights_code=%s' % (rights_code or rights)
    # ٢.٥) مدفوع للمقارنة — قبل أي إشارة مجانية، عشان سجل مدفوع مايتحوّلش لمجاني
    if cost == 'paid':
        return 'paid', 'cost=paid'
    # ٣) تجربة مؤقتة
    if any(k in text for k in TRIAL):
        return 'trial', 'terms/notes'
    # ٤) مجاني بحدود واضحة
    if any(k in text for k in LIMITS):
        return 'free_limits', 'terms/notes'
    # ٥) مجاني بالتسجيل — بس لو مفيش نفي صريح («بدون تسجيل» ≠ تسجيل)
    needs_signup = any(k in text for k in SIGNUP) and not any(k in text for k in NEG_SIGNUP)
    if needs_signup:
        return 'free_signup', 'terms/notes/card'
    # ٧) شروط مصرية أو طلابية
    if cost == 'conditional':
        if any(k in text for k in EGYPT):
            return 'free_egypt', 'terms/notes'
        if any(k in text for k in STUDENTS):
            return 'free_students', 'terms/notes'
        return 'unknown', None
    # ٨) مجاني بالكامل — لازم دليل نصي. غياب القيود من سجلاتنا مش دليل على
    # غيابها: cost=free لوحده إعادة كتابة للسؤال، مش دليل. من غير نص → unknown.
    if cost == 'free' and text.strip():
        return 'free', 'terms/notes'
    # ٩) free_partial / unknown من غير دليل
    return 'unknown', None


def main(argv):
    root = [a for a in argv[1:] if not a.startswith('--')]
    root = root[0] if root else '.'
    apply_ = '--apply' in argv
    p = os.path.join(root, 'data', 'canonical.json')
    d = json.load(open(p, encoding='utf-8'))
    counts, moves, review = {}, {}, []
    for e in d['entries']:
        c = e['views'].get('catalog')
        if not c:
            continue
        cls, ev = classify(c)
        counts[cls] = counts.get(cls, 0) + 1
        old = c.get('cost')
        moves[(old, cls)] = moves.get((old, cls), 0) + 1
        if cls == 'unknown':
            review.append({'id': c.get('id'), 'name': c.get('name'), 'url': c.get('url'),
                           'sec': c.get('sec'), 'cost': old})
        if apply_:
            c['cost_class'] = cls
            if ev:
                c['cost_class_evidence'] = ev
    print('== التصنيف الجديد (٩ فئات + unknown) ==')
    for k, v in sorted(counts.items(), key=lambda x: -x[1]):
        print('  %-14s %5d' % (k, v))
    print('== من القديم للجديد ==')
    for (o, n), v in sorted(moves.items(), key=lambda x: -x[1]):
        print('  %-14s → %-14s %5d' % (o, n, v))
    print('قائمة الفحص اليدوي: %d سجل' % len(review))
    if apply_:
        json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        json.dump({'generated': __import__('datetime').date.today().isoformat(),
                   'note': 'سجلات نوع مجانيتها مش متحدد من دليل موجود — محتاجة فحص يدوي.',
                   'count': len(review), 'items': review},
                  open(os.path.join(root, 'data', 'cost_review.json'), 'w', encoding='utf-8'),
                  ensure_ascii=False, indent=1)
        print('اتكتب cost_class + data/cost_review.json')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
