#!/usr/bin/env python3
"""يبني opps/assets/data/search-index.json — فهرس بحث خفيف لبوابة الفرص.

بوابة الفرص (/opps) صفحة أقسام مش كروت فرص، فالبحث فيها محتاج بيانات الفرص نفسها.
عشان المستخدم على نت ضعيف ميعملش ١٤ طلب، بنجمع كل الفرص في ملف واحد صغير:
الاسم والملخص (مقتطع) والجهة والوسوم والرابط المباشر.

كل قيمة هنا متولّدة من opps/assets/data/opps-*.json — مفيش حاجة مكتوبة بالإيد.

Usage (repo root): python3 tools/gen_opps_index.py [--check]
"""
import glob
import json
import os
import sys

# ---------- تسميات عربية للوسوم ----------
# مفتاح مالوش تسمية عربية ما بيتعرضش خالص (مش بنعرض المفتاح الخام للمستخدم).
TAG_AR = {
    'fully_funded': 'منحة كاملة',
    'partially_funded': 'منحة جزئية',
    'free': 'مجاني',
    'free-study': 'دراسة مجانية',
    'paid-certificate': 'شهادة برسوم',
    'certificate': 'بشهادة',
    'egypt': 'مصر',
    'egypt_eligible': 'متاح لمصر',
    'cairo': 'القاهرة',
    'arab': 'عربي',
    'arabic': 'بالعربي',
    'english': 'بالإنجليزي',
    'deadline_soon': 'موعد قريب',
    'upcoming': 'فتح قريب',
    'urgent': 'عاجل',
    'pending_confirmation': 'بانتظار التأكيد',
    'training_grant': 'بتمويل تدريبي',
    'self-paced': 'بالسرعة اللي تناسبك',
    'remote': 'عن بُعد',
    'internship': 'تدريب صيفي',
    'job': 'وظيفة',
    'contract': 'بعقد',
    'consultant': 'استشاري',
    'project': 'مشروع',
    'research': 'بحث',
    'master': 'ماجستير',
    'bachelor': 'بكالوريوس',
    'phd': 'دكتوراه',
    'un': 'الأمم المتحدة',
    'ai': 'ذكاء اصطناعي',
    'it': 'تقنية معلومات',
    'cybersecurity': 'أمن سيبراني',
    'banking': 'بنوك',
    'finance': 'تمويل',
    'business': 'أعمال',
    'media': 'إعلام',
    'health': 'صحة',
    'europe': 'أوروبا',
    'france': 'فرنسا',
    'sweden': 'السويد',
    'china': 'الصين',
    'saudi': 'السعودية',
    'qatar': 'قطر',
    'turkiye': 'تركيا',
    'international': 'دولي',
}

DATA = 'opps/assets/data'
OUT = os.path.join(DATA, 'search-index.json')
SUMMARY_MAX = 150


def load(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def org_names():
    """أسماء الجهات من lookups.json (نفس اللي الصفحات بترسمها)."""
    p = os.path.join(DATA, 'lookups.json')
    if not os.path.exists(p):
        return {}
    d = load(p)
    out = {}
    orgs = d.get('organizations') or d.get('orgs') or []
    if isinstance(orgs, dict):
        items = [dict(v, id=k) for k, v in orgs.items()]
    else:
        items = orgs
    for o in items:
        name = o.get('name')
        if isinstance(name, dict):
            out[o.get('id')] = name.get('ar') or name.get('en') or ''
        elif isinstance(name, str):
            out[o.get('id')] = name
        elif o.get('ar') or o.get('en'):          # شكل lookups.json: {id, ar, en}
            out[o.get('id')] = o.get('ar') or o.get('en') or ''
    return out


def build(root):
    os.chdir(root)
    orgs = org_names()
    items = []
    for f in sorted(glob.glob(os.path.join(DATA, 'opps-*.json'))):
        d = load(f)
        for o in d.get('opportunities') or []:
            name = o.get('name') or {}
            summ = o.get('summary') or {}
            if isinstance(name, str):
                name = {'ar': name}
            if isinstance(summ, str):
                summ = {'ar': summ}
            s = (summ.get('ar') or summ.get('en') or '').strip()
            if len(s) > SUMMARY_MAX:
                s = s[:SUMMARY_MAX].rstrip() + '…'
            links = o.get('links') or {}
            items.append({
                'id': o.get('id'),
                'n': (name.get('ar') or '').strip(),
                'ne': (name.get('en') or '').strip(),
                's': s,
                'o': orgs.get(o.get('org_id'), ''),
                't': [TAG_AR[k] for k in (o.get('tags') or []) if k in TAG_AR],
                'sec': o.get('section') or '',
                'st': o.get('status') or '',
                'u': links.get('apply') or links.get('announcement') or '',
            })
    items = [i for i in items if i['id'] and (i['n'] or i['ne'])]
    items.sort(key=lambda i: i['id'])
    return {
        'note': 'فهرس بحث بوابة الفرص. متولّد من opps/assets/data/opps-*.json بـtools/gen_opps_index.py — ممنوع تعديله باليد.',
        'count': len(items),
        'items': items,
    }


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':'), sort_keys=True) + '\n'


def main():
    root = '.'
    args = [a for a in sys.argv[1:] if a != '.']
    check = '--check' in args
    data = build(root)
    text = dump(data)
    if check:
        cur = open(OUT, encoding='utf-8').read() if os.path.exists(OUT) else ''
        if cur != text:
            print('FAIL  %s مش مطابق للبيانات (count=%d)' % (OUT, data['count']))
            return 1
        print('OK: %s مطابق (%d فرصة)' % (OUT, data['count']))
        return 0
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write(text)
    print('wrote %s — %d فرصة · %.1f KB' % (OUT, data['count'], len(text.encode('utf-8')) / 1024.0))
    return 0


if __name__ == '__main__':
    sys.exit(main())
