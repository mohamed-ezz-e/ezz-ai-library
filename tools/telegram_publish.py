#!/usr/bin/env python3
"""Post the due queue slot to the Telegram channel.

data/post_queue.json holds every planned post. Facebook is served by
facebook-feed.xml (post-queue.yml -> the RSS Zap). Telegram is served from here
straight through the Bot API, on its own per-slot state, so the two channels
never consume each other's slots: a slot already published to Facebook is still
waiting for Telegram, and the other way round.

.github/workflows/telegram-post.yml runs this every 15 minutes. The queue's
rules apply unchanged:

  * a slot never goes out before its time,
  * one post per run, oldest first, so a late run cannot flood the channel,
  * a slot more than `telegram_late_window_minutes` (default 180) late is
    reported MISSED and marked, never posted hours late,
  * a slot already marked telegram_state=published is never sent twice.

Every post is the poster with a short caption (title + site link), then the
full post text as a second message. Nothing is ever sent as text alone: if the
photo fails the run fails and the slot stays pending.

Dry run by default; --write posts.

    python3 tools/telegram_publish.py --status
    python3 tools/telegram_publish.py --write --dry-run
    python3 tools/telegram_publish.py --write
    python3 tools/telegram_publish.py --write --slot ezz-lib-ai-2026-12-21 --force

Exit code 0 whether or not something was due; non-zero on a real error, so a
broken run shows up in the workflow log instead of skipping a post in silence.
"""
import re
import json
import os
import subprocess
import sys
import uuid
from datetime import datetime, timedelta, timezone
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

def _log(rec):
    """سجل دائم في data/post_log.jsonl.

    ⚠️ درس ٢٩ ديسمبر: النسخة الأولى استخدمت ROOT وهو مش معرّف في الموديول، فرفعت
    NameError **بعد** ما الصورة اتبعتت وقبل save_queue — فالرسالة نزلت ٧ مرات
    والحالة عمرها ما اتسجلت. السجل تشخيص: **ممنوع يوقف النشر أو يرمي استثناء.**
    """
    import datetime
    try:
        rec = dict(rec)
        rec.setdefault('at', datetime.datetime.now(datetime.timezone.utc)
                       .strftime('%Y-%m-%dT%H:%M:%SZ'))
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                            'data/post_log.jsonl')
        with open(path, 'a', encoding='utf-8') as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + '\n')
    except Exception as e:      # noqa: BLE001 — السجل مايكسرش النشر أبدًا
        print('log skipped: %r' % (e,))


QUEUE = 'data/post_queue.json'
API = 'https://api.telegram.org/bot%s/%s'
CAPTION_LIMIT = 1024
MESSAGE_LIMIT = 4000  # Telegram's own limit is 4096; keep a margin


# ---------------------------------------------------------------- the queue

def load_queue():
    with open(QUEUE, encoding='utf-8') as f:
        return json.load(f)


def save_queue(queue):
    with open(QUEUE, 'w', encoding='utf-8') as f:
        json.dump(queue, f, ensure_ascii=False, indent=1)


def slot_time(slot):
    """Parse the slot's ISO time. A time without an offset is refused: the whole
    point is that 20:00 means 20:00 in Cairo, not 20:00 UTC."""
    raw = (slot.get('slot') or '').strip()
    if not raw:
        raise SystemExit('slot %s has no time' % slot.get('guid'))
    try:
        dt = datetime.fromisoformat(raw)
    except ValueError:
        raise SystemExit('slot %s has an unreadable time: %s' % (slot.get('guid'), raw))
    if dt.tzinfo is None:
        raise SystemExit('slot %s has no UTC offset (write +02:00): %s'
                         % (slot.get('guid'), raw))
    return dt


def telegram_state(slot):
    return slot.get('telegram_state', 'pending')


def is_due(slot, now, window):
    return telegram_state(slot) == 'pending' and slot_time(slot) <= now <= slot_time(slot) + window


def is_late(slot, now, window):
    return telegram_state(slot) == 'pending' and now > slot_time(slot) + window


def status(queue, now, window):
    for s in queue['slots']:
        dt = slot_time(s)
        st = telegram_state(s)
        mark = st if st != 'pending' else (
            'DUE' if is_due(s, now, window) else ('MISSED' if is_late(s, now, window) else 'waiting'))
        print('%-10s %s  %s  %s' % (mark, dt.strftime('%Y-%m-%d %H:%M %z'), s['guid'],
                                    s.get('telegram_message_id', '')))
    print('%d slot(s), %d posted to Telegram' % (
        len(queue['slots']),
        sum(1 for s in queue['slots'] if telegram_state(s) == 'published')))


