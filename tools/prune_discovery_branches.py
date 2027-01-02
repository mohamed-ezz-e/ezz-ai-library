# -*- coding: utf-8 -*-
"""يمسح فروع الاكتشاف اللي محتواها بقى في main، ويسيب اللي لسه ما اتدمجش.

السبب (٢٩ ديسمبر ٢٠٢٦): `discover.yml` بيدفع فرع مرشحين كل يوم، والدمج بيحصل
بعد المراجعة (مش في نفس الـrun). الفروع بتراكم على الريموت: ٣ فروع في يومين،
وكلهم محتواهم موجود في main. الحل: مسح اللي اتدمج تلقائيًا، واللي ما اتدمجش
يفضل عشان السبب يفضل ظاهر.

  python3 tools/prune_discovery_branches.py            # جاف
  python3 tools/prune_discovery_branches.py --delete   # يمسح فعلًا
"""
import json
import subprocess
import sys

PREFIX = 'discovery/'


def git(*args):
    return subprocess.run(['git'] + list(args), capture_output=True, text=True)


def candidate_ids(text):
    try:
        d = json.loads(text)
    except ValueError:
        return None
    return {(c.get('url') or c.get('id') or c.get('name') or '') for c in d.get('candidates', [])}


def main(argv):
    delete = '--delete' in argv
    # خط الأساس هو main نفسه، مش الشغل الحالي: في الـworkflow الخطوة دي بتشتغل
    # وإحنا واقفين على فرع الاكتشاف، و`data/candidates.json` وقتها هو المرشحين
    # الجدد مش اللي في main — فالمقارنة كانت هتبقى غلط.
    base = git('show', 'origin/main:data/candidates.json').stdout
    if not base:
        base = open('data/candidates.json', encoding='utf-8').read()
    main_ids = candidate_ids(base) or set()
    refs = git('for-each-ref', '--format=%(refname:short)', 'refs/remotes/origin/' + PREFIX).stdout.split()
    if not refs:
        print('مفيش فروع اكتشاف على الريموت.')
        return 0

    pruned, kept = [], []
    for ref in refs:
        branch = ref[len('origin/'):]
        body = git('show', '%s:data/candidates.json' % ref).stdout
        ids = candidate_ids(body)
        if ids is None:
            kept.append((branch, 'مفيش ملف مرشحين صالح'))
            continue
        extra = ids - main_ids
        if extra:
            kept.append((branch, '%d مرشح مش في main' % len(extra)))
            continue
        pruned.append(branch)

    print('main فيه %d مرشح · فروع: %d · مدموج: %d · لسه: %d'
          % (len(main_ids), len(refs), len(pruned), len(kept)))
    failed = []
    for b in pruned:
        if delete:
            r = git('push', 'origin', '--delete', b)
            err = (r.stderr or '')
            # الفرع اللي اتمسح قبل كده (مرجع محلي قديم) مش فشل — الهدف اتحقق.
            if r.returncode == 0 or 'remote ref does not exist' in err:
                print('  MERGED-مسح %s' % b)
            else:
                failed.append(b)
                print('  MERGED-فشل المسح %s — %s' % (b, (r.stderr or '').strip()[:200]))
        else:
            print('  MERGED (dry) %s' % b)
    for b, why in kept:
        print('  KEEP %s — %s' % (b, why))
    # الخروج بكود غير صفر لما المسح يفشل — عشان الفشل يبان، مش يتقال «تم».
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
