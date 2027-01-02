# -*- coding: utf-8 -*-
"""فحص السلوتات المستحقة: بيقارن اللي المفروض ينزل باللي نزل فعلًا.

المشكلة اللي بيحلها (٢٩ ديسمبر ٢٠٢٦): جدولة GitHub best-effort — بتتأخر
وبتتجمّع وبتفشل. سلوt ١٤:٠٠ عدّى من غير نشر، ومحدش عرف غير لما بصّينا على
القناة. الفحص ده بيشتغل كل ١٥ دقيقة من workflow مستقل، ولو لقى سلوت مستحق
لسه ما نزلش، بيدفع `data/post-now.txt` — والـpush ده بيشغّل `telegram-post.yml`
فورًا (الترجّيغر اللي اتضاف ٢٩ ديسمبر).

  python3 tools/check_post_slots.py            # يقرا ويطبع
  python3 tools/check_post_slots.py --trigger  # ويدفع ترجّيغر لو فيه سلوت فايت

بيرجع 0 دايمًا إلا لو حصل خطأ حقيقي في القراءة — الفحص نفسه مش بوابة نشر.
"""
import datetime
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUEUE = os.path.join(ROOT, 'data/post_queue.json')
LOG = os.path.join(ROOT, 'data/post_log.jsonl')
TRIGGER = os.path.join(ROOT, 'data/post-now.txt')
STATE = os.path.join(ROOT, 'data/post_watch_state.json')
MIN_GAP_MINUTES = 10          # مفيش ترجّيغرين ورا بعض أقرب من كده


def parse(slot):
    return datetime.datetime.fromisoformat(slot)


def main(argv):
    now = datetime.datetime.now(datetime.timezone.utc)
    if '--now' in argv:
        now = datetime.datetime.fromisoformat(argv[argv.index('--now') + 1])
        if now.tzinfo is None:
            raise SystemExit('--now needs an offset')

    queue = json.load(open(QUEUE, encoding='utf-8'))
    tg_window = int(queue.get('telegram_late_window_minutes', 180))
    fb_grace = int(queue.get('late_grace_minutes', 90))

    posted = set()
    missed = set()
    if os.path.exists(LOG):
        for line in open(LOG, encoding='utf-8'):
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            if rec.get('event') == 'posted':
                posted.add(rec.get('guid'))
            elif rec.get('event') == 'missed':
                missed.add(rec.get('guid'))

    waiting = []
    for s in queue['slots']:
        guid = s.get('guid')
        st = parse(s['slot'])
        if st > now:
            continue
        if s.get('telegram_only'):
            state = s.get('telegram_state', 'pending')
            late = (now - st).total_seconds() / 60.0
            if state == 'pending' and late <= tg_window and guid not in posted:
                waiting.append((guid, s.get('slot'), 'telegram', int(late)))
        else:
            state = s.get('state', 'pending')
            late = (now - st).total_seconds() / 60.0
            if state == 'pending' and late <= fb_grace and guid not in posted:
                waiting.append((guid, s.get('slot'), 'facebook', int(late)))

    print('now %s · due-but-not-posted: %d' % (now.strftime('%Y-%m-%d %H:%M %z'), len(waiting)))
    for guid, slot, chan, late in waiting:
        print('  DUE %-28s %s %s (+%d min)' % (guid, slot, chan, late))

    if '--trigger' in argv and waiting:
        last = None
        if os.path.exists(STATE):
            try:
                last = json.load(open(STATE, encoding='utf-8')).get('last_trigger_at')
            except ValueError:
                last = None
        if last:
            gap = (now - datetime.datetime.fromisoformat(last)).total_seconds() / 60.0
            if gap < MIN_GAP_MINUTES:
                print('SKIP trigger — آخر ترجّيغر قبل %.0f دقيقة' % gap)
                return 0
        stamp = now.strftime('%Y-%m-%dT%H:%M:%SZ')
        with open(TRIGGER, 'a', encoding='utf-8') as fh:
            fh.write('slot-watch %s — %d due: %s\n'
                     % (stamp, len(waiting), ','.join(w[0] for w in waiting)))
        json.dump({'last_trigger_at': stamp, 'slots': [w[0] for w in waiting]},
                  open(STATE, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('TRIGGERED — %d سلوت، اتدفع سطر في data/post-now.txt' % len(waiting))

    # (٢ يناير ٢٠٢٧) تنبيه حقيقي: سلوت عدّى أكتر من ساعة من غير نشر = التشغيل
    # بيرجع أحمر عشان يبان. قبل كده كانت الأداة بترجع 0 دايمًا، فلو الترجّيغر
    # نفسه ما اشتغلش (زي ما حصل ٢ يناير: GitHub رمى تشغيلات الكرون) محدش يعرف.
    # (٢ يناير ٢٠٢٧) فيديو يوتيوب اختفى بعد رفعه واتنشر: الفحص ده بيتأكد إن
    # كل سلوت متسجّل «published» على يوتيوب لسه اللينك بتاعه شغال. لو الفيديو
    # اتشال، بنرفع ::error — العيب في مسار الرفع مش حادثة فردية.
    if '--check-youtube' in argv:
        import urllib.error
        import urllib.request
        dead = []
        for s in queue['slots']:
            if s.get('youtube_state') != 'published':
                continue
            u = (s.get('youtube_url') or '').strip()
            if not u.startswith('http'):
                continue
            # oEmbed بيرجّع 200 + العنوان للفيديو الموجود، و404 لو الفيديو
            # مش موجود/متشال. طلب الصفحة نفسها بيرجّع 200 حتى للفيديو المشال،
            # فماكانش بيكشف الاختفاء.
            import urllib.parse
            oe = ('https://www.youtube.com/oembed?format=json&url='
                  + urllib.parse.quote(u, safe=''))
            req = urllib.request.Request(oe, headers={
                'User-Agent': 'Mozilla/5.0 (compatible; ezz-slot-watch/1.0)'})
            try:
                with urllib.request.urlopen(req, timeout=20) as r:
                    code = r.getcode()
            except urllib.error.HTTPError as e:
                code = e.code
            except Exception:
                code = 0
            if code != 200:
                dead.append((s.get('guid'), u, code))
        for guid, u, code in dead:
            print('::error::فيديو يوتيوب مش متاح (%s): %s — %s' % (code, guid, u))
        if dead:
            print('FAIL — %d فيديو متسجّل منشور ولينكه مش شغال' % len(dead))
            return 1

    alert_after = None
    if '--alert-minutes' in argv:
        i = argv.index('--alert-minutes')
        if i + 1 < len(argv):
            alert_after = int(argv[i + 1])
    if alert_after is not None:
        late_over = [w for w in waiting if w[3] >= alert_after]
        if late_over:
            for guid, slot, chan, late in late_over:
                print('::error::سلوت فايت من %d دقيقة من غير نشر: %s (%s)' % (late, guid, chan))
            print('FAIL — %d سلوت عدّى %d دقيقة من غير نشر' % (len(late_over), alert_after))
            return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
