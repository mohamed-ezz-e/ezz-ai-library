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

    # ٢ جودة المحتوى — حكم تحريري بمراجع مسمّى (ممنوع رقم من غير مراجع)
    cr = rec.get('content_review') or {}
    if cr.get('score') is not None and cr.get('reviewer') and cr.get('at'):
        out['content'] = (round(15 * float(cr['score']) / 100.0, 1), W['content'],
                          'مراجعة تحريرية: %s (%s)' % (cr['reviewer'], cr['at']))
    else:
        out['content'] = (None, W['content'], 'مفيش مراجعة تحريرية مسجّلة')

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

    # ٧ و٨: قياس فعلي (بيتعبّى من فحص، مش رأي)
    m = rec.get('mobile_ok')
    out['mobile'] = (None, W['mobile'], 'مالهاش قياس بعد') if m is None else (
        5 if m else 0, W['mobile'], 'قياس ٣٩٠ بدون تمرير أفقي: %s' % ('سليم' if m else 'في تمرير'))
    a = rec.get('a11y_score')
    out['a11y'] = (None, W['a11y'], 'مالهاش فحص بعد') if a is None else (
        round(5 * float(a) / 100.0, 1), W['a11y'], 'فحص إتاحة %s/١٠٠' % a)
    # ٥ القيمة العملية — حكم تحريري بمراجع مسمّى
    vr = rec.get('value_review') or {}
    if vr.get('score') is not None and vr.get('reviewer') and vr.get('at'):
        out['value'] = (round(10 * float(vr['score']) / 100.0, 1), W['value'],
                        'مراجعة تحريرية: %s (%s)' % (vr['reviewer'], vr['at']))
    else:
        out['value'] = (None, W['value'], 'مفيش مراجعة تحريرية مسجّلة')

    # ٦ دعم العربية
    lang = (rec.get('lang') or '').strip()
    if not lang:
        out['arabic'] = (None, W['arabic'], 'اللغة غير مسجلة')
    else:
        pts = {'ar': 10, 'multi': 8, 'en': 2}.get(lang, 1)
        out['arabic'] = (pts, W['arabic'], 'lang=%s' % lang)

    # ٧ و٨ اتحسبوا فوق من القياس

    # ٩ الاستمرارية (نسخة مؤرشفة = دليل إن المحتوى مش هيضيع)
    # الاستمرارية = عمر الدومين (RDAP) + أثر تحديث حديث (نسخة مؤرشفة).
    evs = str(rec.get('evidence_status') or '')
    age = rec.get('domain_age_years')
    if age is not None and age >= 5 and evs == '200':
        out['longevity'] = (5, W['longevity'], 'دومين %s سنة + نسخة مؤرشفة' % age)
    elif evs == '200' or (age is not None and age >= 5):
        out['longevity'] = (3, W['longevity'], 'دليل واحد بس: %s' % ('نسخة مؤرشفة' if evs == '200' else 'عمر دومين %s سنة' % age))
    elif evs in ('202', '204') or age is not None:
        out['longevity'] = (2, W['longevity'], 'دليل ضعيف (evidence_status=%s · age=%s)' % (evs or '-', age))
    else:
        out['longevity'] = (None, W['longevity'], 'مفيش دليل استمرارية (لا أرشيف ولا عمر دومين)')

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


# عتبات العرض (قرار main ٢٩ ديسمبر): الوزن المتاح بيحدد شكل الرقم، مش قيمته.
def tier_of(avail):
    if avail >= 70:
        return 'كامل'        # رقم عادي
    if avail >= 50:
        return 'مبدئي'       # رقم + تعليم واضح
    return 'غير مقيّم بعد'   # مفيش رقم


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
    tier = tier_of(avail)
    res['tier'] = tier
    if tier == 'غير مقيّم بعد':
        res['score'] = None
        res['band'] = 'غير مقيّم بعد (الوزن المتاح %d من ١٠٠)' % avail
    else:
        score = round(earned * 100.0 / avail)
        res['score'] = score
        res['band'] = band(score)
        if tier == 'مبدئي':
            res['label'] = 'مبدئي — مبني على %d٪ من المعايير' % avail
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
