#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يربط الصفحات اليتيمة من صفحات المحطات (الرئيسية · عن · الخصوصية · الفهرس · الأقسام · التعليم).

١٧١ صفحة كانت بترد ٢٠٠ ومفيش لينك بيوصلها: سياسات، /status، /numbers، /prompts،
/sections، /downloads، /tasks، /terms، /data-deletion، وصفحات مكتبات. اللينكات
بتتحط في الفوتر جوه بلوك معلَّم، والكتابة idempotent (تشغيل تاني ما بيغيّرش حاجة).

    python3 tools/gen_hub_links.py          # يكتب
    python3 tools/gen_hub_links.py --check  # يفشل لو ناقص
"""
import io
import os
import re
import sys

START = '<!-- HUB-LINKS:START -->'
END = '<!-- HUB-LINKS:END -->'
HUBS = ['index.html', 'about.html', 'privacy.html', 'catalog/index.html',
        'sections.html', 'edu/index.html', 'studies/index.html',
        # (١ يناير ٢٠٢٧) numbers.html بيتولّد من gen_numbers اللي بياخد بلوك
        # الفوتر من نسخة قديمة، وgen_numbers بيسبق gen_hub_links — فالبلوك
        # كان بيبقى ناقص فيه والـcanonical drift بيمسكه.
        'numbers.html']
LINKS = [
    ('/policies/', 'كل السياسات'),
    ('/policies/no-hallucination', 'سياسة منع الهلوسة'),
    ('/policies/anti-misinformation', 'ميثاق مكافحة التضليل'),
    ('/policies/assistant-privacy', 'خصوصية المساعد'),
    ('/policies/score-100', 'طريقة التقييم من ١٠٠'),
    ('/status', 'حالة الموقع'),
    ('/numbers', 'الأرقام'),
    ('/prompts/', 'قوالب البرومبت'),
    ('/sections', 'كل الأقسام'),
    ('/downloads/', 'التحميلات'),
    ('/tasks', 'المهام'),
    ('/terms', 'الشروط'),
    ('/data-deletion', 'حذف البيانات'),
    ('/books/', 'الكتب'),
    ('/refs/', 'المراجع'),
    ('/new/', 'جديد المكتبة'),   # (١ يناير ٢٠٢٧) كانت الصفحة الوحيدة بلا لينك ثابت
    ('/management/leadership', 'القيادة'),
    ('/marketing/services', 'خدمات التسويق'),
    ('/opps/opportunity', 'الفرص'),
]


def block():
    items = ''.join('<li><a href="%s">%s</a></li>' % (h, t) for h, t in LINKS)
    return ('%s\n<div class="wrap" style="padding-top:8px"><nav aria-label="صفحات الموقع">'
            '<ul class="hub-links" style="display:flex;flex-wrap:wrap;gap:6px 18px;list-style:none;'
            'margin:0;padding:0;font-size:14px">%s</ul></nav></div>\n%s' % (START, items, END))


def main():
    check = '--check' in sys.argv
    b = block()
    missing = []
    for rel in HUBS:
        if not os.path.exists(rel):
            continue
        h = io.open(rel, encoding='utf-8').read()
        if START in h and END in h:
            out = re.sub(re.escape(START) + r'.*?' + re.escape(END), lambda m: b, h, flags=re.S)
        elif '</footer>' in h:
            out = h.replace('</footer>', b + '\n</footer>', 1)
        else:
            missing.append(rel)
            continue
        if check:
            if out != h:
                missing.append(rel)
        elif out != h:
            io.open(rel, 'w', encoding='utf-8').write(out)
    if check:
        if missing:
            print('FAIL: صفحات مش محدّثة: %s' % ', '.join(missing))
            return 1
        print('OK: %d صفحة محطة فيها بلوك اللينكات' % len(HUBS))
        return 0
    print('wrote %d hub page(s); skipped %s' % (len(HUBS) - len(missing), missing or '—'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
