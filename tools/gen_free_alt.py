#!/usr/bin/env python3
"""Give every paid card its «البديل المجاني» line, or say there is none.

A paid resource stays in the library only with a free alternative the reader can
use instead. The alternative is a named, real record already in the library —
curated by hand, never guessed by keyword matching. When no genuine free
substitute exists the card says «مفيش بديل مجاني مباشر» in words.

Writes `alt_free` ({n, u, eid}) or `alt_none` (true) into both views.
Run from the repo root:  python3 tools/gen_free_alt.py
"""
import json
import sys

CANON = 'data/canonical.json'

# paid card name -> the free library record that does the same job (None = none exists)
MAP = {
    'Udacity': 'فري كود كامب',
    'Pluralsight': 'فري كود كامب',
    'ISC2 CC': 'تراي هاك مي',
    'CompTIA': 'هاك ذا بوكس',
    'OffSec': 'تراي هاك مي',
    'ISACA': None,
    'IXL': 'خان أكاديمي',
    'AUC': 'إد إكس',
    'HBS Online': 'أوبن ليرن',
    'IMD': 'أوبن ليرن',
    'LinkedIn Jobs': 'دليل وظائف إنديد',
    'Wellfound': 'دليل وظائف إنديد',
    'Remote OK': 'دليل وظائف إنديد',
    'Remotive': 'دليل وظائف إنديد',
    'PeoplePerHour': 'مستقل',
    'الهيئة العامة لشئون المطابع الأميرية': None,
    'بوابة مصر للقانون والقضاء': None,
    'LSEG Workspace': None,
    'Shopify': 'ووكومرس',
    'Babbel': 'دولينجو',
    'Rosetta Stone': 'دولينجو',
    'Headspace': None,
    'Noom': None,
    'WordPress.org': None,
    'WordPress.com': None,
    'IBM SPSS': 'جاموفي',
    'Stata': 'JASP',
    'WES — تقييم الشهادات': 'ENIC-NARIC — الاعتراف بالمؤهلات',
    'IELTS — المجلس الثقافي البريطاني': None,
    'IELTS — IDP Education': None,
    'TOEFL — ETS': None,
    'IU International University — ماجستير أونلاين (ألمانيا)': 'جامعة الشعب — ماجستير أونلاين (University of the People)',
    'FlexJobs': None,
}

# professional certifications: the free alternative covers study and prep only
CERT = {'CompTIA', 'ISC2 CC', 'OffSec', 'ISACA'}

# records that are open source are free, never paid
# القيمة هنا لازم تطابق جدول التكلفة بالحرف (free → «مجاني») لأن check_attrs
# بيفشل على أي cost_ar مكتوب بإيد. «برنامج مفتوح المصدر» مش وسم تكلفة —
# مكانها وصف السجل، مش شارة السعر (٢٩ ديسمبر: كانت مخبّية وراء FAIL مبهم).
FREE_RECLASS = {'WordPress.org': 'مجاني'}


def find_free(entries, name):
    for e in entries:
        c = e['views'].get('catalog') or {}
        if (c.get('name') or '') == name and c.get('cost') in ('free', 'free_partial'):
            return e, c
    for e in entries:
        c = e['views'].get('catalog') or {}
        if name and name in (c.get('name') or '') and c.get('cost') in ('free', 'free_partial'):
            return e, c
    return None, None


def main():
    canon = json.load(open(CANON, encoding='utf-8'))
    entries = canon['entries']
    for e in entries:
        cat = e['views'].get('catalog') or {}
        note = FREE_RECLASS.get(cat.get('name') or '')
        if note:
            cat['cost'] = 'free'
            cat['cost_ar'] = note
            cat.pop('alt_free', None)
            cat.pop('alt_none', None)
            lib = e['views'].get('library')
            if lib:
                lib['f'] = 'مجاني بالكامل'
                lib.pop('alt', None)
                lib.pop('alt_none', None)
            print('  free now: %s (%s)' % (cat.get('name'), e['eid']))

    paid = [e for e in entries if (e['views'].get('catalog') or {}).get('cost') == 'paid']
    got = none = 0
    for e in paid:
        cat = e['views']['catalog']
        name = cat.get('name') or ''
        target = MAP.get(name, 'UNMAPPED')
        if target == 'UNMAPPED':
            print('  ! not in MAP: %s' % name)
            target = None
        fe, fc = find_free(entries, target) if target else (None, None)
        lib = e['views'].get('library')
        if fe is not None:
            alt = {'n': fc.get('name'), 'u': fc.get('url'), 'eid': fe['eid']}
            if name in CERT:
                alt['kind'] = 'cert'
            cat['alt_free'] = alt
            cat.pop('alt_none', None)
            if lib:
                lib['alt'] = alt
                lib.pop('alt_none', None)
            got += 1
        else:
            if target:
                print('  ! alternative not found in library: %s -> %s' % (name, target))
            cat['alt_none'] = True
            cat.pop('alt_free', None)
            if lib:
                lib['alt_none'] = True
                lib.pop('alt', None)
            none += 1

    open(CANON, 'w', encoding='utf-8').write(json.dumps(canon, ensure_ascii=False, indent=1))
    print('paid cards: %d | free alternative: %d | no alternative: %d' % (len(paid), got, none))
    return 0


if __name__ == '__main__':
    sys.exit(main())
