#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تهنئة رأس السنة على الرئيسية — بتنتهي لوحدها بتاريخ مكتوب هنا.

طلب محمد (١ يناير ٢٠٢٧): تهنئة من المكتبة على الموقع، بسيطة ومش نافذة ومش
بتغطي حاجة، وماتأثرش على السرعة (نص بس، مفيش صورة ولا طلب شبكة).

التاريخ:
  START — أول يوم تظهر فيه.
  END   — أول يوم تختفي فيه. بعد END الأداة بتشيل الكتلة من الملف خالص،
          فالصفحة بترجع زي ما كانت بالحرف. مفيش اعتماد على إن حد يفتكر يشيلها.
"""
import datetime
import io
import os
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
START = datetime.date(2026, 12, 28)
END = datetime.date(2027, 1, 15)          # أول يوم مابتظهرش فيه
MARK_S = '<!-- ny-greeting -->'
MARK_E = '<!-- /ny-greeting -->'
PAGE = os.path.join(ROOT, 'index.html')

BLOCK = (MARK_S +
         '<p class="ny-greet" style="margin:10px auto 0;max-width:640px;font-weight:700;'
         'font-size:15px;color:var(--c-gold-300);text-align:center">كل عام وأنت بخير، وسنة جديدة مليانة معرفة</p>' +
         MARK_E)


def main():
    today = datetime.date.today()
    src = io.open(PAGE, encoding='utf-8').read()
    has = MARK_S in src
    want = START <= today < END
    if want and not has:
        anchor = '<p class="tagline"'
        i = src.find(anchor)
        if i < 0:
            print('ny_greeting: مفيش tagline — مفيش مكان للتهنئة')
            return 1
        j = src.find('\n', i)
        out = src[:j + 1] + BLOCK + '\n' + src[j + 1:]
        io.open(PAGE, 'w', encoding='utf-8').write(out)
        print('ny_greeting: ظهرت (تنتهي %s)' % END.isoformat())
    elif not want and has:
        a = src.index(MARK_S)
        b = src.index(MARK_E) + len(MARK_E)
        while b < len(src) and src[b] in '\r\n':
            b += 1
        io.open(PAGE, 'w', encoding='utf-8').write(src[:a] + src[b:])
        print('ny_greeting: اتشالت (%s)' % today.isoformat())
    else:
        print('ny_greeting: %s (نهاية %s)' % ('ظاهرة' if want else 'مش موجودة', END.isoformat()))
    return 0


if __name__ == '__main__':
    sys.exit(main())
