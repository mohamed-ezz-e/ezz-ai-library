#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""فحص وسم الكوميت (Owner / Item) — مواصفة main المعتمدة ٣٠ ديسمبر ٢٠٢٦.

كل كوميت لازم يقول مين مسؤوله (`Owner:`) وأي بند في الخطة (`Item:`)، في جسم
الرسالة مش في العنوان. السبب: كل الكوميتات بتيجي من ezz-bot، فمن غير الوسم
مفيش طريقة أعرف مين عمل إيه.

    python3 tools/check_commit_trailer.py                 # آخر كوميت (HEAD)
    python3 tools/check_commit_trailer.py --last 10       # آخر ١٠
    python3 tools/check_commit_trailer.py --range A..B    # نطاق (اللي بيستخدمه CI)

المرحلتين:
  • من دلوقتي لحد ١ يناير ٢٠٢٧: تحذير بس، والخروج بكود ٠.
  • من ٢ يناير ٢٠٢٧: الوسم الناقص أو اسم مش في data/owners.json = فشل (كود ١).

الاستثناءات:
  • كوميت فيه `[skip-owner-check]` في رسالته.
  • heartbeat — العنوان بيبدأ بـheartbeat أو chore(heartbeat).
  • أي كوميت مش على main — بيتفلتر في الوركفلو نفسه (الفحص ده مش بيتنادى عليه).

ملاحظة مقصودة (main، ٣٠ ديسمبر): `data/post_queue.json` **مش** مستثنى. المواصفة
الأصلية كانت بتستثنيه، لكن main قال بعدها إن كوميت بيغيّر نص بوست معتمد لازم
ياخد اسم وكيل — «أتمتة» على تغيير محتوى بتلغي معنى الوسم.
"""
import json
import os
import re
import subprocess
import sys
import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OWNERS = os.path.join(ROOT, 'data', 'owners.json')
HARD_FROM = datetime.date(2027, 1, 2)
SKIP_TOKEN = '[skip-owner-check]'
HEARTBEAT = re.compile(r'^(heartbeat|chore\(heartbeat\))', re.I)


def git(*args):
    return subprocess.run(['git'] + list(args), capture_output=True, text=True,
                          cwd=ROOT).stdout


def commits_from_args(argv):
    if '--range' in argv:
        rng = argv[argv.index('--range') + 1]
        out = git('log', '--format=%H', rng)
    elif '--last' in argv:
        n = argv[argv.index('--last') + 1]
        out = git('log', '--format=%H', '-n', str(n))
    else:
        out = git('log', '--format=%H', '-n', '1')
    return [h for h in out.split() if h]


def parse(sha):
    msg = git('show', '-s', '--format=%B', sha)
    subject = msg.split('\n', 1)[0].strip()
    body = msg.split('\n\n', 1)[1] if '\n\n' in msg else ''
    owner = re.search(r'^Owner:\s*(.+)$', body, re.M)
    item = re.search(r'^Item:\s*(.+)$', body, re.M)
    return (subject,
            owner.group(1).strip() if owner else None,
            item.group(1).strip() if item else None)


def main(argv):
    names = {o['name'] for o in json.load(open(OWNERS, encoding='utf-8'))['owners']}
    hard = datetime.date.today() >= HARD_FROM
    problems = 0
    checked = 0
    for sha in commits_from_args(argv):
        subject, owner, item = parse(sha)
        if SKIP_TOKEN in subject or HEARTBEAT.match(subject):
            print('SKIP %s %s' % (sha[:9], subject[:70]))
            continue
        checked += 1
        bad = []
        if not owner:
            bad.append('Owner ناقص')
        elif owner not in names:
            bad.append('Owner مش في data/owners.json: %s' % owner)
        if not item:
            bad.append('Item ناقص')
        if bad:
            problems += 1
            print('%s %s %s — %s' % ('FAIL' if hard else 'WARN',
                                     sha[:9], subject[:60], ' · '.join(bad)))
        else:
            print('OK   %s %s — %s / %s' % (sha[:9], subject[:50], owner, item))
    print('—' * 50)
    print('%d كوميت مفحوص · %d مشكلة · المرحلة: %s'
          % (checked, problems, 'فشل إجباري' if hard else 'تحذير (لحد ١ يناير ٢٠٢٧)'))
    return 1 if (problems and hard) else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
