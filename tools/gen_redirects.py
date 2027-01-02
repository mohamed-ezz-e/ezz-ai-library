#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""خريطة انتقال الموارد: _redirects مولّدة من الشجرة المنشورة.

الواقع المقيس (٢٩ ديسمبر ٢٠٢٦): الموقع مابعدّيش على دومين تاني ولا غيّر مساراته
بالقوة — المسار القديم الوحيد الموجود هو **الرابط اللي فيه .html**، وكل صفحة
فيه بتتحوّل تلقائيًا على Pages بـ308 للرابط النظيف. الخريطة دي بتكتب التحويل
ده صريح في `_redirects` بدل ما تعتمد على سلوك المنصة اللي ممكن يتغير:

    /about.html        -> /about        301
    /catalog/s/edu.html-> /catalog/s/edu 301
    /new/index.html    -> /new/          301

وسطر تحقق جوجل اللي في أول الملف بيتحفظ زي ما هو، ومفيش قاعدة بتتكتب بالإيد.

    python3 tools/gen_redirects.py            # يكتب _redirects
    python3 tools/gen_redirects.py --check    # يفشل لو الملف مش محدّث
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, '_redirects')

# مسارات داخلية ممنوعة على الموقع المنشور (كود البناء · إعدادات CI · اختبارات)
INTERNAL_DENY = [
    '/tools/*',
    '/.github/*',
    '/tests/*',
    '/opps/tools/*',
    '/node_modules/*',
]
# سقف Pages للتحويلات الثابتة 2100؛ بنسيب هامش أمان.
MAX_RULES = 2000
SKIP = {'.git', 'node_modules', 'pagefind', 'data', 'tools', 'fb', 'img', 'fonts', 'assets'}
KEEP = ('/googlea0a53bc22ed3a2c7.html',)


def pages():
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP and not d.startswith('.')]
        for f in files:
            if f.endswith('.html'):
                yield os.path.relpath(os.path.join(base, f), ROOT).replace(os.sep, '/')


# مسارات مضمونة بالإيد: مجلد قديم بقى عنده صفحة في الجذر بنفس الاسم.
# (٣٠ ديسمبر ٢٠٢٦) العكس بقى هو الصح: lit.html اتشال وlit/index.html رجع هو
# الصفحة، فقاعدة «/lit/ → /lit» بقت بتعمل حلقة تحويل (Pages بيرد /lit على
# /lit/ ب٨٠٨، والقاعدة بترجّعه على /lit). اتشالت.
MANUAL = [
          # (٢ يناير ٢٠٢٧) القسم اسمه CHD وسلاجه children. المسار /catalog/s/child
          # (المفرد) كان بيرد ٤٠٤ — تحويل دائم للناس اللي بتكتبه بالمفرد.
          ('/catalog/s/child', '/catalog/s/children'),
          # مجلد /law/ القديم اتشال ٢٩ ديسمبر (كان بيدّي ٢٢ صفحة بلا JSON-LD و١٢ عنوان
          # مكرر «انتقلت الصفحة»). كل مساراته بتروح على /laws/ — بما فيها الروابط
          # القديمة اللي لسه في صفحات المصادر.
          # (٣٠ ديسمبر ٢٠٢٦) القواعد دي كانت بتودّي كل /law/<slug> على /laws/
          # العام — تحويل شغال بس الوجهة غلط. كل صفحة ليها نسخة في /laws/<slug>/
          # بترد ٢٠٠، فالقاعدة المحددة بتودّي على صفحتها، والـwildcard يفضل
          # آخر سطر كـfallback لأي مسار مش معروف.
          # (٣٠ ديسمبر ٢٠٢٦، بعد قياس) الـwildcard اتشال: ٣٦ من ٣٦ كانوا بينزلوا
          # على /laws/ العام رغم إن القواعد المحددة قبليه — يعني الـwildcard
          # بيغلب الستاتيك. الـ٣٦ كلهم ليهم قاعدة محددة، فمفيش مسار محتاج fallback.
          ('/law/', '/laws/')]

