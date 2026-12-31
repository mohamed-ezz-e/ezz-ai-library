#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تصدير فهرس المكتبة بمعيار Dublin Core — JSON وCSV.

المطلوب (البرومبت، البند ٢ من الإضافات الاستراتيجية): «ملفات JSON/CSV مفتوحة
وموثقة وموافقة لمعايير الفهرسة العالمية (Dublin Core / Schema.org)».

القواعد اللي الملف ده بيشتغل بيها:
  • الـ١٥ عنصر بتوع Dublin Core موجودين كلهم في كل سجل، واللي مش عندنا = null.
    ممنوع نخترع قيمة، وممنوع نكتب "unknown" كأنها قيمة.
  • كل عنصر مكتوب جنبه من فين جاله، في مفتاح "elements" جوه الملف نفسه —
    عشان اللي بيقرا الملف يعرف إن dc:format مثلًا null لأننا مش بنسجّل نوع
    الملف، مش لأن السجل ناقص.
  • الحقول اللي مش من Dublin Core (حالة الرابط، تصنيف المجانية، تاريخ آخر فحص)
    بتطلع بمقدمة ezz: ومكتوب إنها امتداد محلي، مش عنصر قياسي.
  • الترتيب ثابت (قسم ثم معرّف) عشان الملف يتقارن ويتفحص بـ--check.

    python3 tools/gen_dublin_core.py .           # يكتب data/dublin-core.json + .csv
    python3 tools/gen_dublin_core.py . --check   # يقارن بس
