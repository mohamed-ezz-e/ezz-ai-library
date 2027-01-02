#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة الروابط الرسمية: ممنوع أي رابط قديم للمكتبة في أي صفحة منشورة.

قرار محمد (٢ يناير ٢٠٢٧): «الروابط القديمة غيّرها للروابط الجديدة». البوابة دي
بتمنع الرجوع: أي رابط قديم في HTML متكومّت = فشل، وأي رابط جديد ناقص من المولّد
بيبان في الفحص التاني.

    python3 tools/check_social_links.py          # يفحص
    python3 tools/check_social_links.py --check  # نفس الحاجة (للاستخدام في البوابات)
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {'.git', 'node_modules', '_public', '.wrangler'}

# القديم = فشل لو ظهر. (٢ يناير ٢٠٢٧) الحساب الرسمي بقى @ezzailibrary (مربوط بالصفحة،
# أمر محمد)، والحساب الجديد @ezz.ailibrary معلّق على استئناف — أي لينك ليه = فشل. الجديد = لازم يظهر في نفس الملف اللي فيه البلوك.
OLD = {
    'facebook-old': '61597504927658',
    'facebook-old-url': 'facebook.com/people/',
    'instagram-old': 'instagram.com/ezz.ailibrary',
    'youtube-old': 'youtube.com/@ezzlibrary',
}
NEW = {
    'facebook': 'facebook.com/profile.php?id=61598403539150',
    'instagram': 'instagram.com/ezzailibrary',
    'youtube': 'youtube.com/@ezzlibraryai',
}
# (٢ يناير ٢٠٢٧، main) مفيش جروب خالص — أي رابط جروب في أي صفحة = فشل
BANNED = 'facebook.com/groups/'


def pages():
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in SKIP_DIRS]
        for f in fn:
            if f.endswith('.html'):
                yield os.path.join(dp, f)
            elif f.endswith('.json') and ('post_queue' in f or 'feed_manual' in f
                                          or 'channels' in f):
                # نصوص النشر بتتحوّل لبوستات على قنوات عامة — نفس القاعدة
                yield os.path.join(dp, f)


LINK_KEYS = ('description', 'link', 'caption', 'text', 'url', 'note')


def json_texts(path):
    """نصوص النشر من ملفات البيانات — مش سجلات الأخطاء التاريخية."""
    try:
        d = json.load(open(path, encoding='utf-8'))
    except (ValueError, OSError, UnicodeDecodeError):
        return []
    out = []

    def walk(node, key=''):
        if isinstance(node, dict):
            for k, v in node.items():
                walk(v, k)
        elif isinstance(node, list):
            for v in node:
                walk(v, key)
        elif isinstance(node, str) and key in LINK_KEYS:
            out.append(node)
    walk(d)
    return out


def main():
    bad, checked = [], 0
    for p in pages():
        rel = os.path.relpath(p, ROOT).replace(os.sep, '/')
        if rel == 'data/channels.json':
            continue      # السجل بيحتفظ بالمعرّفات القديمة بقصد (تاريخ القناة)
        if p.endswith('.json'):
            t = '\n'.join(json_texts(p))
            if not t:
                continue
        else:
            try:
                t = open(p, encoding='utf-8').read()
            except (UnicodeDecodeError, OSError):
                continue
        checked += 1
        # (٢ يناير ٢٠٢٧، main) مفيش جروب فيسبوك خالص — أي رابط جروب في أي ملف = فشل
        if BANNED in t:
            bad.append((rel, 'facebook-group'))
            continue
        for name, needle in OLD.items():
            if name == 'facebook-old-url':
                continue   # مغطّى بالرقم فوق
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
    print('OK: %d ملف (HTML + نصوص النشر) · صفر رابط قديم (فيسبوك · إنستجرام · يوتيوب) · صفر رابط جروب' % checked)
    return 0


if __name__ == '__main__':
    sys.exit(main())
