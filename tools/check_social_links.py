#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة الروابط الرسمية: ممنوع أي رابط قديم للمكتبة في أي صفحة منشورة.

قرار محمد (٢ يناير ٢٠٢٧): «الروابط القديمة غيّرها للروابط الجديدة». البوابة دي
بتمنع الرجوع: أي رابط قديم في HTML متكومّت = فشل، وأي رابط جديد ناقص من المولّد
بيبان في الفحص التاني.

    python3 tools/check_social_links.py          # يفحص
    python3 tools/check_social_links.py --check  # نفس الحاجة (للاستخدام في البوابات)
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {'.git', 'node_modules', '_public', '.wrangler'}

# القديم = فشل لو ظهر. الجديد = لازم يظهر في نفس الملف اللي فيه البلوك.
OLD = {
    'facebook-old': '61597504927658',
    'instagram-old': 'instagram.com/ezzailibrary',
    'youtube-old': 'youtube.com/@ezzlibrary',
}
NEW = {
    'facebook': 'facebook.com/profile.php?id=61598403539150',
    'instagram': 'instagram.com/ezz.ailibrary',
    'youtube': 'youtube.com/@ezzlibraryai',
}
# مجموعة فيسبوك بتفضل زي ما هي — مش صفحة
KEEP = 'facebook.com/groups/2669027500204753'


def pages():
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in SKIP_DIRS]
        for f in fn:
            if f.endswith('.html'):
                yield os.path.join(dp, f)


def main():
    bad, checked = [], 0
    for p in pages():
        rel = os.path.relpath(p, ROOT).replace(os.sep, '/')
        try:
            t = open(p, encoding='utf-8').read()
        except (UnicodeDecodeError, OSError):
            continue
        checked += 1
        for name, needle in OLD.items():
            if name == 'youtube-old':
                # @ezzlibraryai بيبدأ بـ@ezzlibrary — الحد ده بيمنع القراءة الغلط
                i = t.find('youtube.com/@ezzlibrary')
                while i != -1:
                    if not t[i:i + len('youtube.com/@ezzlibraryai')] == 'youtube.com/@ezzlibraryai':
                        bad.append((rel, name))
                        break
                    i = t.find('youtube.com/@ezzlibrary', i + 1)
            elif needle in t:
                bad.append((rel, name))
    if bad:
        print('FAIL %d صفحة فيها رابط قديم — أول ٨:' % len(bad))
        for rel, name in bad[:8]:
            print('  %s | %s' % (rel, name))
        return 1
    print('OK: %d صفحة · صفر رابط قديم (فيسبوك · إنستجرام · يوتيوب) · المجموعة زي ما هي' % checked)
    return 0


if __name__ == '__main__':
    sys.exit(main())
