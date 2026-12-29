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
    main_ids = candidate_ids(open('data/candidates.json', encoding='utf-8').read()) or set()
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
    for b in pruned:
        if delete:
            r = git('push', 'origin', '--delete', b)
            print('  %s %s' % ('MERGED-مسح' if r.returncode == 0 else 'MERGED-فشل المسح', b))
        else:
            print('  MERGED (dry) %s' % b)
    for b, why in kept:
        print('  KEEP %s — %s' % (b, why))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