# المسارات الـ٣٥ اللي المسؤول التقني أكدها من اللايف ٣٠ ديسمبر ٢٠٢٦
# (كلها ٢٠٠ على صفحتها في /laws/<slug>/). القايمة دي هي المصدر،
# وبتتقاطع مع المجلدات الموجودة فعلًا وقت البناء.
LAW_DIR = os.path.join(ROOT, 'laws')
LAW_SLUGS = [
    'building',
    'buildingreg',
    'child',
    'childreg',
    'civil',
    'civilreg',
    'customs',
    'customsreg',
    'disability',
    'disabilityreg',
    'finance',
    'financereg',
    'incometax',
    'incometaxreg',
    'insurance',
    'insurancereg',
    'labour',
    'labourdecrees',
    'local',
    'localreg',
    'ngo',
    'ngoreg',
    'procurement',
    'procurementreg',
    'propertytax',
    'propertytaxreg',
    'publicshops',
    'shopsreg',
    'social',
    'socialdecrees',
    'socialer',
    'taxproc',
    'taxprocreg',
    'vat',
    'vatreg',
]


def law_specific():
    """(المصدر، الوجهة) لكل صفحة قانون لها مجلد حقيقي في /laws/."""
    if not os.path.isdir(LAW_DIR):
        return []
    out = []
    for name in LAW_SLUGS:
        if not os.path.isdir(os.path.join(LAW_DIR, name)):
            continue
        out.append(('/law/%s.html' % name, '/laws/%s/' % name))
        out.append(('/law/%s' % name, '/laws/%s/' % name))
    return out


def build():
    rules, seen = [], set()
    for rel in sorted(pages()):
        if rel.endswith('/index.html'):
            src = '/' + rel[:-len('index.html')]          # /new/
            dst = src
        else:
            src = '/' + rel                               # /about.html
            dst = '/' + rel[:-len('.html')]               # /about
        if src in KEEP or src in seen or src == dst:
            continue
        seen.add(src)
        rules.append('%s %s 301' % (src, dst))
    for src, dst in law_specific() + MANUAL:
        if src not in seen:
            seen.add(src)
            rules.append('%s %s 301' % (src, dst))
    if len(rules) > MAX_RULES:
        raise SystemExit('عدد التحويلات %d عدّى السقف الآمن %d — راجع الخريطة قبل النشر'
                         % (len(rules), MAX_RULES))
    header = [
        '# خريطة انتقال الموارد — مولّدة بـtools/gen_redirects.py. متتعدّلش بالإيد.',
        '# كل مسار .html بيروح للرابط النظيف بـ301، وأي index.html بيروح للمجلد.',
        '# سطر تحقق جوجل تحت محفوظ زي ما هو.',
        '',
    ]
    # ملفات داخلية كانت منشورة فعليًا على الموقع: /tools/chain.py و
    # /tools/ar_digits.py و/.github/workflows/deploy.yml كلهم بيردوا ٢٠٠
    # (اتأكدت ٣١ ديسمبر ٢٠٢٦). دي كود البناء وإعدادات CI، مش محتوى للمكتبة.
    # الرد 404 صريح، مش 301 — عشان مايبقاش فيه مسار بديل للملف.
    deny = []
    for pat in INTERNAL_DENY:
        deny.append('%s /404.html 404' % pat)
    deny.append('')
    keep = ['/googlea0a53bc22ed3a2c7.html /googlea0a53bc22ed3a2c7 200']
    # (٢ يناير ٢٠٢٧) **مفيش بروكسي لـ/api/ask هنا.** اتجرب وركر مستقل (ezz-api)
    # كبديل، والقياس على اللايف ورّى إن `functions/api/ask` بيشتغل فعلًا وبيرد
    # إجابة حقيقية، وإن الوركر نفسه بيرد **Cloudflare 1042** لما بيحاول يقرا
    # وركر تاني على نفس النطاق. فالسطر اتشال بدل ما يبقى قاعدة ميتة بتضلّل.
    keep.append('')
    return '\n'.join(header + rules + deny + keep) + '\n'



def main(argv):
    check = '--check' in argv
    want = build()
    try:
        cur = open(OUT, encoding='utf-8').read()
    except OSError:
        cur = ''
    if check:
        if cur != want:
            print('_redirects مش محدّث — شغّل tools/gen_redirects.py')
            return 1
        print('OK: خريطة التحويلات محدّثة (%d قاعدة)' % (want.count(' 301') + want.count(' 200')))
        return 0
    if cur == want:
        print('_redirects محدّث بالفعل')
        return 0
    open(OUT, 'w', encoding='utf-8').write(want)
    print('_redirects: كتبت %d قاعدة' % (want.count(' 301') + want.count(' 200')))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
