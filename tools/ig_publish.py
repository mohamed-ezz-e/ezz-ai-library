#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""نشر السلوت المستحق على إنستجرام من نفس طابور النشر — بلا تدخّل يدوي.

ليه (٢ يناير ٢٠٢٧، محمد): إنستجرام كان «نشر يدوي من تليفون محمد» ومفيش أي حالة
في الطابور. الخطوة دي بتخلي القناة جاهزة تشتغل أول ما الحساب يفتح والتوكن يوصل،
من غير ما حد يفتكر يعمل حاجة يومها.

القواعد (نفس قواعد فيسبوك، والسبب نفسه):
  * claim قبل الإرسال: `ig_state = sending` بيتكتب ويتحفظ **قبل** أي نداء للـAPI.
    أي تشغيل بيبعت ومبيسجّلش بيرجع يبعت تاني → بوست مكرر على حساب عام.
  * `published` مش بتتكتب غير بعد ما الـmedia id يتقرا من الـAPI بعد النشر.
  * التوكن من `IG_ACCESS_TOKEN` و`IG_USER_ID` — عمره ما بيتطبع ولا بيتسجل،
    وأي خطأ بيتطبع بكود الخطأ ورسالته من غير التوكن.
  * **مفيش توكن = تخطّي بصوت عالي و`exit 0`**: القناة اللي لسه مش مربوطة مايصحّش
    توقف تليجرام وفيسبوك.
  * أول تشغيل بتوكن بيبدأ العدّ من دلوقتي (`ig_since` بيتكتب لوحده)، عشان
    الـ١٠ سلوتس القديمة ماتتنشرش كلها مرة واحدة على حساب جديد.

الاستخدام:
    python3 tools/ig_publish.py --status
    python3 tools/ig_publish.py --dry-run
    python3 tools/ig_publish.py --write [--slot GUID] [--force]