# ------------------------------------------------------------- the messages

def caption_for(slot):
    """The short caption: the section title, then the page link. The poster
    itself already carries the branding and the numbers."""
    title = (slot.get('title') or '').strip()
    link = (slot.get('link') or '').strip()
    cap = title
    if link:
        cap = (cap + '\n\n' + link) if cap else link
    return cap[:CAPTION_LIMIT]


def full_text(slot):
    """The post text exactly as queued, which already carries the group line and
    the site link. Never re-typed here.

    (٣٠ ديسمبر ٢٠٢٦) لو النص بيبدأ بنفس عنوان البوست، العنوان بيتشال من أول
    الرسالة التانية: البوست بيطلع رسالتين — صورة بكابشن (العنوان + اللينك)
    وبعدها النص. قبل كده العنوان كان بيظهر مرتين ورا بعض بفارق ثانية، وده
    اللي القارئ شافه على (١/٥) — مش إرسال مكرر، بس عنوان مكرر.
    """
    text = (slot.get('description') or '').strip()
    title = (slot.get('title') or '').strip()

    # سطر الأرقام: التاريخ اللي في الكابشن بيفضل، والأرقام تتولّد من stats.json.
    m = NUMBERS_LINE.search(text)
    if m:
        line = numbers_line(m.group(1).strip())
        if line:
            # (١ يناير ٢٠٢٧) كتير من الكابشنات بتحمل سطر الأرقام بنفسه («المكتبة
            # كلها: … موردًا … تصنيفًا») وبعده سطر «أرقام المكتبة بتاريخ …».
            # استبدال السطر التاني بالسطر الكامل كان بيخلّي نفس الجملة تظهر
            # مرتين في البوست المنشور — شوفه على تليجرام ١ يناير ٢٠٢٧.
            # لو الأرقام موجودة أصلًا قبل السطر، السطر يتقصّر للتاريخ بس.
            head = line.split(' — بتاريخ')[0].strip()
            date_ar = m.group(1).strip()
            already = bool(head) and head in text[:m.start()]
            replacement = ('الأرقام بتاريخ %s' % date_ar) if already else line
            text = NUMBERS_LINE.sub(replacement, text, count=1)
    if title and text.startswith(title):
        rest = text[len(title):].lstrip('\n').strip()
        if rest:
            return rest
    return text


AR_MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو',
             'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
NUMBERS_LINE = re.compile(r'^أرقام المكتبة بتاريخ (.+)$', re.M)


def numbers_line(date_ar):
    """سطر الأرقام من data/stats.json — مش مكتوب باليد (قرار main ٣٠ ديسمبر).

    الشكل: «المكتبة كلها: 1106 موردًا موثقًا في 17 مكتبة متخصصة، و154 تصنيفًا
    فرعيًا — بتاريخ 30 ديسمبر 2026». لو الأرقام اتغيّرت، السطر يتغيّر معاها.
    """
    try:
        st = json.load(open('data/stats.json', encoding='utf-8'))
        lib = st['libraries']
        return ('المكتبة كلها: %d موردًا موثقًا في %d مكتبة متخصصة، و%d تصنيفًا فرعيًا — بتاريخ %s'
                % (lib['resources'], lib['count'], lib['subcategories'], date_ar))
    except Exception:
        return None


def chunks(text, limit=MESSAGE_LIMIT):
    if len(text) <= limit:
        return [text]
    out, cur = [], ''
    for para in text.split('\n\n'):
        while len(para) > limit:
            out.append(para[:limit])
            para = para[limit:]
        if len(cur) + len(para) + 2 > limit:
            if cur:
                out.append(cur)
            cur = para
        else:
            cur = (cur + '\n\n' + para) if cur else para
    if cur:
        out.append(cur)
    return out


# ------------------------------------------------------------- the Bot API

def _multipart(fields, files):
    boundary = '----ezz' + uuid.uuid4().hex
    parts = []
    for name, value in fields.items():
        parts.append(('--%s\r\nContent-Disposition: form-data; name="%s"\r\n\r\n%s\r\n'
                      % (boundary, name, value)).encode('utf-8'))
    for name, (filename, data, ctype) in files.items():
        parts.append(('--%s\r\nContent-Disposition: form-data; name="%s"; filename="%s"\r\n'
                      'Content-Type: %s\r\n\r\n' % (boundary, name, filename, ctype)).encode('utf-8'))
        parts.append(data)
        parts.append(b'\r\n')
    parts.append(('--%s--\r\n' % boundary).encode('utf-8'))
    return b''.join(parts), 'multipart/form-data; boundary=%s' % boundary


