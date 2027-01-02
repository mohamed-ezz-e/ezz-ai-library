#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""سطر «حسب تصنيف الجهة» تحت نسبة المجاني — محسوب من الداتا، مش مكتوب بالإيد.

  python3 tools/sync_free_basis.py .           # يحدّث السطر في index.html وnumbers.html
  python3 tools/sync_free_basis.py . --check   # يفشل لو السطر مش مطابق للداتا

القاعدة: بيعدّ السجلات المجانية اللي تصنيف جهتها مسجّل في `accr` بس، وبيقول
الأساس صراحةً (كام سجل من كام). مفيش تصنيف مخترع ومفيش سجل من غير تصنيف
بيتحسب في نسبة.
"""
import json
import os
import re
import sys

START = '<!--free-basis-->'
END = '<!--/free-basis-->'
AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
FREE = ('free', 'free_partial')


def ar(n):
    return str(n).translate(AR)


def _ar_num(x):
    """٢٠٫٢ — الفاصلة العشرية العربية، والأرقام هندية."""
    t = ('%g' % x) if isinstance(x, float) else str(x)
    t = t.replace('.', '٫')
    return ''.join('٠١٢٣٤٥٦٧٨٩'[int(c)] if c.isdigit() else c for c in t)


def build(root):
    """سطرين تحت «١٠٠٪ مجانية»، الاتنين من data/stats.json.

    (٢ يناير ٢٠٢٧، main) السطر القديم كان «٥٫٦٪ (٨٩ من ١٥٧٠)» — مقامه من
    len(canonical.entries) اللي كان لسه ١٥٧٠ والفهرس ١٥٦٩، فكان بيخالف رقم
    الصفحة. والقاعدة الجديدة: نطاقين منفصلين بنص صريح، ومفيش رقم مكتوب بإيد.
    """
    st = json.load(open(os.path.join(root, 'data/stats.json'), encoding='utf-8'))
    lib = st['library']
    cat = st['catalog']
    # المقام جنب النسبة على طول — بوابة check_breakdown_sums بترفض نسبة بلا مقام
    # (٢ يناير ٢٠٢٧، main) **ممنوع نسبة مجاني على الموقع**: ٣١٧ موثّق من ١٥٦٩
    # والباقي غير مقيس، فأي نسبة بتضلّل الزائر. بنعرض الأعداد و«٠ مدفوع» بس.
    # (٢ يناير ٢٠٢٧، main) الصيغة النهائية: **أعداد بس، صفر نسب**. النسبة
    # كانت بتقرأ للزائر إن ٨٠٪ مش مجاني، والحقيقة إننا مقسناهاش.
    line1 = ('%s مدفوع · %s موثّق مجاني في المكتبة الرئيسية · %s موثّق مجاني بنص في الفهرس الشامل · %s غير مقيس'
             % (_ar_num(cat.get('cost_paid', 0)), _ar_num(lib['free_count']),
                _ar_num(cat['free_documented']), _ar_num(cat['cost_unmeasured'])))
    line2 = ''
    return line1


EN_NAMES = {
    'منظمات غير ربحية': 'non-profits',
    'جهات حكومية': 'government bodies',
    'جامعات ومؤسسات أكاديمية': 'universities and academic bodies',
    'منظمات ووكالات أممية': 'UN and international agencies',
    'جهات أخرى': 'others',
}


def build_en(root):
    """نفس السطر بالإنجليزي — الوضع EN ممنوع يبان فيه حرف عربي."""
    c = json.load(open(os.path.join(root, 'data/canonical.json'), encoding='utf-8'))
    counts, free_total, with_accr = {}, 0, 0
    total_recs = len(c['entries'])
    for e in c['entries']:
        v = e.get('views') or {}
        r = v.get('catalog') or {}
        if not v.get('library'):
            continue
        if r.get('cost') not in FREE:
            continue
        free_total += 1
        a = (r.get('accr') or '').strip()
        if not a:
            continue
        with_accr += 1
        if 'غير هادئة' in a or 'غير ربحية' in a or 'غير هادفة' in a:
            key = 'منظمات غير ربحية'
        elif 'حكوم' in a:
            key = 'جهات حكومية'
        elif 'جامعة' in a or 'أكاديمي' in a:
            key = 'جامعات ومؤسسات أكاديمية'
        elif 'أمم' in a or 'وكالة' in a:
            key = 'منظمات ووكالات أممية'
        else:
            key = 'جهات أخرى'
        counts[key] = counts.get(key, 0) + 1
    order = ['منظمات غير ربحية', 'جهات حكومية', 'جامعات ومؤسسات أكاديمية', 'منظمات ووكالات أممية', 'جهات أخرى']
    parts = ['%s %s' % (EN_NAMES[k], '{:,}'.format(counts[k])) for k in order if counts.get(k)]
    if not parts:
        return ''
    return ('By publisher type: %s — %s of the %s free records in the main library have '
            'a recorded publisher type.' % (' · '.join(parts), '{:,}'.format(with_accr),
                                            '{:,}'.format(free_total)))


def main(root, argv):
    check = '--check' in argv
    ar_text = build(root)
    en_text = build_en(root)
    # (١ يناير ٢٠٢٧، قرار محمد) وضع الإنجليزي اتشال بالكامل: قاموس بيترجم القشرة
    # بس، والمحتوى ١٤٠٠+ سجل عربي — فالناتج كان صفحة نصها إنجليزي ونصها عربي.
    # السطر بقى عربي بس، ومفيش نسخة إنجليزية تظهر في أي حالة.
    text = '<span class="fb-ar">%s</span>' % ar_text.replace('\n', '<br>')
    pages = ['index.html']  # numbers.html بيتولّد من gen_numbers.py — سطر المجاني عليه ملك المولّد
    bad = []
    for page in pages:
        p = os.path.join(root, page)
        if not os.path.exists(p):
            continue
        s = open(p, encoding='utf-8').read()
        if START not in s or END not in s:
            continue  # الصفحة دي مش بتعرض السطر
        cur = s.split(START, 1)[1].split(END, 1)[0].strip()
        if cur == text:
            continue
        if check:
            bad.append('%s: السطر مش مطابق للداتا' % page)
            continue
        s = s.replace(cur, text, 1)
        open(p, 'w', encoding='utf-8').write(s)
    if bad:
        for b in bad:
            print('  ✗ %s' % b)
        print('FAIL: سطر «حسب تصنيف الجهة» مش متزامن')
        return 1
    print('OK: سطر «حسب تصنيف الجهة» متزامن مع الداتا — %s' % (text[:80] + '…' if len(text) > 80 else text))
    return 0


if __name__ == '__main__':
    root = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else '.'
    sys.exit(main(root, sys.argv[1:]))
