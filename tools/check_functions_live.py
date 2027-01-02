"""بوابة الفنكشن على اللايف: الفنكشن لازم تكون موجودة فعلًا.

(٢ يناير ٢٠٢٧، main) السبب: بوابة «assistant functions must be live» كانت
بتتخطى نفسها (SKIP) طول ما الصفحات بتنادي /api/ask، فتشغيل عدّى والفنكشن
اختفت بعده بدقيقتين ونشرة تانية نزّلت أصول بس. البوابة دي بتقيس الرد نفسه:
  GET  /api/ask    → 405 وجسمه فيه post_only (يعني الكود رد، مش ستاتيك)
  POST /api/report → 400 على جسم فاضي
وأي رد ستاتيك 404 (صفحة HTML) = فشل، لأن معناه مفيش فنكشن.
"""
import json, sys, time, urllib.error, urllib.request

BASE = 'https://ezz-library.pages.dev'


def req(path, method='GET', data=None):
    url = BASE + path + '?cb=' + str(int(time.time() * 1000))
    r = urllib.request.Request(url, method=method, data=data,
                               headers={'User-Agent': 'ezz-gate/1.0',
                                        'Cache-Control': 'no-cache',
                                        'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(r, timeout=25) as h:
            return h.status, h.read(400).decode('utf-8', 'replace'), h.headers.get('content-type', '')
    except urllib.error.HTTPError as e:
        return e.code, e.read(400).decode('utf-8', 'replace'), e.headers.get('content-type', '')
    except Exception as e:
        return 0, type(e).__name__, ''


def main():
    # النشرة بتوصل الـCDN بعد ثواني — بنعيد المحاولة بدل ما نفشل على السباق.
    for attempt in range(6):
        rc = once()
        if rc == 0:
            return 0
        time.sleep(15)
    print('::error::الفنكشن لسه مش شغالة بعد ٩٠ ثانية')
    return 1


def once():
    bad = []
    code, body, ct = req('/api/ask', 'GET')
    if code != 405 or 'post_only' not in body:
        bad.append('/api/ask GET=%s ct=%s body=%r (لازم 405 و post_only)' % (code, ct, body[:80]))
    code2, body2, ct2 = req('/api/report', 'POST', data=b'{}')
    if code2 != 400:
        bad.append('/api/report POST {} = %s ct=%s body=%r (لازم 400)' % (code2, ct2, body2[:80]))
    if bad:
        print('::error::الفنكشن مش شغالة على اللايف')
        for b in bad:
            print('  ✗', b)
        return 1
    print('OK: الفنكشن شغالة — /api/ask 405 post_only · /api/report 400 على جسم فاضي')
    return 0


if __name__ == '__main__':
    sys.exit(main())
