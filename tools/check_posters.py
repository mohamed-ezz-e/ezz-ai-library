#!/usr/bin/env python3
"""Refuse to publish a poster or a caption whose numbers drifted from the data.

Three checks, all fatal:

  1. data/post_images.json still matches the numbers the data files produce, so
     nobody hand-edits the registry;
  2. every fb/lib-*.jpg is byte-for-byte the image the registry recorded, so a
     poster edited in a design tool instead of regenerated fails here;
  3. data/post_queue.json captions still match the data (sync_queue_numbers).

Run it before any publish. Exit code 1 on the first drift found.
"""
import json
import subprocess
import sys

ROOT = __file__.rsplit('/tools/', 1)[0]
sys.path.insert(0, ROOT + '/tools')
import gen_posters  # noqa: E402

KEYS = ('all', 'inside', 'verified', 'libraries')


def main():
    bad = []
    table = gen_posters.numbers()
    with open(ROOT + '/data/post_images.json', encoding='utf-8') as f:
        registry = json.load(f)['images']

    for path, entry in sorted(registry.items()):
        if entry.get('kind') == 'cover':
            continue
        section = path.split('lib-')[1].split('.jpg')[0]
        want = table.get(section)
        if not want:
            bad.append('%s: لا قسم مطابق في البيانات' % path)
            continue
        for k in KEYS:
            if entry.get(k) != want[k]:
                bad.append('%s: %s مسجّل %s والبيانات تقول %s'
                           % (path, k, entry.get(k), want[k]))
        actual = gen_posters.sha256(ROOT + '/' + path)
        if actual != entry.get('sha256'):
            bad.append('%s: الصورة اتعدّلت بعد التوليد (sha256 مختلف) - شغّل tools/gen_posters.py' % path)

    for section in table:
        path = 'fb/lib-%s.jpg' % section
        if section != 'earn' and path not in registry:
            bad.append('%s: صورة موجودة في البيانات وغير مسجّلة' % path)

    queue = subprocess.run([sys.executable, ROOT + '/tools/sync_queue_numbers.py', '--check'],
                           cwd=ROOT, capture_output=True, text=True)
    if queue.returncode != 0:
        bad.append('كابشنات الطابور فيها أرقام قديمة:\n' + (queue.stdout + queue.stderr).strip())

    if bad:
        print('FAIL: أرقام غير مطابقة للبيانات')
        for b in bad:
            print(' -', b)
        return 1
    posters = sum(1 for e in registry.values() if e.get('kind') != 'cover')
    print('OK: poster numbers, poster images and queue captions all match the data (%d posters)'
          % posters)
    return 0


if __name__ == '__main__':
    sys.exit(main())
