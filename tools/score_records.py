#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تقييم الموارد: تصنيف مجانية بثمان حالات + درجة على عشرة معايير موزونة.

  python3 tools/score_records.py . --ids AI-0002,DEV-0048
  python3 tools/score_records.py . --ids AI-0002 --json
  python3 tools/score_records.py . --all          # يكتب data/scores.json لكل السجلات

القاعدة الحاكمة (قرار main ٢٩ ديسمبر، ومؤكَّدة ٣١ ديسمبر): **ممنوع درجة مخترعة.**
المعيار اللي مالوش دليل في السجل بيتسجّل «غير مقيس»، وبيتستثنى من المقام. الرقم
بيتعرض دايمًا كـ«س من ص مقيمة» — مثال: «٧٢ من ٨٥ مقيمة» — مش «٧٢ من ١٠٠»، لأن
الـ١٠٠ اللي فيها ١٥ نقطة مش مقيسة رقم كدب.

الوزنات (قرار main ٣١ ديسمبر): **وزنات البرومبت** — لأنه أحدث نص من محمد،
ووزنات ٢٩ ديسمبر كنا كتبناها بنفسنا قبل ما نشوفه:

  الموثوقية ٢٠ · جودة المحتوى ١٥ · القيمة المجانية ١٥ · سهولة الاستخدام ١٠ ·
  ملاءمة الجمهور العربي ١٠ · الخصوصية والأمان ١٠ · الاستمرارية ٥ ·
  وضوح الترخيص ٥ · توافق الهاتف ٥ · القيمة العملية ٥ = ١٠٠