def call(token, method, fields, files=None):
    """One Bot API call. The token is only ever inside the URL, never printed;
    on failure the API's own description is what reaches the workflow log."""
    url = API % (token, method)
    if files:
        body, ctype = _multipart(fields, files)
    else:
        body, ctype = json.dumps(fields, ensure_ascii=False).encode('utf-8'), 'application/json'
    req = Request(url, data=body, headers={'Content-Type': ctype})
    try:
        with urlopen(req, timeout=120) as resp:
            payload = json.loads(resp.read().decode('utf-8'))
    except HTTPError as e:
        raw = e.read().decode('utf-8', 'replace')
        raise SystemExit('telegram %s failed: HTTP %s %s' % (method, e.code, raw[:600]))
    except URLError as e:
        raise SystemExit('telegram %s failed: %s' % (method, e.reason))
    if not payload.get('ok'):
        raise SystemExit('telegram %s failed: %s'
                         % (method, json.dumps(payload, ensure_ascii=False)[:600]))
    return payload['result']


def social_image(slot):
    """صورة وكيل الميديا الجاهزة تغلب صورة الطابور المولّدة (٢ يناير ٢٠٢٧، main).

    `assets/social/YYYY-MM-DD-20.jpg` — لسلوت الساعة ٢٠:٠٠ بس، عشان صورة
    السلوت المسائي ماتطلعش على منشور تاني في نفس اليوم.
    """
    raw = (slot.get('slot') or '').strip()
    if len(raw) < 13 or raw[11:13] != '20':
        return None
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    p = os.path.join(root, 'assets', 'social', '%s-20.jpg' % raw[:10])
    return p if os.path.exists(p) else None


def send_photo(token, chat_id, path, caption, dry):
    if dry:
        print('[dry] sendPhoto %s (%d bytes) caption %d chars'
              % (path, os.path.getsize(path), len(caption)))
        return {'message_id': 0}
    if not os.path.exists(path):
        raise SystemExit('poster missing from the repo: %s' % path)
    with open(path, 'rb') as f:
        data = f.read()
    ctype = 'image/png' if path.lower().endswith('.png') else 'image/jpeg'
    return call(token, 'sendPhoto', {'chat_id': chat_id, 'caption': caption},
                {'photo': (os.path.basename(path), data, ctype)})


def send_video(token, chat_id, path, caption, dry):
    """الفيديو بالنص فوقه. supports_streaming عشان تيليجرام يشغّله وهو بينزل."""
    if not os.path.exists(path):
        raise SystemExit('video missing: %s' % path)
    if dry:
        print('[dry] sendVideo %s (%d bytes) caption %d chars'
              % (path, os.path.getsize(path), len(caption)))
        return {'message_id': 0}
    if len(caption) > CAPTION_LIMIT:
        raise SystemExit('caption %d chars > %d' % (len(caption), CAPTION_LIMIT))
    with open(path, 'rb') as f:
        data = f.read()
    ext = path.lower().rsplit('.', 1)[-1]
    ctype = {'mp4': 'video/mp4', 'mov': 'video/quicktime', 'm4v': 'video/x-m4v'}.get(ext, 'application/octet-stream')
    return call(token, 'sendVideo',
                {'chat_id': chat_id, 'caption': caption, 'supports_streaming': 'true'},
                {'video': (os.path.basename(path), data, ctype)})


def send_text(token, chat_id, text, dry):
    ids = []
    for part in chunks(text):
        if dry:
            print('[dry] sendMessage %d chars' % len(part))
            ids.append(0)
        else:
            ids.append(call(token, 'sendMessage', {'chat_id': chat_id, 'text': part})['message_id'])
    return ids


# ------------------------------------------------------------------- the run

