#!/usr/bin/env python3
"""Refresh the Ollama card (DEV-0070): MIT license, hardware needs, offline nuance.

  python3 tools/update_ollama_card.py

Checked 2026-12-22: github.com/ollama/ollama is MIT (191k stars, active), and
docs.ollama.com shows a 70B model taking 42 GB of memory. Idempotent.
"""
import json

CANON = 'data/canonical.json'
EID = 'DEV-0070'

DESC = ('برنامج مجاني ومفتوح المصدر (رخصة MIT) بيشغّل نماذج لغوية مفتوحة على جهازك بأمر واحد، '
        'من غير حساب ولا مفتاح API ولا رصيد، وبرومبتاتك مش بتتخزن ومش بتستخدم للتدريب. '
        'بيحتاج جهاز قوي: حجم الموديل في الذاكرة بيكبر مع حجمه — المثال الرسمي في وثائقهم إن '
        'موديل llama3 بحجم 70B بياخد 42 جيجا، فالموديلات الكبيرة عايزة رام كبيرة وكارت رسومات، '
        'والصغيرة بتشتغل على جهاز عادي. النماذج بتتحمّل مرة واحدة وبعدها تشتغل أوفلاين.')

NOTES = ('تحقق ٢٢ ديسمبر ٢٠٢٦: رخصة MIT من مستودع GitHub (١٩١٠٨٢ نجمة، آخر دفع نفس اليوم). '
         'حجم الذاكرة من صفحة الأسئلة الشائعة في docs.ollama.com.')


def main():
    canon = json.load(open(CANON, encoding='utf-8'))
    hit = next((e for e in canon['entries'] if e['eid'] == EID), None)
    if not hit:
        raise SystemExit('%s not found' % EID)
    c = hit['views']['catalog']
    c['desc'] = DESC
    c['notes'] = NOTES
    c['type'] = 'برنامج'
    c['tags'] = [c['sub'], c['type'], c['cost_ar']]
    c['checked'] = '2026-12-22'
    c['link'] = 'works'
    lib = hit['views'].get('library')
    if lib:
        lib['d'] = ('تشغيل نماذج لغوية مفتوحة على جهازك مجانًا (MIT). الخصوصية كاملة، '
                    'لكن محتاج رام/كارت رسومات للموديلات الكبيرة.')
        lib['t'] = 'برنامج'
        lib['f'] = 'مفتوح المصدر'
        lib['v'] = '2026-12-22'
    open(CANON, 'w', encoding='utf-8').write(json.dumps(canon, ensure_ascii=False, indent=1))
    print('%s: MIT + hardware needs + offline nuance' % EID)


if __name__ == '__main__':
    main()
