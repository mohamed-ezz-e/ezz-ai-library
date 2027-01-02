#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تقييم السجل من ١٠٠ — محسوب من حقول مسجّلة، ومش بيتحسب لو البيانات ناقصة.

قرار main (٣١ ديسمبر ٢٠٢٦):
  · ستة معايير بس بتدخل الحساب، والأربعة الباقية بتتعرض كحقول ومش بتدخل.
  · **معيار بلا بيانات ≠ صفر نقاط.** السجل اللي معيار من الستة مالوش بيانات
    بيطلع «غير محسوب» — لأن رقم ناقص بيقول للزائر إنه حساب دقيق وهو مش دقيق.
  · البطاقة بتعرض التفصيل (كل معيار وكام خد) مش الرقم بس.

الأوزان: الموثوقية ٣٠ · جودة المحتوى ٢٠ · القيمة المجانية ٢٠ ·
ملاءمة الجمهور العربي ١٥ · وضوح الترخيص ١٠ · استمرارية الرابط ٥ = ١٠٠

    python3 tools/score_items.py .            # يكتب score + score_state + score_parts
    python3 tools/score_items.py . --dry-run  # يعرض التوزيع بدون كتابة
    python3 tools/score_items.py --selftest
"""
import datetime
import json
import os
import sys

TODAY = None

WEIGHTS = {
    'reliability': 30,
    'content': 20,
    'free': 20,
    'arabic': 15,
    'license': 10,
    'link_continuity': 5,
}
LABELS = {
    'reliability': 'الموثوقية',
    'content': 'جودة المحتوى',
    'free': 'القيمة المجانية',
    'arabic': 'ملاءمة الجمهور العربي',
    'license': 'وضوح الترخيص',
    'link_continuity': 'استمرارية الرابط',
}
# (٢ يناير ٢٠٢٧، main — قرار المستخدم) جدول تصنيف نوع الجهة: ٣٨٥ سجل كانوا
# «غير محسوب» لأن نوعهم برّه القوائم. الصفوف المتأكدة بس اللي اتضافت؛ أي نوع
# مش متأكد (مقال · مصدر · فرصة عمل · معلومات صحية · كتاب …) سايب «غير محسوب»
# زي ما هو — التخمين في درجة معروضة للزائر ممنوع.
AUTH_HIGH = ('جهة رسمية', 'جهة حكومية', 'جهة دولية', 'معيار', 'معهد', 'منحة',
             'كتاب مدرسي رسمي', 'نص قانوني', 'مصدر تشريعي')
AUTH_MID = ('جامعة', 'مؤسسة', 'منظمة', 'مبادرة', 'مرجع', 'صحافة', 'بيانات',
            'دورية علمية', 'مجموعة متحف رقمية', 'برنامج دراسات عليا')
AUTH_LOW = ('منصة', 'أداة', 'دليل', 'مقرر', 'مكتبة', 'خدمة',
            'دورة', 'عمل أدبي', 'برنامج', 'قالب', 'إنتاجية ومكتبية', 'موقع',
            'تدريب تسويقي', 'تدريب أمني', 'وسائل تعليمية', 'ألعاب تعليمية',
            'شطرنج أونلاين', 'شرح ودروس')
COST_STATE_PTS = {'A': 20, 'B': 14, 'C': 10, 'D': 6, 'E': 4, 'F': 2, 'H': 0, 'U': None}
LINK_PTS = {'works': 5, 'manual': 4, 'cert': 4, 'recheck': 3, 'review': 2, 'down': 0}


def _days_since(date_str):
    if not date_str:
        return None
    try:
        d = datetime.date.fromisoformat(str(date_str)[:10])
    except ValueError:
        return None
    return (TODAY - d).days


def _txt(rec, *keys):
    for k in keys:
        v = rec.get(k)
        if isinstance(v, str) and v.strip():
            return v.strip()
    return ''


def score_record(rec):
    """يرجّع (total|None, grade|None, parts, reasons).

    total=None معناها «غير محسوب»، وreasons بتقول أي معيار ناقص إيه بالظبط.
    """
    parts, reasons = {}, []

    # ١) الموثوقية (٣٠) = الجهة ١٢ + الدليل ١٢ + التير ٦
    t = _txt(rec, 'type')
    if any(k in t for k in AUTH_HIGH):
        auth = 12
    elif any(k in t for k in AUTH_MID):
        auth = 8
    elif any(k in t for k in AUTH_LOW):
        auth = 4
    else:
        auth = None
    eu, ee = _txt(rec, 'evidence_url'), _txt(rec, 'evidence_excerpt')
    ev = 12 if (eu and ee) else 6 if eu else 0
    tier = _txt(rec, 'tier')
    # (٢ يناير ٢٠٢٧، main) 'verified' هنا معناها حالة الرابط، مش تصنيف الدليل —
    # فالقيمة اتسمّت 'link-ok' عشان الكلمة مايبقاش ليها معنيين.
    tier_pts = 6 if tier == 'link-ok' else 3 if tier in ('checked', 'legal-library') else 0
    if auth is None:
        reasons.append('الموثوقية: نوع الجهة غير مسجّل')
        parts['reliability'] = {'earned': 0, 'weight': WEIGHTS['reliability'], 'state': 'missing'}
    else:
        parts['reliability'] = {'earned': auth + ev + tier_pts,
                                'weight': WEIGHTS['reliability'], 'state': 'scored'}

    # ٢) جودة المحتوى (٢٠) = وصف ٨ + وسوم ٤ + ترخيص موضّح ٤ + حقول أساسية ٤
    desc = _txt(rec, 'desc')
    q = 8 if len(desc) >= 120 else 4 if len(desc) >= 60 else 0
    tags = rec.get('tags') or []
    q += 4 if (isinstance(tags, list) and len(tags) >= 3) else 0
    q += 4 if _txt(rec, 'license_note') else 0
    core = [k for k in ('name', 'desc', 'url', 'sub', 'country_ar', 'lang_ar') if _txt(rec, k)]
    q += 4 if len(core) >= 5 else 2 if len(core) >= 3 else 0
    parts['content'] = {'earned': q, 'weight': WEIGHTS['content'], 'state': 'scored'}

    # ٣) القيمة المجانية (٢٠) — من حالة التكلفة المسجّلة، مش من كلمة
    cs = _txt(rec, 'cost_state').upper()[:1]
    if cs and cs in COST_STATE_PTS and COST_STATE_PTS[cs] is not None:
        parts['free'] = {'earned': COST_STATE_PTS[cs], 'weight': WEIGHTS['free'], 'state': 'scored'}
    else:
        parts['free'] = {'earned': 0, 'weight': WEIGHTS['free'], 'state': 'missing'}
        reasons.append('القيمة المجانية: حالة التكلفة مش مسجّلة')

    # ٤) ملاءمة الجمهور العربي (١٥) = اللغة ١٠ + بلد ٥
    lang = _txt(rec, 'lang_ar')
    if lang:
        lp = 10 if 'عربي' in lang and 'مترجم' not in lang else 7 if 'مترجم' in lang else 5
        cp = 5 if _txt(rec, 'country_ar') else 0
        parts['arabic'] = {'earned': lp + cp, 'weight': WEIGHTS['arabic'], 'state': 'scored'}
    else:
        parts['arabic'] = {'earned': 0, 'weight': WEIGHTS['arabic'], 'state': 'missing'}
        reasons.append('ملاءمة الجمهور العربي: لغة المورد مش مسجّلة')

    # ٥) وضوح الترخيص (١٠)
    lic, note = _txt(rec, 'license'), _txt(rec, 'license_note')
    if lic:
        parts['license'] = {'earned': 10 if note else 6, 'weight': WEIGHTS['license'], 'state': 'scored'}
    else:
        parts['license'] = {'earned': 0, 'weight': WEIGHTS['license'], 'state': 'missing'}
        reasons.append('وضوح الترخيص: الترخيص مش مسجّل')

    # ٦) استمرارية الرابط (٥) — الرابط شغال، مش الجهة مستمرة
    st = _txt(rec, 'status3') or _txt(rec, 'link')
    if st in LINK_PTS:
        parts['link_continuity'] = {'earned': LINK_PTS[st], 'weight': WEIGHTS['link_continuity'], 'state': 'scored'}
    else:
        parts['link_continuity'] = {'earned': 0, 'weight': WEIGHTS['link_continuity'], 'state': 'missing'}
        reasons.append('استمرارية الرابط: حالة الرابط مش مسجّلة')

    if any(p['state'] == 'missing' for p in parts.values()):
        return None, None, parts, reasons

    total = sum(p['earned'] for p in parts.values())
    grade = 'ممتاز' if total >= 90 else 'جيد جدًا' if total >= 75 else 'مقبول' if total >= 50 else 'ضعيف'
    return total, grade, parts, reasons


def apply(canon):
    changed = computed = 0
    for e in canon.get('entries', []):
        for view in ('catalog', 'library'):
            rec = e.get('views', {}).get(view)
            if not rec:
                continue
            total, grade, parts, reasons = score_record(rec)
            new_state = 'computed' if total is not None else 'not_computed'
            if (rec.get('score') != total or rec.get('grade_ar') != grade
                    or rec.get('score_parts') != parts or rec.get('score_state') != new_state
                    or rec.get('score_missing') != reasons):
                rec['score'] = total
                rec['grade_ar'] = grade
                rec['score_parts'] = parts
                rec['score_state'] = new_state
                rec['score_missing'] = reasons
                changed += 1
            if total is not None:
                computed += 1
    return changed, computed


def main(root='.', argv=None):
    global TODAY
    argv = argv or []
    if '--selftest' in argv:
        return selftest()
    os.chdir(root)
    TODAY = datetime.date.today()
    path = 'data/canonical.json'
    canon = json.load(open(path, encoding='utf-8'))
    changed, computed = apply(canon)
    if '--dry-run' not in argv and changed:
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(canon, f, ensure_ascii=False, indent=1)
    total = len(canon.get('entries', []))
    print('سجلات: %d · محسوبة: %d · غير محسوبة: %d · اتغيّرت: %d'
          % (total, computed, total - computed, changed))
    return 0


def selftest():
    global TODAY
    TODAY = datetime.date(2026, 12, 31)
    full = {'type': 'جهة حكومية', 'evidence_url': 'https://a.test/x', 'evidence_excerpt': 'نص',
            'tier': 'link-ok', 'desc': 'x' * 130, 'tags': ['a', 'b', 'c'], 'license_note': 'ن',
            'name': 'n', 'url': 'https://a.test/', 'sub': 's', 'country_ar': 'مصر',
            'lang_ar': 'عربي', 'cost_state': 'A', 'license': 'CC BY', 'status3': 'works'}
    total, grade, parts, reasons = score_record(full)
    assert total == 100, (total, parts)
    assert grade == 'ممتاز'

    # سجل بلا بيانات → «غير محسوب»، مش صفر
    total2, grade2, parts2, reasons2 = score_record({})
    assert total2 is None and grade2 is None, (total2, grade2)
    assert reasons2, 'لازم يقول أي معيار ناقص'

    # سجل ناقص معيار واحد بس → «غير محسوب» برضه (مش ٩٥)
    partial = dict(full)
    partial.pop('cost_state')
    total3, _, parts3, reasons3 = score_record(partial)
    assert total3 is None, (total3, parts3)
    assert any('القيمة المجانية' in r for r in reasons3), reasons3

    # مفيش صفر بيطلع من غياب بيانات: نفس السجل الناقص لو اتملت بياناته بيرجع رقم
    partial['cost_state'] = 'B'
    total4, _, _, _ = score_record(partial)
    assert total4 == 94, total4  # ١٠٠ - ٦ (B بدل A)
    print('selftest OK — كامل %d · ناقص None · B %d' % (total, total4))
    return 0


if __name__ == '__main__':
    sys.exit(main('.', sys.argv[1:]))
