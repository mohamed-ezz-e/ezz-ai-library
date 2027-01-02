#!/usr/bin/env python3
"""Fill in the Project Gutenberg card (LANG-0016): formats, copyright caveat, languages.

  python3 tools/update_gutenberg_card.py

Checked 2026-12-22 on gutenberg.org: 79,824 free eBooks; each book offers read-online,
EPUB3, plain text, EPUB for older e-readers, Kindle kf8, older-Kindle, and HTML zip;
there is a browse-by-language section (Arabic included); and the terms of use warn
that non-US readers must check their own country's copyright law. Idempotent.
"""
import json

CANON = 'data/canonical.json'
EID = 'LANG-0016'

DESC = ('أكثر من ٧٩٨٢٤ كتاب مجاني في الملك العام (رقم الموقع الرسمي في ٢٢ ديسمبر ٢٠٢٦)، '
        'للمطالعة والبحث والتحميل. الصيغ المتاحة لكل كتاب: قراءة أونلاين في المتصفح، '
        'EPUB3، نص عادي (Plain Text)، EPUB للأجهزة القديمة، Kindle (kf8) والكيندل الأقدم، '
        'وHTML مضغوط. فيه قسم «تصفح حسب اللغة» فيه لغات غير الإنجليزية ومنها العربية. '
        'تحذير مهم: الموقع أمريكي والملك العام بيختلف من بلد لبلد — شروط الاستخدام بتقول '
        'حرفيًا إن غير الأمريكيين لازم يراجعوا قوانين حقوق النشر في بلدهم قبل الوصول لأي '
        'كتاب، لأن بعض المحتوى قد يكون محميًا في بلاد تانية.')

NOTES = ('تحقق ٢٢ ديسمبر ٢٠٢٦: الصيغ من صفحة كتاب نموذجية (Pride and Prejudice) وفيه '
         'قراءة أونلاين مباشرة. تحذير حقوق النشر من صفحة terms_of_use: '
         '"Non-US persons are advised to check copyright laws of their country".')

LIB = ('أكثر من ٧٩٨٢٤ كتاب مجاني في الملك العام بصيغ EPUB وKindle ونص عادي وHTML، '
       'وفيه كتب بلغات غير الإنجليزية. راجع حقوق النشر في بلدك قبل التحميل.')


def main():
    canon = json.load(open(CANON, encoding='utf-8'))
    hit = next((e for e in canon['entries'] if e['eid'] == EID), None)
    if not hit:
        raise SystemExit('%s not found' % EID)
    c = hit['views']['catalog']
    c['desc'] = DESC
    c['notes'] = NOTES
    c['lang'] = 'multi'
    c['lang_ar'] = 'متعدد اللغات'
    c['checked'] = '2026-12-22'
    c['link'] = 'works'
    lib = hit['views'].get('library')
    if lib:
        lib['d'] = LIB
        lib['l'] = 'متعدد'
        lib['v'] = '2026-12-22'
    open(CANON, 'w', encoding='utf-8').write(json.dumps(canon, ensure_ascii=False, indent=1))
    print('%s: formats + copyright caveat + languages' % EID)


if __name__ == '__main__':
    main()
