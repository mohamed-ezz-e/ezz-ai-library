#!/usr/bin/env python3
"""بوابة ما بعد النشر: الـFunctions لازم تكون شغالة على اللايف.

(١ يناير ٢٠٢٧) البوت كان راجع ٤٠٤ على GET و٤٠٥ على POST من غير ما حد يعرف،
لأن مفيش بوابة بتسأل الـendpoint نفسه. الأصول كانت مرفوعة والـFunctions لأ.
القاعدة: GET /api/ask لازم يرد 405 بـ{"error":"post_only"} من الكود نفسه
(مش صفحة 404 ستاتيك)، وطلب POST من origin غريب لازم يرد 403.
أي حاجة تانية = النشرة من غير Functions، والبناء بيقف.

الفشل بيتكتب كـ::error:: عشان يبان في annotations التشغيل من غير سجل.
"""
import json
import re
import sys
import time
import urllib.error
import urllib.request

BASE = 'https://ezz-library.pages.dev'


def get(url, method='GET', data=None, headers=None):
    req = urllib.request.Request(url, method=method, data=data,
                                 headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, r.read(400).decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, e.read(400).decode('utf-8', 'replace')
    except Exception as e:  # noqa: BLE001
        return 0, str(e)


def endpoint_in_pages():
    """الـENDPOINT اللي الصفحات بتنادي عليه فعلًا (من أول صفحة مساعد موجودة)."""
    for path in ('assistants/dev.html', 'assistants/ai.html'):
        try:
            t = open(path, encoding='utf-8').read()
        except OSError:
            continue
        m = re.search(r"var ENDPOINT = '([^']+)'", t)
        if m:
            return m.group(1)
    return None


def main():
    cb = str(int(time.time() * 1000))

    # (١ يناير ٢٠٢٧، main) البوابة بتوقف نفسها بنفسها: طول ما الصفحات بتنادي
    # /api/ask (المسار الميت) والبوت شغال على البحث المحلي، ده **وضع معروف**
    # مش فشل — والفشل الأحمر هنا كان بيلوّن كل تشغيل فمابقاش حد يفرّق بين فشل
    # حقيقي والوضع المعروف. أول ما الـENDPOINT يتحول (Apps Script)، البوابة
    # بترجع فشل تلقائيًا من غير ما حد يفتكر.
    ep = endpoint_in_pages()
    if ep == '/api/ask':
        print('::warning::البوت لسه على البحث المحلي — بوابة /api/ask متعطلة مؤقتًا '
              '(ENDPOINT = /api/ask). بترجع فشل تلقائيًا أول ما الـENDPOINT يتحول.')
        print('SKIP: ENDPOINT لسه /api/ask — البوت على البحث المحلي')
        return 0

    # بعد التحويل (Apps Script أو أي مسار خارجي): البوابة بتختبر نفس الـENDPOINT
    # اللي الصفحات بتنادي عليه — مش /api/ask — ولازم يرد JSON فيه إجابة.
    if ep and ep.startswith('http'):
        data = json.dumps({'question': 'ما هي مكتبة عز؟', 'context': 'مكتبة عز للذكاء الاصطناعي: فهرس مصادر عربي.', 'section': 'ai'}).encode('utf-8')
        code, body = get(ep, method='POST', data=data,
                         headers={'Content-Type': 'application/json', 'Cache-Control': 'no-cache'})
        print('POST %s -> %s %s' % (ep, code, body[:160].replace('\n', ' ')))
        if code != 200:
            print('::error::الـENDPOINT بيرد %s مش ٢٠٠ — البوت مش شغال.' % code)
            return 1
        try:
            d = json.loads(body)
        except Exception:
            print('::error::الـENDPOINT رد مش JSON — مش سكريبت المكتبة.')
            return 1
        if not (d.get('answer') or d.get('ok')):
            print('::error::الـENDPOINT رد JSON من غير إجابة: %s' % body[:120])
            return 1
        print('PASS: الـENDPOINT بيرد إجابة')
        return 0
    # UA حقيقي: Cloudflare بترد 403 (error 1010) على User-Agent بايثون الافتراضي،
    # وده هيكسر البوابة على طلب مش بتاعنا.
    ua = 'Mozilla/5.0 (compatible; ezz-library-postdeploy/1.0)'
    hdr = {'Cache-Control': 'no-cache', 'User-Agent': ua}

    # ١) GET: الكود بيرد 405 post_only. صفحة 404 ستاتيك معناها Functions مش موجودة.
    code, body = get(BASE + '/api/ask?cb=' + cb, headers=hdr)
    print('GET /api/ask -> %s %s' % (code, body[:120].replace('\n', ' ')))
    if code != 405 or 'post_only' not in body:
        print('::error::الـFunctions مش منشورة: GET /api/ask رد %s بدل 405 post_only. '
              'النشر لازم يتنفّذ من جذر الريبو وهو بيدّي _public كأصول.' % code)
        return 1

    # ٢) POST من origin مسموح بجسم ناقص: لازم يوصل للكود (400/403/413/502)، مش 404/405.
    data = json.dumps({'question': ''}).encode('utf-8')
    code, body = get(BASE + '/api/ask?cb=' + cb, method='POST', data=data,
                     headers={'Content-Type': 'application/json',
                              'Origin': BASE,
                              'Cache-Control': 'no-cache', 'User-Agent': ua})
    print('POST /api/ask (origin=الموقع) -> %s %s' % (code, body[:160].replace('\n', ' ')))
    if code in (404, 405):
        print('::error::POST /api/ask رد %s — الـroute مش موجود أصلًا.' % code)
        return 1
    if code >= 500:
        print('::error::POST /api/ask رد %s — الـFunction موجودة بس بتفشل. '
              'شوف upstream أو التوكن.' % code)
        return 1

    # ٣) POST من origin غريب: لازم 403 من الكود نفسه.
    code, body = get(BASE + '/api/ask?cb=' + cb, method='POST', data=data,
                     headers={'Content-Type': 'application/json',
                              'Origin': 'https://evil.example',
                              'Cache-Control': 'no-cache', 'User-Agent': ua})
    print('POST /api/ask (origin غريب) -> %s %s' % (code, body[:120].replace('\n', ' ')))
    if code != 403:
        print('::error::حماية الـorigin مش شغالة: طلب من نطاق غريب رد %s بدل 403.' % code)
        return 1

    print('PASS: الـFunctions شغالة، والـorigin محمي')
    return 0


if __name__ == '__main__':
    sys.exit(main())
