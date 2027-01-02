#!/usr/bin/env python3
"""Publish the due queue slot to the Facebook Page through the Graph API.

ليه الملف ده موجود (١ يناير ٢٠٢٧): فيسبوك كان بياخد البوستات من Zap خارجي
بيقرا `facebook-feed.xml` من الدومين. لما الفيد وقف بيتغيّر، الصفحة قعدت
ساكتة أيام وكل تشغيل بيرجع success — نفس علة «السجل بيقول تم والحقيقة لأ».
الطريق ده بيسيب الزاب خالص: نفس الطابور اللي بيغذّي تليجرام بيغذّي فيسبوك،
وبحالة مستقلة لكل سلوت (`fb_state`) عشان كل قناة تستهلك السلوت لوحدها.

القواعد:
  * claim قبل الإرسال: الحالة بتتكتب `sending` وتتحفظ **قبل** أي نداء للـAPI.
    أي تشغيل بيبعت ومبيسجّلش بيرجع يبعت تاني — ده اللي عمل بوستات مكررة على
    تليجرام (رسايل ١٥٠/١٥١ ثم ١٥٢/١٥٣ في نفس الصباح).
  * `published` مش بتتكتب غير بعد **تحقق** من البوست نفسه: بنقرا الـpost id من
    الـAPI بعد الإنشاء. النداء اللي رجع ٢٠٠ مش دليل إن البوست موجود.
  * التوكن من `FB_PAGE_TOKEN` وبيتبقى جوه الـURL بس — ممنوع يتطبع أو يتسجل،
    وأي خطأ بيتطبع بكود الخطأ ورسالته من غير التوكن.
  * مفيش كتابة من غير `--write`. و`--status` بيشتغل من غير توكن أصلًا.

الاستخدام:
    python3 tools/fb_publish.py --status
    python3 tools/fb_publish.py --dry-run
    python3 tools/fb_publish.py --write [--slot GUID] [--force]
"""
import json
import os
import subprocess
import sys
import uuid
from datetime import datetime, timedelta, timezone
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUEUE = os.path.join(ROOT, 'data', 'post_queue.json')
API = 'https://graph.facebook.com/v21.0/%s'
# (١ يناير ٢٠٢٧) صفحة المكتبة. النداء على me/photos بتوكن **مستخدم** بيرجع
# `(#200) publish_actions is deprecated` لأن me = حساب محمد مش الصفحة. الصح
# النداء على /{page-id}/…، والتوكن إما توكن صفحة أو توكن مستخدم عنده وصول.
#
# (١ يناير ٢٠٢٧) **مفيش رقم صفحة في الكود خلاص، ولا حتى كاحتياطي.** الرقم
# القديم كان بيخلي النشر يروح على صفحة مش مملوكة للتوكن → 403 (#200). الصفحة
# بقت هي اللي التوكن بيشوفها: بتتحدد من /me/accounts وقت التشغيل. صفحة واحدة
# = نستخدمها؛ أكتر من واحدة = فشل صريح بالأسماء والأرقام بدل التخمين.
PAGE_ID = ''  # بيتحدد من /me/accounts في resolve_page — ممنوع رقم ثابت هنا
MESSAGE_LIMIT = 60000  # حد فيسبوك للرسالة طويلة جدًا؛ بنقصم قبله بمساحة


def _log(rec):
    """سجل دائم في data/post_log.jsonl — تشخيص، ممنوع يوقف النشر."""
    try:
        rec = dict(rec)
        rec.setdefault('at', datetime.now(timezone.utc)
                       .strftime('%Y-%m-%dT%H:%M:%SZ'))
        with open(os.path.join(ROOT, 'data', 'post_log.jsonl'), 'a', encoding='utf-8') as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + '\n')
    except Exception as e:      # noqa: BLE001
        print('log skipped: %r' % (e,))


# ---------------------------------------------------------------- the queue

def load_queue():
    with open(QUEUE, encoding='utf-8') as f:
        return json.load(f)


def save_queue(queue):
    # indent=1 هو تنسيق الريبو: كتابة بتنسيق تاني بتعمل diff ضخم على كل تشغيل.
    with open(QUEUE, 'w', encoding='utf-8') as f:
        json.dump(queue, f, ensure_ascii=False, indent=1)
        f.write('\n')


def slot_time(slot):
    return datetime.fromisoformat(slot['slot'])


