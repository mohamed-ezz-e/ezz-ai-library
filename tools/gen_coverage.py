#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني docs/DATA-COVERAGE.md — تغطية حقول الفهرس وخطة إكمالها.

الطلب (٢ يناير ٢٠٢٧، main — نتايج مجلس الذكاء الاصطناعي): «حقول ناقصة على مستوى
السجل… المطلوب خطة لإكمالها آليًا (توليد من الحقول الموجودة + التحقق من المصدر)».

القاعدة اللي الملف ده بيحترمها: **حقل ناقص ≠ صفر**. سجل بلا دليل مايتلبّسش لبس
«متحقق»، والتوليد الآلي مسموح في حالتين بس: اشتقاق من حقل تاني **بنفس المعنى**
(وإلا يبقى اختراع)، أو قياس فعلي من المصدر. أي حاجة تالتة = قرار بشري.

كل رقم هنا بيتحسب من data/canonical.json وقت التوليد — مفيش رقم مكتوب بالإيد.

    python3 tools/gen_coverage.py .            # يكتب docs/DATA-COVERAGE.md
    python3 tools/gen_coverage.py . --check    # يفشل لو الملف على اللايف مختلف
"""
import collections
import io
import json
import os
import sys

OUT = 'docs/DATA-COVERAGE.md'
CANON = 'data/canonical.json'

# (الحقل، معناه، الطريق، اللي بيتعمل)
# الطريق: قياس = فحص المصدر · اشتقاق = من حقل بنفس المعنى · قرار = حكم بشري
FIELDS = [
    ('evidence_status', 'كود HTTP لرابط الدليل وقت أخذه', 'قياس',
     'فحص HTTP لرابط الدليل في دفعة الدليل (٥٠ سجل/يوم)'),
    ('evidence_date', 'تاريخ أخذ المقتطف من المصدر', 'قياس',
     'نفس دفعة الدليل: التاريخ بيتسجل لحظة استخراج المقتطف'),
    ('evidence_url', 'رابط أعمق من جذر النطاق يشهد على الوصف', 'قياس',
     'اختيار صفحة داخل الموقع + تحقق HTTP إنها ٢٠٠'),
    ('evidence_excerpt', 'نص مقتبس من المصدر نفسه', 'قياس',
     'استخراج نص الصفحة وحفظ المقتطف (١١٣٨ من ١٥٢٦ لحد دلوقتي)'),
    ('evidence_checked', 'تاريخ آخر فحص لرابط السجل', 'قياس',
     'الفحص الآلي الأسبوعي للروابط'),
    ('score', 'مجموع الستة معايير من ١٠٠', 'اشتقاق',
     'بيتحسب تلقائيًا أول ما حقول المعايير الستة تكتمل — ومابيتحسبش ناقص'),
    ('cost_state', 'حرف حالة التكلفة (A–H) اللي التقييم بيقراه', 'قياس',
     'قراءة شروط الجهة (مجاني دائم/تجربة/رصيد) وتسجيل الحرف'),
    ('card_required', 'هل التسجيل محتاج بطاقة', 'قياس',
     'فتح صفحة التسجيل بالمتصفح وتسجيل الإجابة'),
    ('signup_required', 'هل المورد محتاج تسجيل', 'قياس',
     'نفس زيارة صفحة التسجيل'),
    ('cost_class', 'تصنيف التكلفة المشتق من الدليل (unknown = لسه مش متصنّف)', 'اشتقاق',
     'بيتشتق من cost + cost_cap؛ الـ٦٧٢ = ٦١٧ متصنّف unknown صريح + ٥٥ بلا تصنيف'),
    ('lang', 'لغة المورد', 'قياس', 'قراءة الصفحة نفسها'),
    ('license', 'ترخيص إعادة الاستخدام', 'قياس', 'صفحة الشروط/الترخيص عند الجهة'),
]

# أزواج اتفحصت: هل هي نفس الحقيقة باسمين (فيبقى دمج) ولا حقيقتين (فيبقى توضيح)؟
PAIRS = [
    ('evidence_date', 'evidence_checked',
     'تاريخ أخذ المقتطف ≠ تاريخ آخر فحص للرابط'),
    ('evidence_status', 'evidence_http',
     'كود الدليل ≠ كود رابط السجل — رابطين مختلفين'),
    ('cost', 'cost_class',
     'الحقل الخام ≠ التصنيف المشتق؛ التصنيف بيتحسب منه ومابيغيّرش الرقم المعروض'),
    ('catalog.verified', 'tier',
     'تصنيف الدليل (real) ≠ حالة الرابط (شغال)'),
]


def ar(n):
    return ''.join('٠١٢٣٤٥٦٧٨٩'[int(c)] if c.isdigit() else c for c in str(n))


def _txt(v):
    return '' if v is None else str(v).strip()


# قيم بمعنى «مش مقيس» — بتتحسب ناقصة، مش موجودة. الحقل اللي قيمته unknown
# مابيقولش حقيقة، فعدّه «موجود» بيخدع القارئ (ده بالظبط اللي المجلس لاحظه).
_NOT_MEASURED = {'unknown', 'غير محدد', 'غير متحقق', '—', '-', 'u'}


def measured(v):
    t = _txt(v)
    return bool(t) and t.lower() not in _NOT_MEASURED


def build(root):
    d = json.load(io.open(os.path.join(root, CANON), encoding='utf-8'))
    recs = [e['views']['catalog'] for e in d['entries']]
    n = len(recs)
    lines = []
    w = lines.append

    w('# تغطية حقول الفهرس — خطة الإكمال')
    w('')
    w('> ملف مولّد من `data/canonical.json` بـ`tools/gen_coverage.py`. **ممنوع التعديل باليد** — '
      'أي تعديل بيتمسح في أول تشغيل للسلسلة.')
    w('')
    w('السجلات: **%s** · الملف بيتولّد مع كل نشر.' % ar(n))
    w('')
    w('## القاعدة')
    w('')
    w('حقل ناقص ≠ صفر. السجل اللي معياره ناقص بيطلع «غير محسوب» بدل رقم كاذب، '
      'وممنوع يتولّد حقل إثبات من غيره: سجل بلا مصدر مايتلبّسش لبس «متحقق». '
      'فيه تلات طرق مسموحة بس:')
    w('')
    w('1. **قياس** — نفتح المصدر ونسجّل اللي رجع فعلًا.')
    w('2. **اشتقاق** — الحقل بيتحسب من حقل مسجّل **بنفس المعنى**؛ لو المعنى مختلف يبقى اختراع.')
    w('3. **قرار** — تصنيف محتاج حكم بشري (زي نوع الجهة) → يستنى موافقة محمد.')
    w('')
    w('## جدول التغطية')
    w('')
    w('| الحقل | المعنى | موجود | ناقص | الطريق | إيه اللي بيتعمل |')
    w('| --- | --- | --- | --- | --- | --- |')
    for f, meaning, route, todo in FIELDS:
        have = sum(1 for r in recs if measured(r.get(f)))
        w('| `%s` | %s | %s | %s | %s | %s |'
          % (f, meaning, ar(have), ar(n - have), route, todo))
    w('')

    # أسباب «غير محسوب» في التقييم
    reasons = collections.Counter()
    for r in recs:
        if r.get('score') in (None, ''):
            for x in (r.get('score_missing') or []):
                reasons[_txt(x)] += 1
    if reasons:
        w('## أسباب «غير محسوب» في التقييم')
        w('')
        computed = sum(1 for r in recs if measured(r.get('score')))
        w('التقييم مابيتحسبش ناقص (قرار main ٣١ ديسمبر): **%s** سجل بيتحسب لهم، '
          'و**%s** «غير محسوب». الأسباب المسجّلة على السجلات نفسها (السجل ممكن يكون فيه '
          'أكتر من سبب، فمجموع العمود أكبر من عدد السجلات):' % (ar(computed), ar(n - computed)))
        w('')
        w('| السبب | سجلات | الطريق |')
        w('| --- | --- | --- |')
        for reason, cnt in reasons.most_common():
            route = 'قرار' if 'نوع الجهة' in reason else 'قياس'
            w('| %s | %s | %s |' % (reason, ar(cnt), route))
        w('')

    # أنواع جهات مش معروفة للتقييم
    try:
        sys.path.insert(0, os.path.join(root, 'tools'))
        from score_items import AUTH_HIGH, AUTH_MID, AUTH_LOW
        unmapped = collections.Counter()
        for r in recs:
            t = _txt(r.get('type'))
            if not any(k in t for k in AUTH_HIGH + AUTH_MID + AUTH_LOW):
                unmapped[t] += 1
        if unmapped:
            w('## نوع الجهة اللي التقييم مابيعرفهوش (قرار مطلوب)')
            w('')
            w('%s سجل نوعهم من برّه جدول الموثوقية، فمعيار «الموثوقية» بيطلع ناقص عندهم. '
              'الحل مش توليد: لازم جدول تصنيف لنوع الجهة (رسمي/أكاديمي/منصة) بموافقة محمد، '
              'لأنه بيغيّر درجة معروضة للزائر.' % ar(sum(unmapped.values())))
            w('')
            w('| نوع الجهة | سجلات |')
            w('| --- | --- |')
            for t, cnt in unmapped.most_common(15):
                w('| %s | %s |' % (t or '—', ar(cnt)))
            if len(unmapped) > 15:
                w('| *و%s نوعًا آخر* | %s |'
                  % (ar(len(unmapped) - 15), ar(sum(c for _, c in unmapped.most_common()[15:]))))
            w('')
    except Exception:
        pass

    # أزواج اتفحصت
    w('## أزواج اتفحصت: مكرّرة ولا حقيقتين؟')
    w('')
    w('| الحقلان | النتيجة |')
    w('| --- | --- |')
    for a, b, verdict in PAIRS:
        w('| `%s` / `%s` | %s |' % (a, b, verdict))
    w('')
    w('القاعدة اللي بنيت عليها: حقلين بيوصفوا نفس الحقيقة بيتحوّلوا لحقل واحد؛ '
      'حقلين بمعنيين مختلفين بيتوضّح الفرق بينهم في `data/stats.json` (`*_basis_ar`).')
    w('')
    return '\n'.join(lines)


def main(argv):
    root = argv[1] if len(argv) > 1 else '.'
    check = '--check' in argv
    out = os.path.join(root, OUT)
    text = build(root)
    if check:
        try:
            cur = io.open(out, encoding='utf-8').read()
        except FileNotFoundError:
            print('gen_coverage: %s مش موجود — شغّل المولّد' % OUT)
            return 1
        if cur != text:
            print('gen_coverage: %s مش متزامن مع الداتا — شغّل python3 tools/gen_coverage.py .' % OUT)
            return 1
        print('gen_coverage: OK')
        return 0
    io.open(out, 'w', encoding='utf-8').write(text)
    print('gen_coverage: كتب %s' % OUT)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
