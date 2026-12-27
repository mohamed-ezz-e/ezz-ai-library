#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة المشاركة — كل مورد منشور لازم يطلع معاه «شارك عبر»: واتساب · تليجرام · إيميل.

قاعدة دائمة (محمد، ٢٧ ديسمبر ٢٠٢٦): أي مورد بيتضاف للمكتبة — أداة أو كتاب أو موقع أو PDF —
لازم ياخد الأزرار أوتوماتيك من الرينديرر، واللي بيتبعت لازم يكون فيه اسم المكتبة ورابطها.

  python3 tools/check_share_buttons.py .        # 0 = تمام · 1 = ناقص

بنتأكد من الحاجات اللي بتفشل فعليًا لو حد نسي:
  * كل رينديرر (app.js للمكتبة · catalog/assets/catalog.js للفهرس) فيه shareBlock.
  * shareBlock متنادى جوه قالب البطاقة (مش معرّف ومتسيّب).
  * التلات أزرار موجودة: wa.me · t.me/share · mailto.
  * الاسم والختم: SHARE_BRAND + تحويل الرابط لمطلق (new URL).
  * الـCSS فيه .share و.share-h و.share-btn في الملفين.
  * AGENTS.md فيه القاعدة.
"""
import os
import sys

RENDERERS = ('app.js', 'catalog/assets/catalog.js')
CSS = ('style.css', 'catalog/assets/catalog.css')
NEEDED_LINKS = ('https://wa.me/?text=', 'https://t.me/share/url?url=', 'mailto:?')


def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


def main(root):
    os.chdir(root)
    fails = []
    for p in RENDERERS:
        if not os.path.exists(p):
            fails.append('%s مش موجود' % p)
            continue
        s = read(p)
        if 'function shareBlock' not in s:
            fails.append('%s: مفيش shareBlock' % p)
            continue
        if s.count('shareBlock(') < 2:          # التعريف + نداء واحد على الأقل
            fails.append('%s: shareBlock معرّف بس مش متنادى في قالب البطاقة' % p)
        for needle in NEEDED_LINKS:
            if needle not in s:
                fails.append('%s: ناقص زر %s' % (p, needle))
        if 'SHARE_BRAND' not in s:
            fails.append('%s: مفيش ختم اسم المكتبة (SHARE_BRAND)' % p)
        if 'new URL(' not in s:
            fails.append('%s: الرابط مش بيتحول لمطلق — المشاركة هتطلع برابط ناقص' % p)
        if 'شارك عبر' not in s:
            fails.append('%s: مفيش عنوان «شارك عبر»' % p)
    for c in CSS:
        if not os.path.exists(c):
            fails.append('%s مش موجود' % c)
            continue
        t = read(c)
        for sel in ('.share{', '.share-h{', '.share-btn{'):
            if sel not in t:
                fails.append('%s: ناقص %s' % (c, sel))
    if os.path.exists('AGENTS.md'):
        if 'شارك عبر' not in read('AGENTS.md'):
            fails.append('AGENTS.md: قاعدة المشاركة مش مكتوبة')
    else:
        fails.append('AGENTS.md مش موجود')

    if fails:
        print('FAIL: المشاركة ناقصة — %d مشكلة' % len(fails))
        for f in fails:
            print('  -', f)
        return 1
    print('OK: كل رينديرر فيه «شارك عبر» بواتساب وتليجرام وإيميل، برابط مطلق وختم المكتبة، والقاعدة في AGENTS.md')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
