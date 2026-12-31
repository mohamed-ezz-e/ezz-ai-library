#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة الهيكس الخام في CSS.

كل لون في ملفات CSS لازم يبقى توكن (var(--x)). الملفات اللي فيها هيكس خام
مسموح بيها بحد أقصى متسجّل في tools/css_hex_allowance.json — وأي زيادة عن
الحد ده تفشل. الهدف: يمنع إن كوميت بيانات أو دمج غلط يرجّع ملف CSS لنسخة
قديمة فيها ألوان مكتوبة بالإيد (حصل فعلًا في lit/islamic/life).

  python3 tools/check_css_hex.py            # فحص
  python3 tools/check_css_hex.py --update   # تحديث حدود السماح بعد تخفيض مقصود
"""
import json
import os
import re
import sys

ALLOW = 'tools/css_hex_allowance.json'
HEX = re.compile(r'#[0-9a-fA-F]{3,8}\b')
# الهيكس اللي جوّه تعليق مش لون مستخدم: التعليقات بتشرح نسب التباين وبتذكر
# الألوان نفسها، فعدّها كان بيفشل البوابة على ملف سليم (٣٠ ديسمبر).
COMMENT = re.compile(r'/\*.*?\*/', re.S)
# (١ يناير ٢٠٢٧) البوابة كانت بتفحص .css بس، فـ`#3A4A66` في sections.html:39
# عدّى وساب ٢٧ عقدة نص عند 1.91:1 في الوضع الليلي. HTML بقى مشمول.
HCOMMENT = re.compile(r'<!--.*?-->', re.S)
STYLE = re.compile(r'<style[^>]*>(.*?)</style>', re.S)
STYLEATTR = re.compile(r'style\s*=\s*"([^"]*)"', re.S)


def scan(root='.'):
    out = {}
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in ('.git', 'node_modules', 'tools', 'pagefind')]
        for f in files:
            if not (f.endswith('.css') or f.endswith('.html')):
                continue
            p = os.path.relpath(os.path.join(base, f), root).replace(os.sep, '/')
            txt = open(os.path.join(base, f), encoding='utf-8', errors='ignore').read()
            txt = COMMENT.sub('', txt)
            if f.endswith('.html'):
                # في HTML بنعدّ الهيكس اللي جوّه CSS بس: بلوكات <style> وخصائص style=""
                # (هو ده اللي بيتحوّل لتوكن. ألوان SVG المضمّنة بند تاني.)
                h = HCOMMENT.sub('', txt)
                parts = [m.group(1) for m in STYLE.finditer(h)] + [m.group(1) for m in STYLEATTR.finditer(h)]
                txt = '\n'.join(parts)
            n = len(HEX.findall(txt))
            if n:
                out[p] = n
    return out


def main():
    update = '--update' in sys.argv
    cur = scan('.')
    if update:
        note = ''
        if os.path.exists(ALLOW):
            try:
                note = json.load(open(ALLOW, encoding='utf-8')).get('_note', '')
            except Exception:
                note = ''
        cur['_note'] = note
        json.dump(cur, open(ALLOW, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)
        counts = {k: v for k, v in cur.items() if k != '_note'}
        print('hex allowance updated: %d file(s) — CSS وHTML — %d hex' % (len(counts), sum(counts.values())))
        return 0
    if not os.path.exists(ALLOW):
        print('FAIL: %s مش موجود — شغّل --update مرة واحدة' % ALLOW)
        return 1
    allow = json.load(open(ALLOW, encoding='utf-8'))
    bad = []
    for p, n in sorted(cur.items()):
        lim = allow.get(p, 0)
        if n > lim:
            bad.append('%s: %d هيكس خام (الحد %d)' % (p, n, lim))
    if bad:
        print('FAIL: هيكس خام زيادة عن الحد — الملفات دي رجعت لنسخة قديمة أو اتكتبت بالإيد (CSS أو HTML):')
        for b in bad:
            print('  ' + b)
        return 1
    print('PASS: هيكس في حدوده (%d ملف مسموح — CSS وHTML، %d هيكس)' % (len(cur), sum(cur.values())))
    return 0


if __name__ == '__main__':
    sys.exit(main())
