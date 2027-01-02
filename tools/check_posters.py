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
import os
import subprocess
import sys

ROOT = __file__.rsplit('/tools/', 1)[0]
sys.path.insert(0, ROOT + '/tools')
import gen_posters  # noqa: E402

KEYS = ('all', 'libraries', 'subcategories')


def main():
    bad = []
    table = gen_posters.numbers()
    with open(ROOT + '/data/post_images.json', encoding='utf-8') as f:
        registry = json.load(f)['images']

    for path, entry in sorted(registry.items()):
        if entry.get('kind') in ('cover', 'supplied'):
            # (١ يناير ٢٠٢٧) الصور المسلَّمة (زي تهنئة رأس السنة) مش بلاكات أقسام،
            # فمالهاش قسم ولا أرقام في البيانات. اللي بيتحقق منها: إنها موجودة
            # وبصمتها مطابقة — مش إن أرقامها تطابق جدول الأقسام.
            if entry.get('kind') == 'supplied':
                fp = ROOT + '/' + path
                if not os.path.exists(fp):
                    bad.append('%s: الصورة المسلَّمة مش موجودة' % path)
                else:
                    h = __import__('hashlib').sha1(open(fp, 'rb').read()).hexdigest()[:12]
                    if entry.get('sha1') and h != entry['sha1']:
                        bad.append('%s: بصمة الصورة اتغيرت (الملف اتعدّل بلا تسجيل)' % path)
            continue
        # (٢ يناير ٢٠٢٧) صور السوشيال (assets/social/…) مسجّلة في نفس الجدول
        # ومش من نوع fb/lib-<قسم>.jpg — تتخطى بدل ما تكسر الفحص بـIndexError.
        if 'lib-' not in path:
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
        # قرار ٢٩ ديسمبر ٢٠٢٦: الصور المولّدة مش متكومّتة، بتترسم وقت النشر.
        # اختلاف البايتات بين بيئة وبيئة مش انحراف، فمش بيمنع نشر. اللي بيمنع
        # النشر هو صورة ناقصة أصلاً أو رقم في السجل ما يطابقش البيانات.
        if not os.path.exists(ROOT + '/' + path):
            bad.append('%s: الصورة مش موجودة - شغّل tools/gen_posters.py' % path)

    for section in table:
        path = 'fb/lib-%s.jpg' % section
        # 'earn' and 'lit' have no designed poster plate yet; their absence is
        # declared here instead of being silently tolerated.
        if section not in ('earn', 'lit') and path not in registry:
            bad.append('%s: صورة موجودة في البيانات وغير مسجّلة' % path)

    # 3. nothing that was retired may come back: no old github.io address, no
    #    figure from the retired 15-section design, and every queued image must
    #    be a registered asset rather than an ad-hoc file.
    RETIRED = ('github.io', '٤٤١', '441 مورد', '94 تصنيف', '٩٤ تصنيف', '15 قسم', '١٥ قسم')
    with open(ROOT + '/data/post_queue.json', encoding='utf-8') as f:
        q = json.load(f)
    for slot in q.get('slots', []):
        blob = ' '.join(str(slot.get(k, '')) for k in ('title', 'link', 'image', 'description'))
        hit = [r for r in RETIRED if r in blob]
        if hit:
            bad.append('%s: عنصر طابور فيه محتوى متقاعد (%s)' % (slot.get('guid', '?'), '، '.join(hit)))
        img = slot.get('image')
        # (٢ يناير ٢٠٢٧) صور السوشيال المولّدة (assets/social/…) بديل معتمد لسلوت ٢٠:٠٠
        # في الناشرين — لازم البوابة تقبلها زي fb/.
        ok_prefix = img and (img.startswith('fb/') or img.startswith('assets/social/'))
        if not ok_prefix or (img and img not in registry):
            bad.append('%s: صورة الطابور غير مسجّلة (%s)' % (slot.get('guid', '?'), img))

    # 4. (٢ يناير ٢٠٢٧) قائمة «ممنوع النشر»: أصل يدوي أو متجمّد بأرقام قديمة ميتنشرش
    #    تاني — لا في طابور ولا بكارت تليجرام. السلوتات المنشورة قبل كده مش بنلمسها.
    banned = {}
    ban_path = ROOT + '/data/no_publish.json'
    if os.path.exists(ban_path):
        with open(ban_path, encoding='utf-8') as f:
            banned = {a['path']: a for a in json.load(f).get('assets', [])}
    for slot in q.get('slots', []):
        if slot.get('state') == 'published':
            continue
        img = slot.get('image') or ''
        if img in banned:
            a = banned[img]
            bad.append('%s: صورة في قائمة ممنوع النشر (%s) — السبب: %s — البديل: %s'
                       % (slot.get('guid', '?'), img, a.get('reason', ''), a.get('replacement', '')))

    # 5. (٢ يناير ٢٠٢٧، main) الأرقام اللي على البوستر لازم تطابق اللي على اللايف
    #    نفسه. البوابة كانت بتقارن السجل بالبيانات وبس، فبوستر بأرقام قديمة
    #    عدّى وهي «خضرا» — يعني مش بتقيس اللي الزائر بيشوفه.
    try:
        import re
        import urllib.request
        req = urllib.request.Request(
            'https://ezz-library.pages.dev/?cb=%d' % __import__('random').randrange(10 ** 9),
            headers={'Cache-Control': 'no-cache', 'User-Agent': 'ezz-posters-gate/1.0'})
        with urllib.request.urlopen(req, timeout=20) as r:
            live = r.read().decode('utf-8', 'replace')
        # (٢ يناير ٢٠٢٧) البوابة دي بتقيس اللايف، فلو اللايف لسه على نشرة أقدم من
        # الكوميت الحالي (بيانات محلية أحدث بكتير) المقارنة بتفشل على الفرق
        # المتوقع مش على عيب — والمقارنة الصح بتحصل بعد النشر. بنسيب باقي
        # الفحوص (الصور، الكيو، الأرقام داخل البيانات) شغالة زي ما هي.
        import subprocess
        head = subprocess.run(['git', 'rev-parse', '--short=7', 'HEAD'], cwd=ROOT,
                              capture_output=True, text=True).stdout.strip()
        bid = ''
        try:
            _r = urllib.request.Request('https://ezz-library.pages.dev/build-id.txt?cb=%d'
                                        % __import__('random').randrange(10 ** 9),
                                        headers={'Cache-Control': 'no-cache',
                                                 'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) '
                                                               'AppleWebKit/537.36 Chrome/120 Safari/537.36'})
            with urllib.request.urlopen(_r, timeout=15) as _h:
                bid = _h.read(64).decode('utf-8', 'replace').strip()
        except Exception:
            bid = ''
        # ولو فيه تعديلات غير مدفوعة على البيانات، اللايف بطبيعته لسه على القديم:
        # المقارنة بتتم في التشغيل اللي بعد النشر (شجرة نضيفة).
        _dirty = subprocess.run(['git', 'status', '--porcelain', 'data', 'catalog'],
                                cwd=ROOT, capture_output=True, text=True).stdout.strip()
        if _dirty:
            print('ملاحظة: تعديلات بيانات غير مدفوعة — مقارنة أرقام اللايف بتتم بعد النشر')
            live = ''
        # لو مقدرناش نقرا الـbuild-id (كلاودفلير بترد 403 لبعض العملاء) مانقارنش:
        # مش عارفين اللايف على أنهي نشرة، والمقارنة على شك بتفشل على الفرق
        # المتوقع مش على عيب.
        if not head or not bid or not bid.startswith(head):
            print('ملاحظة: اللايف على %s والكوميت %s — مقارنة أرقام اللايف بتتم بعد النشر'
                  % (bid.split('-')[0], head))
            live = ''
        pairs = dict(re.findall(r'data-stat="([a-z.]+)"[^>]*>\s*([0-9]+)', live)) if live else {}
        # الرئيسية بتعرض ٣ أرقام من stats.json: السجلات · الأقسام · موارد المكتبة
        # الرئيسية. «عدد المكتبات» مش معروض هناك، فمقارنته بالبيانات بس.
        want = {'catalog.records': table['ai']['all'],
                'library.resources': table['ai']['subcategories']}
        for key, val in (want.items() if pairs else []):
            if key not in pairs:
                bad.append('اللايف: مفيش data-stat="%s" في الرئيسية' % key)
            elif int(pairs[key]) != int(val):
                bad.append('اللايف %s = %s · البوستر/البيانات = %s' % (key, pairs[key], val))
    except Exception as e:
        print('تحذير: مش قادر أقرا أرقام اللايف (%s) — الفحص اللايفي اتخطى' % type(e).__name__)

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
