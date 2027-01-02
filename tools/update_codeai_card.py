#!/usr/bin/env python3
"""Refresh the Code.org card (EDU-0027) for the 2026 reality: the site is now CodeAI.

  python3 tools/update_codeai_card.py

Facts checked 2026-12-22 on code.org: nonprofit, free K-12 curriculum, full Arabic
site (code.org/ar), stages K-5 / 6-8 / 9-12, CS Discoveries + CS Principles still
published (AI Discoveries is the new 2026-27 version of CS Discoveries), and
"Hour of Code" is now "The Hour of AI". Idempotent.
"""
import json

CANON = 'data/canonical.json'
EID = 'EDU-0027'

DESC = ('مناهج تعليم برمجة وذكاء اصطناعي مجانية بالكامل من منظمة غير ربحية (بقت اسمها CodeAI، '
        'وCode.org اسم قديم). المراحل: رياض الأطفال والابتدائي K–5 (أعمار ٥–١١) أنشطة برمجة '
        'بالبلوكات وفيديوهات؛ الإعدادي ٦–٨ منهج CS Discoveries وبديله الجديد AI Discoveries '
        'لعام ٢٠٢٦–٢٧؛ الثانوي ٩–١٢ منهج CS Principles السنوي وAI Foundations. وفيه «ساعة '
        'الذكاء الاصطناعي» (كانت ساعة البرمجة) أنشطة ساعة مجانية لكل الصفوف. الموقع له نسخة '
        'عربية كاملة على code.org/ar. ملاحظة: كتالوج "Online courses" فيه كورسات تانية مجانية '
        'ومدفوعة، لكن المنهج الأساسي مجاني.')

LIB = ('مناهج برمجة وذكاء اصطناعي مجانية من الروضة للثانوي (K–5 و٦–٨ و٩–١٢)، '
       'بالعربي، مع «ساعة الذكاء الاصطناعي». منظمة غير ربحية.')

NOTES = ('تحقق ٢٢ ديسمبر ٢٠٢٦: الموقع اتغير اسمه لـCodeAI، والنسخة العربية شغالة على code.org/ar. '
         'CS Discoveries لسه منشور لكن صفحته بتنصح بـAI Discoveries للعام الدراسي ٢٠٢٦–٢٧.')


def main():
    canon = json.load(open(CANON, encoding='utf-8'))
    hit = next((e for e in canon['entries'] if e['eid'] == EID), None)
    if not hit:
        raise SystemExit('%s not found' % EID)
    c = hit['views']['catalog']
    c['name'] = 'كود دوت أورج (CodeAI)'
    c['en'] = 'CodeAI (formerly Code.org)'
    c['desc'] = DESC
    c['notes'] = NOTES
    c['checked'] = '2026-12-22'
    c['link'] = 'works'
    lib = hit['views'].get('library')
    if lib:
        lib['n'] = 'كود دوت أورج (CodeAI)'
        lib['e'] = 'CodeAI (formerly Code.org)'
        lib['d'] = LIB
        lib['v'] = '2026-12-22'
    open(CANON, 'w', encoding='utf-8').write(json.dumps(canon, ensure_ascii=False, indent=1))
    print('updated %s: CodeAI rebrand + stages + Arabic + Hour of AI' % EID)


if __name__ == '__main__':
    main()
