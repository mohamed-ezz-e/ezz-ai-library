#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""فلتر جودة المقتطف: المقتطف لازم يبقى جملة من متن الصفحة، مش كروم.

قرار main (٢ يناير ٢٠٢٧): ١٣ مقتطف في مسار المتصفح كانوا عنوان/شعار/صفحة حجب،
و١٤ في `fetch-script` كانوا كروم (كوكيز/«Home |»/قائمة لغات/قوائم مفصولة بـ|).
المقتطف السيئ أسوأ من الفاضي: بيدّي السجل «دليل» وهو مش دليل.

  python3 tools/check_excerpt_quality.py .            # تقرير بس
  python3 tools/check_excerpt_quality.py . --apply    # يشيل المقتطف السيئ
"""
import json, io, re, sys

CHROME = [
    r'cookie', r'كوكيز', r'نستخدم ملفات التعريف',
    r'^\s*Home\s*\|', r'\|\s*Home\s*$',
    r'^(NVD|FAO|Home|Untitled|Error|Attention Required)\b',
    r'Attention Required', r'you have been blocked', r'An error occurred',
    r'Enable JavaScript', r'JavaScript is disabled',
    r'could not load its JavaScript', r'Just a moment', r'Anubis',
]
PIPE_LIST = re.compile(r'^[^.!؟\n]{0,80}(\s*\|\s*[^|]{1,40}){3,}')   # قائمة مفصولة بـ|
# قائمة لغات حقيقية = ٣ أسماء لغات مختلفة على الأقل في نص قصير. اسمين ملهمش
# معنى (موارد تعليم اللغات بتذكر «English» و«العربية» في جملة عادية).
LANGS = ('English', 'Français', 'Francais', 'Español', 'Espanol', 'Deutsch',
         'العربية', '中文', 'Русский', 'Italiano', 'Português', 'Türkçe')
# الكيانات نوعين: رقمية (&#x648;) **واسمية** (&rlm; &ldquo; &apos; &bull; &amp; &reg;).
# الفحص القديم كان بيعرف الرقمية بس، فساب &rlm; — وهو أكتر كيان في المكتبة.
ENTITY = re.compile(r'&#x?[0-9a-fA-F]{2,6};|&[a-zA-Z]{2,8};')


def lang_list(t):
    if len(t) > 220:
        return False
    return sum(1 for L in LANGS if L in t) >= 3
MIN_WORDS = 6


def bad(ex):
    t = (ex or '').strip()
    if not t:
        return None
    for p in CHROME:
        if re.search(p, t, re.I):
            return 'كروم صفحة/عنوان'
    if PIPE_LIST.match(t):
        return 'قائمة روابط مفصولة بـ|'
    if lang_list(t):
        return 'قائمة لغات'
    if ENTITY.search(t):
        return 'كيانات HTML مش مفكوكة'
    if len(t.split()) < MIN_WORDS:
        return 'أقصر من جملة'
    return None


def literal_ok(excerpt, page_text):
    """الشرط الحرفي: المقتطف موجود في نص الصفحة بعد شيل المسافات الزايدة.

    قرار main (٢ يناير ٢٠٢٧): المقتطف لازم يكون مقتبسًا حرفيًا، مش وصفًا مصنّعًا.
    المسافات والأسطر بتتوحّد قبل المقارنة (الصفحة فيها \n ومسافات مكرّرة).
    """
    def norm(x):
        return re.sub(r'\s+', ' ', (x or '')).strip()
    ex = norm(excerpt)
    if not ex:
        return False
    return ex in norm(page_text)


def main(argv):
    if '--verify' in argv:
        i = argv.index('--verify')
        ex = argv[i + 1] if len(argv) > i + 1 else ''
        tf = argv[argv.index('--text-file') + 1] if '--text-file' in argv else None
        page = io.open(tf, encoding='utf-8').read() if tf else ''
        print('PASS' if literal_ok(ex, page) else 'REJECT')
        return 0
    root = argv[1] if len(argv) > 1 else '.'
    apply_ = '--apply' in argv
    p = root.rstrip('/') + '/data/canonical.json'
    d = json.load(io.open(p, encoding='utf-8'))
    hits = []
    for e in d['entries']:
        r = e['views'].get('catalog') or {}
        why = bad(r.get('evidence_excerpt'))
        if why:
            hits.append((r.get('id'), why, (r.get('evidence_excerpt') or '')[:60]))
            if apply_:
                r['evidence_excerpt'] = ''
                r['evidence_by'] = 'cleared-bad-excerpt'
                r['evidence_state'] = 'unreachable'
                r['evidence_reason'] = 'مقتطف مرفوض بالفلتر: %s' % why
    print('مقتطفات مرفوضة: %d' % len(hits))
    for i, w, ex in hits[:15]:
        print('  %-10s %-22s %s' % (i, w, ex.replace('\n', ' ')))
    if apply_:
        json.dump(d, io.open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('اتشالوا من الكانيكال — شغّل gen_views + build_stats')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
