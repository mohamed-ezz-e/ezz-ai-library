#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يربط صفحات مواد التعليم (156 صفحة) بصفحة /edu/.

الصفحات دي كانت يتيمة: بترد ٢٠٠ ومفيش لينك واحد بيوصلها من أي مكان، يعني
مش موجودة للزائر ولا للفهرس. الأرقام بتتقرا من الصفحات نفسها (العنوان:
«المادة — الصف — مكتبة عز») ومفيش قائمة مكتوبة بالإيد.

    python3 tools/gen_edu_subjects_links.py          # يكتب
    python3 tools/gen_edu_subjects_links.py --check  # يفشل لو مش محدّث
"""
import glob
import io
import os
import re
import sys

START = '<!-- EDU-SUBJECTS:START -->'
END = '<!-- EDU-SUBJECTS:END -->'
PAGE = 'edu/index.html'
GRADE_ORDER = ['KG1', 'KG2', 'مراحل التهيئة',
               'الصف الأول الابتدائي', 'الصف الثاني الابتدائي', 'الصف الثالث الابتدائي',
               'الصف الرابع الابتدائي', 'الصف الخامس الابتدائي', 'الصف السادس الابتدائي',
               'الصف الأول الإعدادي', 'الصف الثاني الإعدادي', 'الصف الثالث الإعدادي',
               'الصف الأول الثانوي', 'الصف الثاني الثانوي', 'الصف الثالث الثانوي']


def subjects(root='.'):
    out = []
    for p in sorted(glob.glob(os.path.join(root, 'edu', 'subjects', '*.html'))):
        h = io.open(p, encoding='utf-8').read()
        m = re.search(r'<title>([^<]*)</title>', h)
        if not m:
            continue
        parts = [x.strip() for x in m.group(1).split('—')]
        subject = parts[0]
        grade = parts[1] if len(parts) > 1 else 'أخرى'
        rel = '/edu/subjects/' + os.path.basename(p)[:-5]
        out.append((grade, subject, rel))
    return out


def block(rows):
    grades = {}
    for grade, subject, rel in rows:
        grades.setdefault(grade, []).append((subject, rel))
    order = [g for g in GRADE_ORDER if g in grades] + sorted(g for g in grades if g not in GRADE_ORDER)
    lines = [START,
             '<section class="block" id="edu-subjects"><h2>المواد الدراسية — كل الصفوف</h2>',
             '<p class="lede">%d صفحة مادة من KG1 لحد الثانوي: شرح، مصادر، تدريبات، ووسائل لكل مادة.</p>'
             % len(rows)]
    for g in order:
        items = sorted(grades[g], key=lambda x: x[0])
        lines.append('<h3>%s <small>(%d مادة)</small></h3><ul class="edu-subj">' % (g, len(items)))
        for subject, rel in items:
            lines.append('<li><a href="%s">%s</a></li>' % (rel, subject))
        lines.append('</ul>')
    lines += ['</section>', END]
    return '\n'.join(lines)


def main():
    check = '--check' in sys.argv
    rows = subjects()
    new_block = block(rows)
    h = io.open(PAGE, encoding='utf-8').read()
    if START in h and END in h:
        out = re.sub(re.escape(START) + r'.*?' + re.escape(END), lambda m: new_block, h, flags=re.S)
    else:
        anchor = '<h2>ما الذي ينقص هذا القسم؟</h2>'
        if anchor in h:
            out = h.replace(anchor, new_block + '\n' + anchor, 1)
        else:
            out = h.replace('</main>', new_block + '\n</main>', 1)
    if check:
        if out != h:
            print('FAIL: /edu/ مش محدّث — شغّل tools/gen_edu_subjects_links.py')
            return 1
        print('OK: %d صفحة مادة مربوطة من /edu/' % len(rows))
        return 0
    if out != h:
        io.open(PAGE, 'w', encoding='utf-8').write(out)
        print('wrote %s — %d صفحة مادة في %d صف' % (PAGE, len(rows), len({r[0] for r in rows})))
    else:
        print('already current — %d صفحة' % len(rows))
    return 0


if __name__ == '__main__':
    sys.exit(main())