def fb_state(slot):
    return slot.get('fb_state', 'pending')


FB_SINCE_DEFAULT = '2027-01-01T11:00:00+02:00'


def cutover(queue):
    """أول سلوت بيتنشر على فيسبوك من الطريق الجديد.

    اللي قبله مش «فات»: ده تاريخ الزاب اللي كان بياخد البوستات من الفيد. لو
    اعتبرناهم فايتين، أول تشغيل هيعلّم ٦٠ سلوت «missed» ويكتب diff ضخم في
    الطابور من غير أي فايدة. بيتم تجاهلهم بالكامل — لا نشر ولا تعليم.
    """
    return datetime.fromisoformat(queue.get('fb_since') or FB_SINCE_DEFAULT)


def before_cutover(slot, since):
    return slot_time(slot) < since


def is_due(slot, now, window):
    return fb_state(slot) == 'pending' and slot_time(slot) <= now <= slot_time(slot) + window


def is_late(slot, now, window):
    return fb_state(slot) == 'pending' and now > slot_time(slot) + window


def status(queue, now, window):
    since = cutover(queue)
    pending = [s for s in queue['slots']
               if fb_state(s) == 'pending' and not before_cutover(s, since)]
    published = [s for s in queue['slots'] if fb_state(s) == 'published']
    print('facebook: %d published, %d pending (from %s), window %d min'
          % (len(published), len(pending), since.strftime('%Y-%m-%d %H:%M %z'),
             int(window.total_seconds() // 60)))
    for s in sorted(pending, key=slot_time)[:8]:
        mark = 'due' if is_due(s, now, window) else ('late' if is_late(s, now, window) else 'waiting')
        print('  %-22s %s  %-28s %s' % (mark, slot_time(s).strftime('%Y-%m-%d %H:%M %z'),
                                        s.get('guid'), s.get('title') or ''))
    return 0


# ------------------------------------------------------------- the Graph API

def _multipart(fields, files):
    boundary = '----ezzfb' + uuid.uuid4().hex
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


def _graph(token, method, fields=None, files=None, get=False):
    """نداء واحد على Graph API. التوكن في الـURL بس ومش بيتطبع ولا بيتسجل.

    (١ يناير ٢٠٢٧) القراءة لازم تكون GET بباراميترات في الـURL: إرسال الحقول
    كـJSON body على `me/accounts` رجّع `(#100) The parameter name is required`
    — يعني التشخيص نفسه كان بيغلط مش التوكن.
    """
    fields = dict(fields or {})
    if get:
        from urllib.parse import urlencode
        q = dict(fields, access_token=token)
        req = Request((API % method) + '?' + urlencode(q), headers={'Accept': 'application/json'})
        try:
            with urlopen(req, timeout=60) as resp:
                return json.loads(resp.read().decode('utf-8'))
        except HTTPError as e:
            raw = e.read().decode('utf-8', 'replace')
            code = ''
            try:
                code = str(json.loads(raw).get('error', {}).get('code', ''))
            except Exception:       # noqa: BLE001
                pass
            raise SystemExit('facebook %s failed: HTTP %s · error code %s · %s'
                             % (method, e.code, code or 'none', raw[:400]))
        except URLError as e:
            raise SystemExit('facebook %s failed: %s' % (method, e.reason))
    url = API % method
    fields['access_token'] = token
    if files:
        body, ctype = _multipart(fields, files)
    else:
        body, ctype = json.dumps(fields, ensure_ascii=False).encode('utf-8'), 'application/json'
    req = Request(url, data=body, headers={'Content-Type': ctype})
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
        raise SystemExit('facebook %s failed: HTTP %s · error code %s · %s'
                         % (method, e.code, code or 'none', raw[:400]))
    except URLError as e:
        raise SystemExit('facebook %s failed: %s' % (method, e.reason))


OFFICIAL_FILE = os.path.join(ROOT, 'data/fb_page.json')


def official_page():
    """الصفحة الرسمية من إعداد الريبو (`data/fb_page.json`) — مش سر ومش رقم في الكود.

    (٢ يناير ٢٠٢٧، main) البوست نزل على الصفحة القديمة ١٤٧٨٠٠٣٨٩٥٤٠١٧٩٠ لأن
    /me/accounts رجّع صفحة واحدة والناشر خدها بـsource=single. القاعدة الجديدة:
    الصفحة الرسمية مثبّتة في الملف ده، ولو مش في حسابات التوكن **مفيش نشر على
    أي صفحة تانية**.
    """
    try:
        with open(OFFICIAL_FILE, encoding='utf-8') as f:
            return str((json.load(f) or {}).get('page_id') or '').strip()
    except (OSError, ValueError):
        return ''


def resolve_page(token):
    """الصفحة اللي هننشر عليها، من /me/accounts — مش رقم ثابت في الكود.

    بيرجّع (توكن النشر، اسم الصفحة، تشخيص بلا أسرار) وبيثبّت PAGE_ID.
    صفحة واحدة = نستخدمها. أكتر من واحدة = بنفشل بصوت عالي بالأسماء والأرقام
    بدل ما نخمّن. صفر صفحات = فشل صريح كمان.
    التوكن عمره ما بيتطبع ولا بيتسجل — بس الأسماء والأرقام.
    """
    global PAGE_ID
    try:
        out = _graph(token, 'me/accounts',
                     {'fields': 'id,name,access_token,link'}, get=True)
    except SystemExit as e:
        raise SystemExit('مقدرتش أقرا /me/accounts (%s) — مش هننشر على رقم مخمّن' % e)
    data = [p for p in (out.get('data') or []) if p.get('id')]
    ids = [str(p.get('id')) for p in data][:10]
    names = [(p.get('name') or '')[:40] for p in data][:10]
    listing = ', '.join('%s (%s)' % (n, i) for i, n in zip(ids, names))
    diag = {'accounts_call': 'ok', 'pages': len(data),
            'page_ids': ids, 'page_names': names}
    if not data:
        raise SystemExit('التوكن مش شايف أي صفحة في /me/accounts — مفيش صفحة ننشر عليها')
    # (٢ يناير ٢٠٢٧، main) `FB_PAGE_ID` بتثبّت الصفحة من غير كود: محمد فتح صفحة
    # جديدة (٦١٥٩٨٤٠٣٥٣٩١٥٠) والنشر هيتحوّل عليها لما توكنها يوصل. من غير التثبيت،
    # توكن مستخدم شايف أكتر من صفحة بيوقّف النشر بـ«مش هنخمّن» — وده مقصود، بس
    # التثبيت بيخلي التحويل صريح ومتحقق منه بدل ما يكون تخمين.
    official = official_page()
    if official:
        match = [p for p in data if str(p.get('id')) == official]
        if not match:
            diag['official_page_id'] = official
            diag['blocked'] = 'official_page_missing'
            raise SystemExit(
                'WRONG_PAGE_HELD: الصفحة الرسمية %s مش في حسابات التوكن (%s) — '
                'مفيش نشر على أي صفحة تانية' % (official, listing))
        page, diag['source'] = match[0], 'official'
        diag['official_page_id'] = official
        if not page.get('access_token'):
            raise SystemExit('الصفحة الرسمية %s من غير access_token — التوكن مش عنده صلاحية نشر'
                             % official)
        PAGE_ID = str(page.get('id'))
        diag['page_found'] = True
        diag['page_link'] = (page.get('link') or '')[:120]
        return page['access_token'], (page.get('name') or ''), diag
    want = os.environ.get('FB_PAGE_ID', '').strip()
    if want:
        match = [p for p in data if str(p.get('id')) == want]
        if not match:
            # ممكن التوكن يكون توكن صفحة: بنقرا الصفحة نفسها بدل ما نفشل
            try:
                match = [_graph(token, want, {'fields': 'id,name,access_token,link'}, get=True)]
            except SystemExit as e:
                raise SystemExit('FB_PAGE_ID=%s مش متاح للتوكن (%s)' % (want, e))
        page, diag['source'] = match[0], 'pinned'
        diag['pinned_page_id'] = want
    elif len(data) == 1:
        page, diag['source'] = data[0], 'single'
    else:
        raise SystemExit('التوكن شايف %d صفحات — مش هنخمّن أنهي واحدة: %s'
                         % (len(data), listing))
    if not page.get('access_token'):
        raise SystemExit('صفحة %s (%s) من غير access_token — التوكن مش عنده صلاحية نشر'
                         % (page.get('name') or '?', page.get('id')))
    PAGE_ID = str(page.get('id'))
    diag['page_found'] = True
    diag['page_link'] = (page.get('link') or '')[:120]
    return page['access_token'], (page.get('name') or ''), diag


def message_for(slot):
    """نص البوست: الوصف اللي في الطابور بالحرف (فيه اللينك وسطر المجموعة).

    مفيش إعادة كتابة ومفيش رقم بيتحسب هنا — النص اللي هيظهر على الصفحة هو
    نفسه اللي الميديا كتبته وراجعه، عشان البوست والصفحة ما يختلفوش.
    """
    text = (slot.get('description') or '').strip()
    if not text:
        text = (slot.get('title') or '').strip()
        link = (slot.get('link') or '').strip()
        if link:
            text = (text + '\n\n' + link).strip()
    return text[:MESSAGE_LIMIT]


def social_image(slot):
    """صورة جاهزة من وكيل الميديا تغلب صورة الطابور المولّدة.

    (٢ يناير ٢٠٢٧، main) محمد: صور المنشورات بتتولّد بالنص جواها وبتتراجع قبل
    النشر. وكيل الميديا بيحطها في `assets/social/YYYY-MM-DD-20.jpg` قبل ١٩:٤٥،
    والناشر بيستخدمها بدل الصورة المولّدة. الاسم مربوط بسلوت الساعة ٢٠:٠٠ —
    فمش بنحط صورة سلوت ٢٠:٠٠ على منشور تاني في نفس اليوم.
    """
    raw = (slot.get('slot') or '').strip()
    if len(raw) < 13 or raw[11:13] != '20':
        return None
    day = raw[:10]
    p = os.path.join(ROOT, 'assets', 'social', '%s-20.jpg' % day)
    return p if os.path.exists(p) else None


def image_path(slot):
    over = social_image(slot)
    if over:
        return over
    rel = (slot.get('image') or '').strip()
    if not rel:
        return None
    path = rel if os.path.isabs(rel) else os.path.join(ROOT, rel)
    return path if os.path.exists(path) else None


def publish(token, slot, message, dry):
    """ينشر البوست ويرجّع (kind, post_id). بيرفع صورة لو موجودة، وإلا نص + لينك."""
    path = image_path(slot)
    if dry:
        print('dry run: would post %s (%s) · image %s · %d chars'
              % (slot.get('guid'), 'photo' if path else 'text',
                 os.path.basename(path) if path else 'none', len(message)))
        return ('photo' if path else 'text'), None
    if path:
        ctype = 'image/png' if path.lower().endswith('.png') else 'image/jpeg'
        with open(path, 'rb') as fh:
            data = fh.read()
        out = _graph(token, '%s/photos' % PAGE_ID,
                     {'message': message, 'published': 'true'},
                     {'source': (os.path.basename(path), data, ctype)})
        post_id = out.get('post_id') or out.get('id')
        return 'photo', post_id
    # مفيش صورة في الشيك أوت: البوست بيتنشر نص بلينكه بدل ما القناة تسكت.
    # الصورة الغايبة بتتسجل في السجل عشان تتصلح، مش تتخطى في صمت.
    _log({'event': 'fb_missing_image', 'guid': slot.get('guid'), 'image': slot.get('image')})
    fields = {'message': message}
    link = (slot.get('link') or '').strip()
    if link:
        fields['link'] = link
    out = _graph(token, '%s/feed' % PAGE_ID, fields)
    return 'text', out.get('id')


def verify(token, post_id):
    """الدليل: البوست بيتقرا من الـAPI بعد إنشائه. لو مش موجود، مش «published»."""
    if not post_id:
        return None
    try:
        return _graph(token, str(post_id), {'fields': 'id,created_time,permalink_url'}, get=True)
    except SystemExit as e:
        print('verification failed: %s' % e)
        return None


# ------------------------------------------------------------------- the run

def check_page(token):
    """بوابة: الصفحة الرسمية لازم تكون في حسابات التوكن. ١ = لأ.

    مش بتتحقق من «شايف صفحة واحدة» ولا من الاسم — بالمعرّف بس، عشان توكن شايف
    الصفحتين ما يخليش الناشر يختار لوحده.
    """
    official = official_page()
    if not official:
        print('::error::مفيش صفحة رسمية في data/fb_page.json — مفيش مرجع أتحقق منه')
        return 1
    try:
        _token, name, diag = resolve_page(token)
    except SystemExit as e:
        print('::error::%s' % e)
        return 1
    ids = diag.get('page_ids') or []
    if official not in ids:
        print('::error::الصفحة الرسمية %s مش في حسابات التوكن (شايف: %s)'
              % (official, ', '.join(ids) or 'مفيش'))
        return 1
    print('OK: الصفحة الرسمية %s موجودة (%s) · التوكن شايف %d صفحة'
          % (official, name or '?', len(ids)))
    return 0


def main(argv):
    token = os.environ.get('FB_PAGE_TOKEN', '').strip()
    if '--check-page' in argv:
        if not token:
            print('::error::FB_PAGE_TOKEN مش موجود — مش قادر أتحقق من الصفحة')
            return 1
        return check_page(token)
    write = '--write' in argv
    dry = '--dry-run' in argv or not write
    force = '--force' in argv
    only = None
    if '--slot' in argv:
        only = argv[argv.index('--slot') + 1]

    queue = load_queue()
    now = datetime.now(timezone.utc)
    window = timedelta(minutes=int(queue.get('fb_late_window_minutes', 180)))

    if '--status' in argv or (not write and not dry):
        status(queue, now, window)
        if not write and not dry:
            print('read-only run - add --write to publish')
            return 0

    if not token and not dry:
        # مش فشل: السر لسه ما اتضافش. الفشل المتكرر بلا سبب بيعلم الناس تتجاهل
        # التنبيهات، والحماية الحقيقية في إن السلوت بيفضل pending وبيبان في
        # --status بدل ما يتخطى في صمت.
        print('::notice::FB_PAGE_TOKEN مش موجود في الأسرار — مفيش نشر على فيسبوك في التشغيل ده.')
        status(queue, now, window)
        return 0

    since = cutover(queue)
    late = [s for s in queue['slots']
            if is_late(s, now, window) and not before_cutover(s, since)]
    for s in late:
        s['fb_state'] = 'missed'
        _log({'event': 'fb_missed', 'guid': s.get('guid'), 'slot': s.get('slot'),
              'reason': 'more than %d minutes late' % int(window.total_seconds() // 60)})
    if late and write:
        save_queue(queue)
        print('marked %d slot(s) missed' % len(late))

    if only:
        slot = next((s for s in queue['slots'] if s.get('guid') == only), None)
        if slot is None:
            raise SystemExit('no slot with guid %s' % only)
    else:
        # (١ يناير ٢٠٢٧) استثناء واحد مسمّى: سلوت التهنئة ما اتبعتش لفيسبوك
        # خالص (الزاب كان واقف) ومحمد طلب إنها تنزل. اللي عليه fb_backfill
        # بيتنشر بأثر رجعي، والباقي ممنوع.
        due = [s for s in queue['slots']
               if (is_due(s, now, window) and not before_cutover(s, since))
               or (s.get('fb_backfill') and fb_state(s) == 'pending')]
        if not due:
            nxt = min((slot_time(s) for s in queue['slots']
                       if fb_state(s) == 'pending' and not before_cutover(s, since)), default=None)
            print('nothing due · next %s' % (nxt.strftime('%Y-%m-%d %H:%M %z') if nxt else 'none'))
            return 0
        slot = sorted(due, key=slot_time)[0]

    print('publishing %s (%s)' % (slot['guid'], slot_time(slot).strftime('%Y-%m-%d %H:%M %z')))

    # idempotency: بوست اتسجل قبل كده مبيتبعتش تاني، مهما حصل في التشغيلات اللي فاتت.
    if slot.get('fb_post_id') and not force and not dry:
        print('SKIP %s — already published as %s' % (slot['guid'], slot['fb_post_id']))
        return 0

    # الحالة من origin/main قبل أي إرسال: تشغيلين متوازيين (يدوي + cron) شافوا
    # «pending» وبعتوا مرتين قبل كده. لو تشغيل تاني سبقنا، بنسكت.
    if not dry and not force:
        try:
            subprocess.run(['git', 'fetch', '-q', 'origin', 'main'], timeout=45, check=False)
            out = subprocess.run(['git', 'show', 'origin/main:data/post_queue.json'],
                                 capture_output=True, text=True, timeout=30)
            if out.returncode == 0:
                fresh = next((x for x in json.loads(out.stdout).get('slots', [])
                              if x.get('guid') == slot['guid']), None)
                if fresh and (fresh.get('fb_state') in ('published', 'sending')
                              or fresh.get('fb_post_id')):
                    print('SKIP %s — تشغيل تاني سبقنا (%s · %s)'
                          % (slot['guid'], fresh.get('fb_state'), fresh.get('fb_post_id')))
                    return 0
        except Exception as e:      # noqa: BLE001
            print('تحذير: مقدرتش أقرا حالة origin/main (%s) — مكمل بالحالة المحلية'
                  % type(e).__name__)

    if not dry:
        try:
            token, page_name, diag = resolve_page(token)
        except SystemExit as e:
            msg = str(e)
            if 'WRONG_PAGE_HELD' in msg:
                # مفيش نشر على صفحة مش رسمية — والحالة بتتسجل عشان تبان في
                # --status بدل ما السلوت يفضل pending للأبد أو يتحسب missed.
                print('::warning::%s' % msg)
                print('HELD %s — مفيش نشر على فيسبوك لحد ما الصفحة الرسمية تشتغل'
                      % slot['guid'])
                if write:
                    slot['fb_state'] = 'held_wrong_page'
                    slot['fb_held_reason'] = msg[:300]
                    slot['fb_diag'] = {'accounts_call': 'ok',
                                       'official_page_id': official_page(),
                                       'blocked': 'official_page_missing',
                                       'at': now.strftime('%Y-%m-%dT%H:%M:%SZ')}
                    save_queue(queue)
                return 0
            raise
        print('facebook page: %s (%s) · source %s'
              % (page_name or '?', PAGE_ID, diag.get('source')))
        slot['fb_diag'] = dict(diag, at=now.strftime('%Y-%m-%dT%H:%M:%SZ'))
        if diag.get('source') != 'pinned':
            _log({'event': 'fb_page_resolved', 'guid': slot.get('guid'), 'diag': diag})

    message = message_for(slot)
    if not message:
        raise SystemExit('slot %s has no text to publish' % slot['guid'])

    # claim قبل الإرسال — الحالة الأول، والحفظ فورًا.
    if write and not dry:
        slot['fb_state'] = 'sending'
        slot['fb_claim_at'] = now.strftime('%Y-%m-%dT%H:%M:%SZ')
        slot['fb_claim_run'] = os.environ.get('GITHUB_RUN_ID', '')
        save_queue(queue)

    try:
        kind, post_id = publish(token, slot, message, dry)
    except SystemExit as e:
        if write and not dry:
            slot['fb_state'] = 'failed'
            slot['fb_error'] = str(e)[:300]
            save_queue(queue)
        _log({'event': 'fb_error', 'guid': slot.get('guid'), 'error': str(e)[:300]})
        raise

    if dry:
        print('dry run - nothing written')
        return 0

    # الدليل قبل الحالة: البوست بيتقرا من الـAPI. من غيره الحالة تبقى unverified
    # مش published — «٢٠٠ من الـAPI» مش إثبات إن البوست على الصفحة.
    proof = verify(token, post_id)
    if not proof or not proof.get('id'):
        slot['fb_state'] = 'unverified'
        slot['fb_post_id'] = post_id
        slot['fb_kind'] = kind
        save_queue(queue)
        _log({'event': 'fb_unverified', 'guid': slot.get('guid'), 'post_id': post_id})
        print('::error::البوست اتبعت (id %s) بس مش مقروء من الـAPI — الحالة unverified' % post_id)
        return 1

    slot['fb_state'] = 'published'
    slot['fb_post_id'] = proof.get('id') or post_id
    slot['fb_permalink'] = proof.get('permalink_url') or ''
    slot['fb_published_at'] = now.strftime('%Y-%m-%dT%H:%M:%SZ')
    slot['fb_kind'] = kind
    slot['fb_created_time'] = proof.get('created_time') or ''
    slot.pop('fb_error', None)
    save_queue(queue)
    _log({'event': 'fb_posted', 'guid': slot.get('guid'), 'slot': slot.get('slot'),
          'post_id': slot['fb_post_id'], 'kind': kind,
          'minutes_late': max(0, int((now - slot_time(slot)).total_seconds() // 60))})
    print('published %s as %s (%s)' % (slot['guid'], slot['fb_post_id'], kind))
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main(sys.argv[1:]))
    except SystemExit:
        raise
    except Exception:
        import traceback
        tb = traceback.format_exc()
        print(tb)
        _log({'event': 'fb_publish_error', 'traceback': tb[-1500:]})
        sys.exit(1)