def main(argv):
    token = os.environ.get('TELEGRAM_BOT_TOKEN', '').strip()
    chat_id = os.environ.get('TELEGRAM_CHAT_ID', '').strip() or '@Ezz_library'
    dry = '--dry-run' in argv
    write = '--write' in argv
    force = '--force' in argv
    only = None
    if '--slot' in argv:
        only = argv[argv.index('--slot') + 1].strip()

    now = datetime.now(timezone.utc)
    if '--now' in argv:
        now = datetime.fromisoformat(argv[argv.index('--now') + 1])
        if now.tzinfo is None:
            raise SystemExit('--now needs an offset, e.g. 2026-12-21T19:55:00+02:00')

    # وضع الفيديو: منشور واحد خارج الطابور (إعلان/فيديو بطلبه محمد).
    if '--video' in argv:
        path = argv[argv.index('--video') + 1].strip()
        caption = ''
        if '--text-file' in argv:
            caption = open(argv[argv.index('--text-file') + 1], encoding='utf-8').read().strip()
        elif '--text' in argv:
            caption = argv[argv.index('--text') + 1].strip()
        if not caption:
            raise SystemExit('--video needs --text or --text-file')
        if not token:
            raise SystemExit('TELEGRAM_BOT_TOKEN is empty - set the repository secret first')
        if not write or dry:
            send_video(token, chat_id, path, caption, True)
            print('[dry] not posted - add --write')
            return 0
        res = send_video(token, chat_id, path, caption, False)
        mid = res.get('message_id')
        handle = chat_id.lstrip('@')
        print('POSTED message_id=%s url=https://t.me/%s/%s' % (mid, handle, mid))
        return 0

    queue = load_queue()
    window = timedelta(minutes=int(queue.get('telegram_late_window_minutes', 180)))

    if '--status' in argv:
        status(queue, now, window)
        return 0

    for s in queue['slots']:
        if is_late(s, now, window):
            print('MISSED  %s was due %s and is more than %d minutes late - not posted'
                  % (s['guid'], slot_time(s).strftime('%Y-%m-%d %H:%M %z'),
                     int(window.total_seconds() // 60)))
            if write and not dry:
                s['telegram_state'] = 'missed'
                _log({'event': 'missed', 'guid': s.get('guid'), 'slot': s.get('slot'),
                      'title': s.get('title'),
                      'reason': 'more than %d minutes late' % int(queue.get('telegram_late_window_minutes', 180))})
                s['telegram_missed_at'] = now.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')

    # مراجعة المطالبات القديمة: «sending» أقدم من ساعة ومعاهاش message_id يعني
    # تشغيل مات في نص الإرسال — مش بنبعت تاني، بنعلّمها unverified وبنصرّح.
    for s in queue['slots']:
        if telegram_state(s) != 'sending' or s.get('telegram_message_id'):
            continue
        claim = s.get('telegram_claim_at')
        try:
            claim_dt = datetime.strptime(claim, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc)
        except Exception:
            claim_dt = now - timedelta(hours=2)
        if (now - claim_dt) > timedelta(minutes=60):
            s['telegram_state'] = 'unverified'
            s['telegram_unverified_reason'] = 'claim since %s with no message id' % claim
            print('UNVERIFIED %s — اتطالب بالإرسال %s ومافيش message_id. مش هيتعاد تلقائيًا؛ راجع القناة.'
                  % (s['guid'], claim))
            _log({'event': 'unverified', 'guid': s.get('guid'), 'claim_at': claim})
            if write and not dry:
                save_queue(queue)

    if only:
        candidates = [s for s in queue['slots'] if s['guid'] == only]
        if not candidates:
            raise SystemExit('no slot with guid %s' % only)
        slot = candidates[0]
        if telegram_state(slot) == 'published' and not force:
            print('%s is already posted to Telegram (%s) - nothing to do'
                  % (slot['guid'], slot.get('telegram_message_id', '')))
            return 0
        if slot_time(slot) > now and not force:
            raise SystemExit('%s is due at %s - not posting it early (use --force for a test)'
                             % (slot['guid'], slot_time(slot).strftime('%Y-%m-%d %H:%M %z')))
    else:
        due = [s for s in queue['slots'] if is_due(s, now, window)]
        if not due:
            nxt = min((slot_time(s) for s in queue['slots'] if telegram_state(s) == 'pending'),
                      default=None)
            print('nothing due at %s (next: %s)'
                  % (now.strftime('%Y-%m-%d %H:%M %z'),
                     nxt.strftime('%Y-%m-%d %H:%M %z') if nxt else 'none'))
            if write and not dry and any(s.get('telegram_state') == 'missed' for s in queue['slots']):
                save_queue(queue)
            return 0
        slot = sorted(due, key=slot_time)[0]

    if not token and not dry:
        raise SystemExit('TELEGRAM_BOT_TOKEN is empty - set the repository secret first')

    cap = caption_for(slot)
    text = full_text(slot)
    print('posting %s (%s) to %s' % (slot['guid'], slot_time(slot).strftime('%Y-%m-%d %H:%M %z'), chat_id))
    print('poster %s, caption %d chars, text %d chars' % (slot.get('image'), len(cap), len(text)))

    # idempotency: لو السلوت معاه message_id يبقى اتبعت خلاص — مفيش إرسال تاني
    # مهما حصل في التشغيلات اللي قبله (٢٩ ديسمبر: ٧ نسخ من نفس البوست).
    if slot.get('telegram_message_id') and not dry:
        print('SKIP %s — already sent as message %s' % (slot['guid'], slot['telegram_message_id']))
        return 0

    # (٣١ ديسمبر) الحماية القديمة كانت بتقرا الحالة من نسخة الريبو وقت بدء
    # التشغيل، فتشغيلين متوازيين (يدوي + cron) الاتنين شافوا «pending» وبعتوا
    # مرتين (رسايل ١٤٦/١٤٧ على القناة). قبل أي إرسال بنقرا الحالة من origin/main
    # دلوقتي: لو تشغيل تاني سجّل الإرسال، بنسكت.
    try:
        subprocess.run(['git', 'fetch', '-q', 'origin', 'main'], timeout=45, check=False)
        _out = subprocess.run(['git', 'show', 'origin/main:data/post_queue.json'],
                              capture_output=True, text=True, timeout=30)
        if _out.returncode == 0:
            _q = json.loads(_out.stdout)
            _fresh = next((x for x in _q.get('slots', []) if x.get('guid') == slot['guid']), None)
            if _fresh and (_fresh.get('telegram_state') in ('published', 'sending')
                           or _fresh.get('telegram_message_id')) and not dry:
                print('SKIP %s — تشغيل تاني بعته خلاص (%s · %s)'
                      % (slot['guid'], _fresh.get('telegram_state'),
                         _fresh.get('telegram_message_id')))
                return 0
    except Exception as _e:
        print('تحذير: مقدرتش أقرا حالة origin/main (%s) — مكمل بالحالة المحلية' % type(_e).__name__)

    # (١ يناير ٢٠٢٧) السبب الجذري للتكرار: تشغيل بيبعت الرسالة وبيموت قبل ما
    # يسجّل الحالة، فالتشغيل اللي بعده بيشوفها «pending» ويبعت تاني (رسايل
    # ١٥٠/١٥١ ثم ١٥٢/١٥٣ في نفس الصباح). الحل: بنطالب بالسلوت ونحفظ قبل الإرسال.
    # الحالة «sending» مش بتتعتبر مستحقة في is_due، فمفيش إرسال تاني إلا بعد
    # مراجعة بشرية (أو تحويلها لـunverified بعد مهلة).
    slot['telegram_state'] = 'sending'
    slot['telegram_claim_at'] = now.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    if write and not dry:
        save_queue(queue)

    _img = social_image(slot) or slot['image']
    photo = send_photo(token, chat_id, _img, cap, dry)
    # الحالة الأول، والحفظ فورًا: اللي بيبعت لازم يسجّل إنه بعت قبل أي حاجة
    # تانية ممكن تفشل. أي كود تشخيصي (سجل/طباعة) بييجي بعده.
    slot['telegram_state'] = 'published'
    slot['telegram_sent_at'] = now.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    slot['telegram_message_id'] = photo.get('message_id')
    slot['telegram_chat'] = chat_id
    if write and not dry:
        save_queue(queue)

    _log({'event': 'posted', 'guid': slot.get('guid'), 'slot': slot.get('slot'),
          'title': slot.get('title'),
          'minutes_late': max(0, int((now - slot_time(slot)).total_seconds() // 60))})

    ids = send_text(token, chat_id, text, dry)
    slot['telegram_text_message_ids'] = ids
    slot.pop('telegram_text_error', None)
    print('posted: photo message %s, %d text message(s) %s'
          % (photo.get('message_id'), len(ids), ids))

    if write and not dry:
        save_queue(queue)
    elif not write:
        print('dry run - nothing written. Add --write to post.')
    return 0


if __name__ == '__main__':
    # السبب لازم يتطبع ويتسجل: من غير كده بنشوف «فشل» وما نعرفش ليه.
    import traceback
    try:
        sys.exit(main(sys.argv[1:]))
    except SystemExit:
        raise
    except Exception:
        tb = traceback.format_exc()
        print(tb)
        _log({'event': 'publish_error', 'traceback': tb[-1500:]})
        sys.exit(1)
