#!/usr/bin/env python3
"""Fill in the Cisco "Introduction to Cybersecurity" card (CRS-0005) from its live page.

  python3 tools/update_netacad_cybersecurity.py

Fixes the stale URL, marks the course free, adds duration/labs/language and
states plainly what is free (course + digital badge) and what is paid (a CCST
professional certification is not included). Idempotent; checked 2026-12-22.
"""
import json

CANON = 'data/canonical.json'
EID = 'CRS-0005'
URL = 'https://www.netacad.com/courses/introduction-to-cybersecurity'

DESC = ('دورة تمهيدية مجانية من أكاديمية سيسكو: ٦ ساعات و٧ معامل عملية، للمبتدئين، '
        'ذاتية التعلم ومتاحة بالعربي. بتشرح أساسيات الأمن السيبراني وحماية الحياة '
        'الرقمية الشخصية وأكبر التحديات الأمنية اللي بتواجه الشركات والحكومات، وهي '
        'جزء من مسار محلل أمن سيبراني مبتدئ.')

NOTES = ('المدة ٦ ساعات و٧ معامل من صفحة الكورس الرسمية في ٢٢ ديسمبر ٢٠٢٦. '
         'المجاني: الكورس نفسه + البادجات الرقمية (سيسكو بتقدمها مجانًا عبر Credly). '
         'المدفوع: شهادة مهنية زي CCST مش جزء من الكورس — الدورة إتمام وبادج، مش شهادة معتمدة.')


def main():
    canon = json.load(open(CANON, encoding='utf-8'))
    hit = next((e for e in canon['entries'] if e['eid'] == EID), None)
    if not hit:
        raise SystemExit('entry %s not found' % EID)
    rec = hit['views']['catalog']
    rec['url'] = URL
    rec['desc'] = DESC
    rec['notes'] = NOTES
    rec['cost'] = 'free'
    rec['cost_ar'] = 'مجاني'
    rec['link'] = 'works'
    rec['checked'] = '2026-12-22'
    rec['tags'] = [rec['sub'], rec['type'], 'مجاني']
    hit['links'] = ['netacad.com/courses/introduction-to-cybersecurity']
    open(CANON, 'w', encoding='utf-8').write(json.dumps(canon, ensure_ascii=False, indent=1))
    print('updated %s: url + free + 6 hours + 7 labs + badge-vs-certificate' % EID)


if __name__ == '__main__':
    main()
