#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تقييم الموارد: تصنيف مجانية بثمان حالات + درجة من ١٠٠ على عشرة معايير موزونة.

  python3 tools/score_records.py . --ids AI-0002,DEV-0048
  python3 tools/score_records.py . --ids AI-0002 --json

القاعدة الحاكمة (قرار main ٢٩ ديسمبر): **ممنوع درجة مخترعة.** المعيار اللي مالوش
دليل في السجل بيتسجّل «ناقص بيانات»، وبيتستثنى من المقام. الدرجة بتتحسب على
الوزن المتاح بس، ولو الوزن المتاح أقل من ٥٠ من ١٠٠ السجل بيتعلّم «غير مقيّم»
ومايتديش درجة خالص — لأن سجل من ١٠٠ مبني على ٤ معايير أسوأ من «غير مقيّم».
"""
import argparse
import io
import json
import os
import sys

# الأوزان (المجموع ١٠٠)
W = {
    'free': 20, 'content': 15, 'trust': 15, 'ease': 10, 'value': 10,
    'arabic': 10, 'mobile': 5, 'a11y': 5, 'longevity': 5, 'terms': 5,
}
MIN_COVERAGE = 50

# تصنيف المجانية: الحالة -> (اللابل، هل بتتحسب مورد مجاني)
COST_STATES = {
    'A': 'مجاني بالكامل',
    'B': 'مجاني بدون تسجيل',
    'C': 'مجاني مع تسجيل',
    'D': 'مجاني بحدود',
    'E': 'مفتوح المصدر',
    'F': 'مفتوح الوصول',
    'G': 'تجربة مجانية مؤقتة',
    'H': 'مدفوع',
    'U': 'غير محسوم',
}


def cost_state(rec):
    """يرجّع (الحالة، سبب) من حقول السجل. مفيش تخمين: لو الحقل مش بيقول، U."""
    cc = (rec.get('cost_class') or '').strip()
    card = (rec.get('card_required') or 'unknown').strip()
    lic = (rec.get('license') or '').strip()
    if cc == 'open_access':
        return 'F', 'cost_class=open_access'
    if cc == 'open_source' or lic in ('MIT', 'Apache-2.0', 'GPL-3.0', 'BSD-3-Clause'):
        return 'E', 'open source (license=%s)' % (lic or cc)
    if cc == 'free_limits':
        return 'D', 'cost_class=free_limits'
    if cc == 'free_signup':
        return 'C', 'cost_class=free_signup'
    if cc == 'trial':
        return 'G', 'cost_class=trial'
    if cc == 'paid' or rec.get('cost') == 'paid':
        return 'H', 'cost=paid'
    if cc == 'free' or rec.get('cost') == 'free':
        if card == 'no':
            return 'B', 'مجاني + card_required=no'
        if card == 'yes':
            return 'C', 'مجاني + card_required=yes'
        return 'A', 'مجاني (التسجيل غير محسوم)'
    return 'U', 'cost_class=%s / cost=%s' % (cc or '-', rec.get('cost') or '-')


def evaluate(rec):
    """يرجّع dict: كل معيار -> (النقاط أو None، الوزن، الدليل/السبب)."""
    out = {}
    state, why_state = cost_state(rec)

    # ١ المجانية الفعلية
    osi = ('MIT', 'Apache-2.0', 'GPL-3.0', 'BSD-3-Clause')
    has_cost_ev = bool(rec.get('cost_source') or rec.get('cost_evidence') or rec.get('cost_checked')
                       or (state == 'E' and (rec.get('license') in osi)))
    if state == 'U' or not has_cost_ev:
        out['free'] = (None, W['free'], 'مفيش دليل تكلفة مقروء (state=%s)' % state)
    else:
        pts = {'A': 20, 'B': 20, 'E': 20, 'F': 20, 'C': 17, 'D': 14, 'G': 4, 'H': 0}[state]
        out['free'] = (pts, W['free'], '%s — %s' % (COST_STATES[state], why_state))

    # ٢ جودة المحتوى — مالوش حقل في البيانات
    out['content'] = (None, W['content'], 'مالهاش حقل في السجل (محتاج مراجعة بشرية للمحتوى)')

    # ٣ الموثوقية
    st = rec.get('status3')
    if st not in ('works', 'review', 'recheck', 'down'):
        out['trust'] = (None, W['trust'], 'حالة الرابط مش معروفة')
    else:
        base = {'works': 12, 'review': 7, 'recheck': 6, 'down': 0}[st]
        accr = rec.get('accr')
        pts = min(15, base + (3 if accr else 0))
        ev = 'status3=%s' % st + (' · جهة معروفة: %s' % accr if accr else ' · مفيش تصنيف جهة')
        out['trust'] = (pts, W['trust'], ev)

    # ٤ سهولة الاستخدام
    out['ease'] = (None, W['ease'], 'مالهاش دليل مسجّل')
    # ٥ القيمة العملية
    out['value'] = (None, W['value'], 'مالهاش دليل مسجّل')

    # ٦ دعم العربية
    lang = (rec.get('lang') or '').strip()
    if not lang:
        out['arabic'] = (None, W['arabic'], 'اللغة غير مسجلة')
    else:
        pts = {'ar': 10, 'multi': 8, 'en': 2}.get(lang, 1)
        out['arabic'] = (pts, W['arabic'], 'lang=%s' % lang)

    # ٧ العمل على الهاتف
    out['mobile'] = (None, W['mobile'], 'مالهاش دليل مسجّل')
    # ٨ سهولة الوصول
    out['a11y'] = (None, W['a11y'], 'مالهاش دليل مسجّل')

    # ٩ الاستمرارية (نسخة مؤرشفة = دليل إن المحتوى مش هيضيع)
    evs = str(rec.get('evidence_status') or '')
    if evs == '200':
        out['longevity'] = (5, W['longevity'], 'نسخة مؤرشفة متاحة (evidence_status=200)')
    elif evs in ('202', '204'):
        out['longevity'] = (3, W['longevity'], 'نسخة مؤرشفة ضعيفة (evidence_status=%s)' % evs)
    else:
        out['longevity'] = (None, W['longevity'], 'مفيش نسخة مؤرشفة')

    # ١٠ وضوح الشروط
    if rec.get('terms'):
        out['terms'] = (5, W['terms'], 'شروط معلنة: %s' % str(rec['terms'])[:60])
    elif rec.get('license_note'):
        out['terms'] = (3, W['terms'], 'ملاحظة ترخيص بس')
    else:
        out['terms'] = (None, W['terms'], 'مفيش شروط معلنة')

    return state, why_state, out


def band(score):
    if score >= 90:
        return 'استثنائي'
    if score >= 80:
        return 'مميز'
    if score >= 70:
        return 'جيد جدًا'
    if score >= 60:
        return 'مقبول'
    return 'أقل من ٦٠ — مايتضافش إلا بسبب'


def card(eid, rec):
    state, why_state, rows = evaluate(rec)
    earned = sum(p for p, w, d in rows.values() if p is not None)
    avail = sum(w for p, w, d in rows.values() if p is not None)
    missing = [k for k, (p, w, d) in rows.items() if p is None]
    res = {
        'id': eid,
        'name': rec.get('name'),
        'cost_state': state,
        'cost_label': COST_STATES[state],
        'cost_reason': why_state,
        'earned': earned,
        'available_weight': avail,
        'coverage_pct': round(avail),
        'criteria': {k: {'points': p, 'weight': w, 'evidence': d} for k, (p, w, d) in rows.items()},
        'missing': missing,
    }
    if avail < MIN_COVERAGE:
        res['score'] = None
        res['band'] = 'غير مقيّم (الوزن المتاح %d من ١٠٠)' % avail
    else:
        score = round(earned * 100.0 / avail)
        res['score'] = score
        res['band'] = band(score)
        res['partial'] = avail < 100
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('root', nargs='?', default='.')
    ap.add_argument('--ids', required=True)
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()
    canon = json.load(io.open(os.path.join(a.root, 'data/canonical.json'), encoding='utf-8'))
    recs = {e['eid']: e['views']['catalog'] for e in canon['entries'] if e.get('views', {}).get('catalog')}
    ids = [x.strip() for x in a.ids.split(',') if x.strip()]
    out = []
    for eid in ids:
        if eid not in recs:
            print('مش موجود: %s' % eid, file=sys.stderr)
            continue
        out.append(card(eid, recs[eid]))
    if a.json:
        print(json.dumps(out, ensure_ascii=False, indent=1))
        return 0
    for c in out:
        print('=' * 60)
        print('%s — %s' % (c['id'], c['name']))
        print('التصنيف: %s (%s) · السبب: %s' % (c['cost_state'], c['cost_label'], c['cost_reason']))
        print('الدرجة: %s · %s' % (c['score'] if c['score'] is not None else '—', c['band']))
        print('الوزن المتاح: %d/100 · المحصّل: %d' % (c['available_weight'], c['earned']))
        for k, v in c['criteria'].items():
            pts = '—' if v['points'] is None else str(v['points'])
            print('  %-10s %s/%d  %s' % (k, pts, v['weight'], v['evidence']))
    return 0


if __name__ == '__main__':
    sys.exit(main())
