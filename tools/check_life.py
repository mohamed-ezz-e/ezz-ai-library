#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""فحص قسم دليل الخدمات (life/) بعد التوليد.

  python3 tools/check_life.py .

القواعد اللي بيفشل عليها:
  * كل صفحة في القسم لازم تعرض تاريخ تحقق ظاهر («آخر فحص للرابط») — مش صفحة واحدة بس.
  * عدد كروت الخدمات في كل صفحة فرعية لازم يساوي عددها في البيانات.
  * حالة الرابط تتعرض بالعربي، ممنوع تظهر قيمة إنجليزية خام زي works/ok.
  * الخدمات اللي اتشالت متظهرش في أي صفحة، ومحسوبة على صفحة القسم.
"""
import io
import json
import os
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
D = json.load(io.open(os.path.join(ROOT, 'data/life_services.json'), encoding='utf-8'))
SUBS = [s['key'] for s in D['subsections']]
SVCS = D['services']
REMOVED = D.get('removed', [])
OUT = os.path.join(ROOT, 'life')

fails = []


def read(name):
    return io.open(os.path.join(OUT, name + '.html'), encoding='utf-8').read()


def check(name):
    try:
        return read(name)
    except IOError:
        fails.append('%s.html: الصفحة مش موجودة' % name)
        return ''


for page in ['index', 'search', 'guide', 'authorities'] + SUBS:
    t = check(page)
    if t and 'آخر فحص للرابط' not in t:
        fails.append('%s.html: مفيش تاريخ تحقق ظاهر' % page)

for key in SUBS:
    t = check(key)
    if not t:
        continue
    want = len([s for s in SVCS if s['sub'] == key])
    got = t.count('class="svc"')
    if got != want:
        fails.append('%s.html: %d كارت، والبيانات فيها %d' % (key, got, want))
    if t.count('آخر فحص للرابط') < want + 1:
        fails.append('%s.html: تاريخ التحقق مش ظاهر على كل خدمة (%d مرة لـ%d خدمة)'
                     % (key, t.count('آخر فحص للرابط'), want))
    for raw in ('>works<', '>ok<', '>legacy<'):
        if raw in t:
            fails.append('%s.html: حالة الرابط ظاهرة بالإنجليزي (%s)' % (key, raw.strip('<>')))

for r in REMOVED:
    for page in ['index', 'search', 'guide'] + SUBS:
        t = read(page) if os.path.exists(os.path.join(OUT, page + '.html')) else ''
        if r['id'] in t or r['url'] in t:
            fails.append('%s.html: الخدمة المشالة %s لسه ظاهرة' % (page, r['id']))

# --- بوابة الجهات: خدمة جهتها مش موجودة، أو جهة معروضة بلا بيانات تواصل متحققة ---
AUT = {a['id']: a for a in json.load(io.open(os.path.join(ROOT, 'data/life_authorities.json'),
                                             encoding='utf-8'))['authorities']}
PLACEHOLDER = ('الجهة لا تنشر', 'لا تنشر', 'غير متاح')


def real(v):
    v = (v or '').strip()
    return bool(v) and not any(v.startswith(x) for x in PLACEHOLDER)


for s in SVCS:
    a = s.get('authority')
    if not a:
        continue
    if a not in AUT:
        fails.append('%s: الجهة %s مش موجودة في ملف الجهات' % (s['id'], a))
        continue
    rec = AUT[a]
    if not rec.get('verified'):
        fails.append('%s: الجهة %s بلا تاريخ تحقق' % (s['id'], a))
    if not any(real(rec.get(k)) for k in ('hotline', 'service_lines', 'email', 'address', 'complaints')):
        fails.append('%s: الجهة %s معروضة على الكارت ومفيهاش أي بيانات تواصل متحققة' % (s['id'], a))

if fails:
    print('FAIL قسم دليل الخدمات: %d مشكلة' % len(fails))
    for f in fails:
        print('  -', f)
    sys.exit(1)

print('OK %d صفحة · %d خدمة · %d مشالة · كل صفحة بتعرض تاريخ تحققها'
      % (len(SUBS) + 4, len(SVCS), len(REMOVED)))
