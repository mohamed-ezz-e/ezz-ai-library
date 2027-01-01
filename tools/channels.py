#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""سجل القنوات: القراءة والفحص.

  python3 tools/channels.py                 # ملخص لكل قناة
  python3 tools/channels.py --check         # بوابة: السجل سليم ومفيهوش مفتاح ولا سر
  python3 tools/channels.py --get tiktok    # قناة واحدة JSON

ليه الملف ده (١ يناير ٢٠٢٧): محمد طلب سجل واحد ثابت لكل وسيلة تواصل — الحساب،
الإيميل المربوط، الأداة اللي بتنشر، مين بينشر، الحالة، وآخر نشر ناجح — عشان
محدش يدور كل مرة على «القناة دي مربوطة بإيه». أي وكيل بيقرا من هنا بدل ما يسأل.

الملف خاص: functions/_middleware.js بيرد 404 على /data/channels.json، والموقع
بينشر جذر الريبو، فأي إيميل جديد في الملف لازم يتأكد إن المسار لسه 404.
"""
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, 'data', 'channels.json')

REQUIRED = ('slug', 'name_ar', 'tool', 'publisher', 'status')
STATUSES = ('working', 'working-fragile', 'working-idle', 'degraded', 'broken',
            'manual', 'blocked', 'unknown')
# أي حقل شكله توكن أو مفتاح = فشل: الأسرار مالهاش مكان هنا، أسماء الأسرار بس.
SECRET_SHAPED = re.compile(
    r'(EAAG[A-Za-z0-9]{20,})'          # توكن فيسبوك
    r'|(\d{8,10}:[A-Za-z0-9_-]{30,})'  # توكن بوت تليجرام
    r'|(sk-[A-Za-z0-9]{20,})'          # مفاتيح OpenAI/غيره
    r'|(ghp_[A-Za-z0-9]{20,})'         # GitHub
    r'|(Bearer\s+[A-Za-z0-9._-]{20,})')


# (١ يناير ٢٠٢٧، main) أرقام التليفون للتوثيق فقط: ممنوع أي رقم في ملف متكومّت،
# ولا حتى جزء منه. الأرقام في الخزنة، والسجل بيشاور عليها بالاسم.
# (١ يناير ٢٠٢٧) حدود كلمة وهيكس: البيانات فيها SHA-256، وبصمة بتبدأ بـ«0123…»
# كانت بتتقري رقم تليفون (data/page_dates.json). الحدود بتمنع القراءة جوه هيكس
# أو جوه رقم أطول، والحماية نفسها ما اتغيرتش.
# (تفصيل:) حدود كلمة: الفحص القديم كان بيلقط رقم جوّه رقم أطول — طابع
# زمني في رابط أرشيف (١٤ رقم) اتقرا كأنه رقم تليفون، والبوابة فشلت على بيانات
# سليمة. الحدود دي بتخلي الرقم اللي واقف لوحده يعدّي واللي جوّه رقم أطول لأ،
# والحماية نفسها ما اتغيرتش (متجربة بحقن رقم مزروع → rc 1).
PHONE = re.compile(r'(?<![0-9a-fA-F])(?:\+?20)?(01[0125][0-9]{8})(?![0-9a-fA-F])')
ALLOWLIST = os.path.join(ROOT, 'data', 'public_phone_allowlist.txt')


def allowed_phones():
    try:
        with open(ALLOWLIST, encoding='utf-8') as fh:
            return {l.strip() for l in fh if l.strip() and not l.startswith('#')}
    except OSError:
        return set()


def scan_phones():
    """أي رقم مصري في ملف متكومّت ومش في قائمة الأرقام العامة = فشل."""
    ok = allowed_phones()
    bad = []
    try:
        files = subprocess.run(['git', 'ls-files'], cwd=ROOT, capture_output=True,
                               text=True, check=True).stdout.split()
    except (OSError, subprocess.CalledProcessError):
        return ['مش قادر أقرا ملفات الريبو (git ls-files)']
    for rel in files:
        if rel.endswith(('.mp4', '.jpg', '.png', '.webp', '.pdf', '.mp3', '.woff', '.woff2')):
            continue
        try:
            with open(os.path.join(ROOT, rel), encoding='utf-8', errors='ignore') as fh:
                text = fh.read()
        except OSError:
            continue
        hits = {m.group(1) for m in PHONE.finditer(text)} - ok
        if hits:
            bad.append('%s: فيه %d رقم تليفون مش في قائمة الأرقام العامة' % (rel, len(hits)))
    return bad


def load():
    with open(PATH, encoding='utf-8') as fh:
        return json.load(fh)


def get(slug):
    for c in load()['channels']:
        if c['slug'] == slug:
            return c
    raise KeyError(slug)


def check(data=None):
    """يرجع ليستة أخطاء. فاضية = سليم."""
    data = data or load()
    bad = []
    seen = set()
    for c in data.get('channels', []):
        slug = c.get('slug')
        if not slug:
            bad.append('قناة بدون slug')
            continue
        if slug in seen:
            bad.append('%s: مكرر' % slug)
        seen.add(slug)
        for k in REQUIRED:
            if not c.get(k):
                bad.append('%s: حقل ناقص %s' % (slug, k))
        if c.get('status') not in STATUSES:
            bad.append('%s: حالة غير معروفة %r' % (slug, c.get('status')))
        if c.get('email') and '@' not in str(c['email']):
            bad.append('%s: email مش عنوان' % slug)
        # قناة من غير لينك ولا هاندل مسموحة، بس لازم تكون مكتوبة في الفجوات —
        # «مش عارفها» تبقى معلنة، مش ساكتة.
        if not c.get('url') and not c.get('handle'):
            if not any(g.get('channel') == slug for g in data.get('open_gaps', [])):
                bad.append('%s: مفيش لينك ولا هاندل ومش مذكورة في open_gaps' % slug)
    if not data.get('_meta', {}).get('updated_at'):
        bad.append('_meta.updated_at ناقص — السجل بيقول عمره إمتى')
    # أرقام التليفون: صفر في السجل، وصفر في أي ملف متكومّت بره قائمة الأرقام العامة
    if PHONE.search(json.dumps(data, ensure_ascii=False)):
        bad.append('السجل نفسه فيه رقم تليفون — الأرقام في الخزنة بس، والسجل بيشاور بالاسم')
    bad.extend(scan_phones())
    # الأسرار: أي قيمة شكلها توكن = فشل، في أي مكان في الملف
    blob = json.dumps(data, ensure_ascii=False)
    for m in SECRET_SHAPED.finditer(blob):
        bad.append('الملف فيه حاجة شكلها مفتاح/توكن (%s…) — الأسرار في أسرار المستودع بس'
                   % m.group(0)[:8])
    return bad


def main(argv):
    args = argv[1:]
    data = load()
    if '--check' in args:
        bad = check(data)
        if bad:
            print('FAIL: سجل القنوات فيه %d مشكلة' % len(bad))
            for b in bad:
                print(' -', b)
            return 1
        print('OK: سجل القنوات سليم (%d قناة · %d إيميل · %d فجوة مفتوحة)'
              % (len(data['channels']), len(data.get('emails', [])), len(data.get('open_gaps', []))))
        return 0
    if '--get' in args:
        print(json.dumps(get(args[args.index('--get') + 1]), ensure_ascii=False, indent=1))
        return 0
    for c in data['channels']:
        last = (c.get('last_success') or {}).get('at') or '—'
        print('%-10s %-16s %-14s %s' % (c['slug'], c['status'], last, c.get('handle') or '—'))
    gaps = data.get('open_gaps', [])
    if gaps:
        print('\nفجوات مفتوحة: %d' % len(gaps))
        for g in gaps:
            print(' - %-10s %s (%s)' % (g.get('channel'), g.get('what'), g.get('owner')))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