"""
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUEUE = os.path.join(ROOT, 'data', 'post_queue.json')
SITE = 'https://ezz-library.pages.dev'
API = 'https://graph.facebook.com/v21.0/%s'
CAPTION_LIMIT = 2190          # حد إنستجرام ٢٢٠٠ حرف — بنقص قبله بمساحة


def _log(rec):
    try:
        rec = dict(rec)
        rec.setdefault('at', datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'))
        with open(os.path.join(ROOT, 'data', 'post_log.jsonl'), 'a', encoding='utf-8') as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + '\n')
    except Exception as e:      # noqa: BLE001
        print('log skipped: %r' % (e,))


def load_queue():
    with open(QUEUE, encoding='utf-8') as f:
        return json.load(f)


def save_queue(queue):
    with open(QUEUE, 'w', encoding='utf-8') as f:
        json.dump(queue, f, ensure_ascii=False, indent=1)
        f.write('\n')


def slot_time(slot):
    return datetime.fromisoformat(slot['slot'])


def ig_state(slot):
    return slot.get('ig_state', 'pending')


def _graph(token, method, fields=None, get=False):
    fields = dict(fields or {})
    if get:
        req = Request((API % method) + '?' + urlencode(dict(fields, access_token=token)),
                      headers={'Accept': 'application/json'})
    else:
        body = urlencode(dict(fields, access_token=token)).encode('utf-8')
        req = Request(API % method, data=body,
                      headers={'Content-Type': 'application/x-www-form-urlencoded'})
    try:
        with urlopen(req, timeout=120) as resp:
            return json.loads(resp.read().decode('utf-8'))
    except HTTPError as e:
        raw = e.read().decode('utf-8', 'replace')
        code = ''
        try:
            code = str(json.loads(raw).get('error', {}).get('code', ''))
        except Exception:       # noqa: BLE001
            pass
        raise SystemExit('instagram %s failed: HTTP %s · error code %s · %s'
                         % (method, e.code, code or 'none', raw[:400]))
    except URLError as e:
        raise SystemExit('instagram %s failed: %s' % (method, e.reason))


def image_url(slot):
    rel = (slot.get('image') or '').strip().lstrip('/')
    return '%s/%s' % (SITE, rel) if rel else ''


def caption_for(slot):
    text = (slot.get('description') or '').strip()
    if not text:
        text = (slot.get('title') or '').strip()
        link = (slot.get('link') or '').strip()
        if link:
            text = (text + '\n\n' + link).strip()
    return text[:CAPTION_LIMIT]


def check_image(url):
    """إنستجرام بيسحب الصورة من لينك عام: لازم ٢٠٠ وJPEG/PNG قبل أي نشر."""
    try:
        with urlopen(Request(url, headers={'User-Agent': 'ezz-library-ig/1.0'}), timeout=60) as r:
            ctype = (r.headers.get('content-type') or '').split(';')[0]
            return r.status == 200 and ctype in ('image/jpeg', 'image/png'), ctype
    except Exception as e:      # noqa: BLE001
        return False, repr(e)[:120]


def publish(user, token, slot):
    """container → media_publish → قراءة الـmedia. بيرجّع (media_id, permalink)."""
    url = image_url(slot)
    ok, ctype = check_image(url)
    if not ok:
        raise SystemExit('صورة السلوت %s مش متاحة كـJPEG/PNG عام (%s) — %s'
                         % (slot.get('guid'), ctype, url))
    out = _graph(token, '%s/media' % user,
                 {'image_url': url, 'caption': caption_for(slot)})
    creation = out.get('id')
    if not creation:
        raise SystemExit('إنستجرام مرجّعش creation id: %s' % json.dumps(out, ensure_ascii=False)[:200])
    out = _graph(token, '%s/media_publish' % user, {'creation_id': creation})
    media_id = out.get('id')
    if not media_id:
        raise SystemExit('media_publish مرجّعش media id: %s' % json.dumps(out, ensure_ascii=False)[:200])
    # الدليل: البوست بيتقرا من الـAPI بعد إنشائه
    permalink = ''
    try:
        info = _graph(token, str(media_id), {'fields': 'id,permalink,timestamp'}, get=True)
        permalink = info.get('permalink') or ''
    except SystemExit as e:
        print('verification read failed (media id exists): %s' % e)
    return str(media_id), permalink


def main(argv):
    token = os.environ.get('IG_ACCESS_TOKEN', '').strip()
    user = os.environ.get('IG_USER_ID', '').strip()
    write = '--write' in argv
    dry = '--dry-run' in argv or not write
    force = '--force' in argv
    only = argv[argv.index('--slot') + 1] if '--slot' in argv else None

    queue = load_queue()
    now = datetime.now(timezone.utc)
    window = timedelta(minutes=int(queue.get('ig_late_window_minutes', 180)))

    if not token or not user:
        print('instagram: متخطّى — مفيش IG_ACCESS_TOKEN وIG_USER_ID في الأسرار بعد '
              '(الحساب لسه معلّق على مراجعة استئناف). مفيش حاجة اتنشرت.')
        if '--status' in argv:
            pend = [s for s in queue['slots'] if ig_state(s) == 'pending']
            print('  %d سلوت pending مستني التوكن' % len(pend))
        return 0

    since = queue.get('ig_since')
    if not since:
        # أول تشغيل بتوكن: العدّ يبدأ من دلوقتي — ممنوع ننشر الـbacklog كله مرة واحدة
        queue['ig_since'] = now.replace(microsecond=0).isoformat()
        if write:
            save_queue(queue)
        print('instagram: أول تشغيل بتوكن — بدأت العدّ من %s (السلوتس القديمة مش هتتنشر)'
              % queue['ig_since'])
        return 0
    since_dt = datetime.fromisoformat(since)

    def due(s):
        return (ig_state(s) == 'pending' and slot_time(s) >= since_dt
                and slot_time(s) <= now <= slot_time(s) + window)

    todo = [s for s in queue['slots'] if due(s) and (only is None or s.get('guid') == only)]
    if '--status' in argv or dry:
        print('instagram: %d published · %d جاهز للنشر · منذ %s'
              % (len([s for s in queue['slots'] if ig_state(s) == 'published']),
                 len(todo), since))
        for s in sorted(todo, key=slot_time):
            print('  due %s  %-28s %s' % (slot_time(s).strftime('%Y-%m-%d %H:%M %z'),
                                          s.get('guid'), s.get('title') or ''))
        if not todo:
            print('nothing due · next %s' % (
                min((slot_time(s) for s in queue['slots']
                     if ig_state(s) == 'pending' and slot_time(s) >= since_dt),
                    default='-').__str__()))
        return 0

    rc = 0
    for slot in sorted(todo, key=slot_time):
        # claim قبل النداء
        slot['ig_state'] = 'sending'
        slot['ig_claim_at'] = now.strftime('%Y-%m-%dT%H:%M:%SZ')
        slot['ig_claim_run'] = os.environ.get('GITHUB_RUN_ID', '')
        save_queue(queue)
        try:
            media_id, permalink = publish(user, token, slot)
        except SystemExit as e:
            slot['ig_state'] = 'failed'
            slot['ig_error'] = str(e)[:300]
            save_queue(queue)
            _log({'event': 'ig_failed', 'guid': slot.get('guid'), 'error': str(e)[:300]})
            print('instagram FAILED %s: %s' % (slot.get('guid'), e))
            rc = 1
            continue
        slot['ig_state'] = 'published'
        slot['ig_media_id'] = media_id
        slot['ig_permalink'] = permalink
        slot['ig_published_at'] = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        save_queue(queue)
        _log({'event': 'ig_published', 'guid': slot.get('guid'), 'media_id': media_id,
              'permalink': permalink})
        print('instagram published %s → %s %s'
              % (slot.get('guid'), media_id, permalink or '(permalink not read)'))
    return rc


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