"""
import argparse
import io
import json
import os
import sys

# الأوزان (المجموع ١٠٠) — جدول البرومبت، وهو الحاكم (main ٣١ ديسمبر).
W = {
    'reliability': 20, 'content': 15, 'free_value': 15, 'ease': 10, 'arabic': 10,
    'privacy': 10, 'continuity': 5, 'license': 5, 'mobile': 5, 'utility': 5,
}
LABEL = {
    'reliability': 'الموثوقية',
    'content': 'جودة المحتوى',
    'free_value': 'القيمة المجانية',
    'ease': 'سهولة الاستخدام',
    'arabic': 'ملاءمة الجمهور العربي',
    'privacy': 'الخصوصية والأمان',
    'continuity': 'الاستمرارية',
    'license': 'وضوح الترخيص',
    'mobile': 'توافق الهاتف',
    'utility': 'القيمة العملية',
}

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

    # ١ الموثوقية (٢٠): حالة الرابط + تصنيف الجهة. مفيش حالة معروفة = غير مقيس.
    st = rec.get('status3')
    if st not in ('works', 'review', 'recheck', 'down'):
        out['reliability'] = (None, W['reliability'], 'حالة الرابط مش معروفة')
    else:
        base = {'works': 16, 'review': 9, 'recheck': 8, 'down': 0}[st]
        accr = rec.get('accr')
        pts = min(20, base + (4 if accr else 0))
        ev = 'status3=%s' % st + (' · جهة معروفة: %s' % accr if accr else ' · مفيش تصنيف جهة')
        out['reliability'] = (pts, W['reliability'], ev)

    # ٢ جودة المحتوى (١٥) — حكم تحريري بمراجع مسمّى (ممنوع رقم من غير مراجع)
    cr = rec.get('content_review') or {}
    if cr.get('score') is not None and cr.get('reviewer') and cr.get('at'):
        out['content'] = (round(15 * float(cr['score']) / 100.0, 1), W['content'],
                          'مراجعة تحريرية: %s (%s)' % (cr['reviewer'], cr['at']))
    else:
        out['content'] = (None, W['content'], 'مفيش مراجعة تحريرية مسجّلة')

    # ٣ القيمة المجانية (١٥): من تصنيف المجانية المسجّل + دليله
    osi = ('MIT', 'Apache-2.0', 'GPL-3.0', 'BSD-3-Clause')
    has_cost_ev = bool(rec.get('cost_source') or rec.get('cost_evidence') or rec.get('cost_checked')
                       or (state == 'E' and (rec.get('license') in osi)))
    if state == 'U' or not has_cost_ev:
        out['free_value'] = (None, W['free_value'], 'مفيش دليل تكلفة مقروء (state=%s)' % state)
    else:
        pts = {'A': 15, 'B': 15, 'E': 15, 'F': 15, 'C': 13, 'D': 11, 'G': 3, 'H': 0}[state]
        out['free_value'] = (pts, W['free_value'], '%s — %s' % (COST_STATES[state], why_state))

    # ٤ سهولة الاستخدام (١٠) — مالهاش حقل بيانات
    out['ease'] = (None, W['ease'], 'مالهاش دليل مسجّل')

    # ٥ ملاءمة الجمهور العربي (١٠) — من لغة المورد المسجّلة
    lang = (rec.get('lang') or '').strip()
    if not lang or lang == 'unknown':
        out['arabic'] = (None, W['arabic'], 'اللغة غير مسجلة')
    else:
        pts = {'ar': 10, 'multi': 8, 'en': 2}.get(lang, 1)
        out['arabic'] = (pts, W['arabic'], 'lang=%s' % lang)

    # ٦ الخصوصية والأمان (١٠) — مالهاش فحص مسجّل (a11y_score مش خصوصية، ومش بنخلطهم)
    out['privacy'] = (None, W['privacy'], 'مفيش فحص خصوصية/أمان مسجّل للموقع')

    # ٧ الاستمرارية (٥): نسخة مؤرشفة + عمر الدومين (RDAP)
    evs = str(rec.get('evidence_status') or '')
    age = rec.get('domain_age_years')
    if age is not None and age >= 5 and evs == '200':
        out['continuity'] = (5, W['continuity'], 'دومين %s سنة + نسخة مؤرشفة' % age)
    elif evs == '200' or (age is not None and age >= 5):
        out['continuity'] = (3, W['continuity'], 'دليل واحد بس: %s'
                             % ('نسخة مؤرشفة' if evs == '200' else 'عمر دومين %s سنة' % age))
    elif evs in ('202', '204') or age is not None:
        out['continuity'] = (2, W['continuity'], 'دليل ضعيف (evidence_status=%s · age=%s)'
                             % (evs or '-', age))
    else:
        out['continuity'] = (None, W['continuity'], 'مفيش دليل استمرارية (لا أرشيف ولا عمر دومين)')

    # ٨ وضوح الترخيص (٥): شروط معلنة أو ترخيص متحقق
    if rec.get('terms'):
        out['license'] = (5, W['license'], 'شروط معلنة: %s' % str(rec['terms'])[:60])
    elif rec.get('license_note'):
        out['license'] = (3, W['license'], 'ملاحظة ترخيص بس')
    else:
        out['license'] = (None, W['license'], 'مفيش شروط معلنة')

    # ٩ توافق الهاتف (٥): قياس فعلي بيتعبّى من فحص، مش رأي
    m = rec.get('mobile_ok')
    out['mobile'] = ((None, W['mobile'], 'مالهاش قياس بعد') if m is None else
                     (5 if m else 0, W['mobile'],
                      'قياس ٣٩٠ بدون تمرير أفقي: %s' % ('سليم' if m else 'في تمرير')))

    # ١٠ القيمة العملية (٥) — حكم تحريري بمراجع مسمّى
    vr = rec.get('value_review') or {}
    if vr.get('score') is not None and vr.get('reviewer') and vr.get('at'):
        out['utility'] = (round(5 * float(vr['score']) / 100.0, 1), W['utility'],
                          'مراجعة تحريرية: %s (%s)' % (vr['reviewer'], vr['at']))
    else:
        out['utility'] = (None, W['utility'], 'مفيش مراجعة تحريرية مسجّلة')

    return state, why_state, out


def band(share):
    """الشريحة من نسبة المحصّل للوزن المقيس (مش من ١٠٠ مطلقة)."""
    if share >= 85:
        return 'استثنائي'
    if share >= 70:
        return 'مميز'
    if share >= 55:
        return 'جيد'
    if share >= 40:
        return 'مقبول'
    return 'ضعيف'


def card(eid, rec):
    state, why_state, rows = evaluate(rec)
    earned = sum(p for p, w, d in rows.values() if p is not None)
    avail = sum(w for p, w, d in rows.values() if p is not None)
    missing = [k for k, (p, w, d) in rows.items() if p is None]
    res = {
        'id': eid,
        'name': rec.get('name'),
        'sec': rec.get('sec'),
        'cost_state': state,
        'cost_label': COST_STATES[state],
        'cost_reason': why_state,
        'earned': round(earned, 1),
        'available_weight': avail,
        'missing': missing,
        'criteria': {k: {'label': LABEL[k], 'points': p, 'weight': w, 'evidence': d}
                     for k, (p, w, d) in rows.items()},
    }
    # الرقم بيتعرض «س من ص مقيمة» — مش منسوب لـ١٠٠ فيها معايير مش مقيسة.
    if avail == 0:
        res['score'] = None
        res['band'] = 'غير مقيس'
        res['display'] = 'غير مقيس'
    else:
        share = 100.0 * earned / avail
        res['share_pct'] = round(share)
        res['band'] = band(share)
        res['display'] = '%s من %s مقيمة' % (fmt(earned), fmt(avail))
    return res


AR = '٠١٢٣٤٥٦٧٨٩'


def fmt(n):
    """أرقام عربية-هندية في النص الظاهر — زي باقي الموقع."""
    if isinstance(n, float):
        s = ('%.1f' % n).rstrip('0').rstrip('.')
    else:
        s = str(n)
    return ''.join(AR[int(c)] if c.isdigit() else c for c in s)


def summary(cards):
    n = len(cards) or 1
    bands = {}
    by_sec = {}
    tot_earned = tot_avail = 0.0
    measured = [c for c in cards if c.get('score') is not None or c.get('available_weight')]
    for c in cards:
        bands[c['band']] = bands.get(c['band'], 0) + 1
        s = by_sec.setdefault(c.get('sec') or '—', {'count': 0, 'earned': 0.0, 'avail': 0.0})
        s['count'] += 1
        s['earned'] += c['earned']
        s['avail'] += c['available_weight']
        tot_earned += c['earned']
        tot_avail += c['available_weight']
    for s in by_sec.values():
        s['avg_earned'] = round(s['earned'] / s['count'], 1)
        s['avg_avail'] = round(s['avail'] / s['count'], 1)
    return {
        'count': len(cards),
        'measured_records': len(measured),
        'avg_earned': round(tot_earned / n, 1),
        'avg_available': round(tot_avail / n, 1),
        'bands': bands,
        'by_section': dict(sorted(by_sec.items(), key=lambda kv: -kv[1]['count'])),
    }


def write_all(root):
    canon = json.load(io.open(os.path.join(root, 'data/canonical.json'), encoding='utf-8'))
    cards = []
    for e in canon['entries']:
        c = (e.get('views') or {}).get('catalog')
        if c:
            cards.append(card(e['eid'], c))
    cards.sort(key=lambda c: (c['available_weight'] and -(c['earned'] / c['available_weight']),
                              c['id'] or ''))
    try:
        as_of = json.load(io.open(os.path.join(root, 'data/stats.json'), encoding='utf-8')).get('as_of')
    except (OSError, ValueError):
        as_of = None
    payload = {
        'generated': as_of,
        'method': ('وزنات البرومبت العشرة (قرار main ٣١ ديسمبر). المعيار اللي مالوش دليل '
                   'في السجل بيتسجّل غير مقيس وبيتشال من المقام — الرقم دايمًا '
                   '«محصّل من وزن مقيس»، مش منسوب لـ١٠٠.'),
        'weights': [{'key': k, 'label': LABEL[k], 'weight': w} for k, w in W.items()],
        'total_weight': sum(W.values()),
        'summary': summary(cards),
        'items': cards,
    }
    js = json.dumps(payload, ensure_ascii=False, indent=1) + '\n'
    p = os.path.join(root, 'data/scores.json')
    if '--check' in sys.argv:
        ok = os.path.exists(p) and io.open(p, encoding='utf-8').read() == js
        print('PASS scores up to date (%d records)' % len(cards) if ok
              else 'FAIL scores out of date — شغّل tools/score_records.py . --all')
        return 0 if ok else 1
    io.open(p, 'w', encoding='utf-8').write(js)
    s = payload['summary']
    print('wrote data/scores.json (%d records · متوسط %s من %s مقيمة · %s)'
          % (s['count'], fmt(s['avg_earned']), fmt(s['avg_available']),
             ' · '.join('%s %s' % (k, fmt(v)) for k, v in s['bands'].items())))
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('root', nargs='?', default='.')
    ap.add_argument('--ids', default='')
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()
    if a.all or a.check:
        return write_all(a.root)
    if not a.ids:
        print('محتاج --ids أو --all', file=sys.stderr)
        return 2
    canon = json.load(io.open(os.path.join(a.root, 'data/canonical.json'), encoding='utf-8'))
    recs = {e['eid']: e['views']['catalog'] for e in canon['entries']
            if e.get('views', {}).get('catalog')}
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
        print('الدرجة: %s · %s' % (c.get('display'), c['band']))
        for k, v in c['criteria'].items():
            pts = '—' if v['points'] is None else str(v['points'])
            print('  %-12s %s/%d  %s' % (v['label'], pts, v['weight'], v['evidence']))
    return 0


if __name__ == '__main__':
    sys.exit(main())