"""
import csv
import io
import json
import os
import sys

PUBLISHER = 'مكتبة عز للذكاء الاصطناعي'

# الـ١٥ عنصر بتوع Dublin Core Core Elements، بترتيبهم القياسي.
DC = ('title', 'creator', 'subject', 'description', 'publisher', 'contributor',
      'date', 'type', 'format', 'identifier', 'source', 'language', 'relation',
      'coverage', 'rights')

# الامتداد المحلي: مش عناصر قياسية، ومكتوب كده في الملف.
EXT = ('ezz:record_id', 'ezz:library', 'ezz:license_code', 'ezz:cost_class',
       'ezz:cost_ar', 'ezz:link_status', 'ezz:last_checked', 'ezz:evidence_date',
       'ezz:recheck_by')

FIELDS = tuple('dc:' + k for k in DC) + EXT

ELEMENTS = {
    'dc:title': 'اسم المورد بالعربي — catalog.name',
    'dc:creator': 'المُنشئ الأصلي للمورد — مش مسجّل عندنا، فبيطلع null دايمًا',
    'dc:subject': 'القسم + التصنيف الفرعي + النوع + الوسوم — catalog.sec/sub/type/tags',
    'dc:description': 'الوصف العربي — catalog.desc',
    'dc:publisher': 'ناشر سجل الميتاداتا نفسه (مكتبة عز)، مش ناشر المورد',
    'dc:contributor': 'مين راجع السجل — مش مسجّل كشخص لمعظم السجلات، فبيطلع null',
    'dc:date': 'تاريخ الإضافة للمكتبة — catalog.added',
    'dc:type': 'نوع المورد كما هو مسجّل — catalog.type',
    'dc:format': 'صيغة الملف — مش مسجّلة عندنا، فبتطلع null',
    'dc:identifier': 'الرابط الرسمي للمورد — catalog.url',
    'dc:source': 'الصفحة اللي اتقرت منها حقائق السجل — catalog.source_url (لازم http)',
    'dc:language': 'كود لغة المورد — catalog.lang',
    'dc:relation': 'علاقة بمورد تاني — مش مسجّلة، فبتطلع null',
    'dc:coverage': 'النطاق الجغرافي — catalog.country_ar أو country',
    'dc:rights': 'الترخيص وحدوده — catalog.license + license_note',
    'ezz:record_id': 'معرّف السجل جوه المكتبة (امتداد محلي)',
    'ezz:library': 'اسم المكتبة المتخصصة (امتداد محلي)',
    'ezz:license_code': 'كود الترخيص كما هو مسجّل عندنا (امتداد محلي)',
    'ezz:cost_class': 'تصنيف المجانية (امتداد محلي)',
    'ezz:cost_ar': 'وصف المجانية بالعربي (امتداد محلي)',
    'ezz:link_status': 'حالة الرابط — works/review/recheck/down (امتداد محلي)',
    'ezz:last_checked': 'تاريخ آخر فحص آلي للرابط (امتداد محلي)',
    'ezz:evidence_date': 'تاريخ آخر دليل مؤرشف (امتداد محلي)',
    'ezz:recheck_by': 'تاريخ إعادة الفحص المستحق (امتداد محلي)',
}


def clean(v):
    """أي قيمة فاضية أو 'unknown' أو 'unrecorded' = null. مفيش اختراع."""
    if v is None:
        return None
    s = str(v).strip()
    if s == '' or s in ('unknown', 'unrecorded', 'غير محدد') or 'غير محدد' in s:
        return None
    return s


def section_titles(root):
    """معرّف القسم في canonical حروف كبيرة (AI) وفي resources.json صغيرة (ai)."""
    p = os.path.join(root, 'resources.json')
    if not os.path.exists(p):
        return {}
    d = json.load(open(p, encoding='utf-8'))
    return {(s.get('id') or '').upper(): s.get('title') for s in d.get('sections') or []}


def build(root):
    d = json.load(open(os.path.join(root, 'data', 'canonical.json'), encoding='utf-8'))
    secs = section_titles(root)
    items = []
    for e in d.get('entries') or []:
        c = (e.get('views') or {}).get('catalog')
        if not c:
            continue
        subjects = []
        for s in [secs.get((c.get('sec') or '').upper()), c.get('sub'), c.get('type')]:
            s = clean(s)
            if s and s not in subjects:
                subjects.append(s)
        for t in c.get('tags') or []:
            t = clean(t)
            if t and t not in subjects:
                subjects.append(t)
        src = clean(c.get('source_url'))
        if src and not src.startswith('http'):
            src = None
        # كود زي external-link مش جملة حقوق — بيتحوّل لامتداد محلي، وdc:rights
        # بياخد النص المقروء (license_note) عشان اللي بيقرا الملف يفهم حدوده.
        lic = clean(c.get('license'))
        note = clean(c.get('license_note'))
        code = lic if (lic and ('-' in lic or '_' in lic)) else None
        readable = None if code else lic
        rights = readable
        if note:
            rights = (readable + ' — ' + note) if readable else note
        row = {
            'dc:title': clean(c.get('name')),
            'dc:creator': None,
            'dc:subject': subjects or None,
            'dc:description': clean(c.get('desc')),
            'dc:publisher': PUBLISHER,
            'dc:contributor': None,
            'dc:date': clean(c.get('added')),
            'dc:type': clean(c.get('type')),
            'dc:format': None,
            'dc:identifier': clean(c.get('url')),
            'dc:source': src,
            'dc:language': clean(c.get('lang')),
            'dc:relation': None,
            'dc:coverage': clean(c.get('country_ar')) or clean(c.get('country')),
            'dc:rights': rights,
            'ezz:record_id': clean(c.get('id')) or clean(e.get('eid')),
            'ezz:library': secs.get((c.get('sec') or '').upper()),
            'ezz:license_code': code,
            'ezz:cost_class': clean(c.get('cost_class')),
            'ezz:cost_ar': clean(c.get('cost_ar')),
            'ezz:link_status': clean(c.get('status3')) or clean(c.get('link')),
            'ezz:last_checked': clean(c.get('checked')),
            'ezz:evidence_date': clean(c.get('evidence_date')),
            'ezz:recheck_by': clean(c.get('recheck_by')),
        }
        items.append(row)
    items.sort(key=lambda r: (r['ezz:record_id'] or '', r['dc:title'] or ''))
    return items


def outputs(root, items):
    try:
        as_of = json.load(open(os.path.join(root, 'data', 'stats.json'), encoding='utf-8')).get('as_of')
    except (OSError, ValueError):
        as_of = None
    payload = {
        'generated': as_of,
        'standard': 'Dublin Core — 15 Core Elements (DCMI) + ezz:* local extension',
        'license_note': 'الميتاداتا دي من إنتاج مكتبة عز للذكاء الاصطناعي، ومتاحة للاستخدام '
                        'مع الإشارة للمصدر. المكتبة بتفهرس وبتدل على موارد غيرها ومش '
                        'بتملك حقوقها؛ حقوق كل مورد عند صاحبه.',
        'note': 'العنصر اللي قيمته null مش عندنا في البيانات — مش صفر ومش "unknown". '
                'مفتاح elements بيقول كل عنصر جاله من فين.',
        'count': len(items),
        'elements': ELEMENTS,
        'items': items,
    }
    js = json.dumps(payload, ensure_ascii=False, indent=1) + '\n'
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(FIELDS), lineterminator='\n')
    w.writeheader()
    for r in items:
        out = {}
        for k in FIELDS:
            v = r.get(k)
            if isinstance(v, list):
                v = ' ; '.join(v)
            out[k] = '' if v is None else v
        w.writerow(out)
    return js, buf.getvalue()


def main(argv):
    args = [a for a in argv[1:] if not a.startswith('--')]
    root = args[0] if args else '.'
    check = '--check' in argv
    items = build(root)
    js, cs = outputs(root, items)
    jp = os.path.join(root, 'data', 'dublin-core.json')
    cp = os.path.join(root, 'data', 'dublin-core.csv')
    if check:
        ok = (os.path.exists(jp) and open(jp, encoding='utf-8').read() == js
              and os.path.exists(cp) and open(cp, encoding='utf-8').read() == cs)
        print('PASS dublin core up to date (%d records)' % len(items) if ok
              else 'FAIL dublin core out of date — شغّل tools/gen_dublin_core.py')
        return 0 if ok else 1
    open(jp, 'w', encoding='utf-8').write(js)
    open(cp, 'w', encoding='utf-8').write(cs)
    filled = sum(1 for r in items for k in FIELDS if r.get(k) not in (None, [], ''))
    print('wrote data/dublin-core.json + .csv (%d records · %d قيمة · %.0f%% من %d خانة)'
          % (len(items), filled, 100.0 * filled / max(1, len(items) * len(FIELDS)),
             len(items) * len(FIELDS)))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
