#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""قراءة دليل التكلفة من صفحة المصدر نفسها — سجل واحد لكل زيارة، مع احترام robots.

قواعد صارمة:
  · مورد واحد ما يتزارش مرتين في نفس اليوم (data/cost_probe_state.json).
  · robots.txt بيتقرأ لكل هوست؛ Disallow = «ممنوع بالـrobots» ومفيش جلب.
  · 403/429/5xx = «غير متحقق» مع الكود، ومفيش إعادة محاولة في نفس اليوم.
  · مفيش تصنيف من غير جملة صريحة. الجملة نفسها هي cost_evidence (≤140 حرف).
  · cost_source = اللينك اللي اتقرأ منه فعلًا.

  python3 tools/cost_probe.py . --limit 25        # يزور ويكتب في canonical
  python3 tools/cost_probe.py . --report          # ملخص الأرقام
"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

STATE = 'data/cost_probe_state.json'
UA = 'Mozilla/5.0 (compatible; ezz-library-cost-probe/1.0)'
SEC_ORDER = ['AI', 'EDU', 'BOOK']
DELAY = 1.0

RULES = [
    ('free_egypt',    [r'مجان\w*\s+في\s+مصر']),
    ('free_students', [r'مجان\w*\s+(للطلاب|للمعلمين|للمدارس|للجامعات|for students)']),
    ('trial',         [r'تجربة\s+مجانية', r'فترة\s+تجريبية', r'free trial', r'try\s+free']),
    ('free_limits',   [r'خطة\s+مجانية[^.]{0,40}\d', r'free\s+plan[^.]{0,40}\d', r'\d+\s*(فيديو|دقيقة|دقايق|صفحة|ملف|طلب|عملية)\s*(شهريًا|يوميًا|في الشهر|في اليوم)']),
    ('free',          [r'مجاني\s+بالكامل', r'مجان\w*\s+دائم', r'خطة\s+مجانية\s+دائمة', r'100%\s*free', r'completely\s+free', r'always\s+free']),
    ('paid',          [r'\bمدفوع\b', r'paid\s+plan', r'سعر\s+الاشتراك']),
]
# حقول بطاقة المورد اللي بتتقرا من نفس الصفحة. كل قيمة لازم جملة صريحة من
# الصفحة نفسها (≤١٤٠ حرف) + اللينك اللي اتقرأت منه + التاريخ. مفيش جملة = الحقل
# بيفضل null مع سبب «غير متاح للتحقق»، ومفيش تخمين ولا قيمة افتراضية.
ATTR_RULES = [
    ('card_required', True,  [r'بطاقة\s+(ائتمان|بنكية|فيزا|ماستر)', r'credit\s+card', r'payment\s+card']),
    ('card_required', False, [r'بدون\s+(بطاقة|كارت)', r'no\s+credit\s+card', r'without\s+a\s+card',
                              r'no\s+card\s+required']),
    ('signup_required', True,  [r'إنشاء\s+حساب', r'تسجيل\s+حساب', r'sign\s?up', r'create\s+an\s+account',
                                r'register\s+(for|an)\s']),
    ('signup_required', False, [r'بدون\s+تسجيل', r'بدون\s+إنشاء\s+حساب', r'no\s+sign[\s-]?up',
                                r'without\s+(an\s+)?account', r'no\s+account\s+(needed|required)']),
    ('works_in_egypt', True,  [r'متاح\w*\s+في\s+مصر', r'يعمل\s+في\s+مصر', r'available\s+in\s+egypt']),
    ('works_in_egypt', False, [r'غير\s+متاح\w*\s+في\s+مصر', r'not\s+available\s+in\s+egypt',
                               r'محجوب\s+في\s+مصر']),
    ('commercial_use', True,  [r'الاستخدام\s+التجاري\s+(مسموح|متاح)', r'مسموح\s+لل?استخدام\s+التجاري',
                               r'free\s+for\s+commercial\s+use', r'commercial\s+use\s+(is\s+)?(allowed|permitted)']),
    ('commercial_use', False, [r'غير\s+مسموح\s+لل?استخدام\s+التجاري', r'ممنوع\s+الاستخدام\s+التجاري',
                               r'not\s+(allowed|permitted)\s+for\s+commercial',
                               r'commercial\s+use\s+(is\s+)?not\s+(allowed|permitted)']),
    ('needs_vpn', True, [r'يحتاج\s+(إلى\s+)?VPN', r'requires?\s+(a\s+)?VPN', r'VPN\s+(مطلوب|لازم)']),
]

NO_PRICE = [r'اتصل\s+بنا', r'تواصل\s+معنا\s+لل', r'contact\s+(us|sales)', r'request\s+a\s+quote', r'حسب\s+الطلب']


def load(p, d):
    try:
        return json.load(open(p, encoding='utf-8'))
    except (OSError, ValueError):
        return d


def norm_url(u):
    u = (u or '').strip()
    if not u.startswith('http'):
        return ''
    return u


def robots_ok(url):
    """بيرجع True/False/None (None = مش قادر يقرأ robots، بنكمل بحذر)."""
    p = urllib.parse.urlparse(url)
    rp = '%s://%s/robots.txt' % (p.scheme, p.netloc)
    try:
        req = urllib.request.Request(rp, headers={'User-Agent': UA})
        txt = urllib.request.urlopen(req, timeout=15).read().decode('utf-8', 'replace')
    except Exception:
        return None
    active, disallow = False, []
    for line in txt.splitlines():
        line = line.split('#')[0].strip()
        if not line or ':' not in line:
            continue
        k, v = line.split(':', 1)
        k, v = k.strip().lower(), v.strip()
        if k == 'user-agent':
            active = (v == '*')
        elif k == 'disallow' and active and v:
            disallow.append(v)
    path = p.path or '/'
    return not any(path.startswith(d) for d in disallow)


def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'ar,en;q=0.8'})
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.geturl(), r.read().decode('utf-8', 'replace')


def visible(html):
    html = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', html, flags=re.S | re.I)
    txt = re.sub(r'<[^>]+>', ' ', html)
    txt = txt.replace('&nbsp;', ' ').replace('&amp;', '&').replace('&quot;', '"')
    return re.sub(r'\s+', ' ', txt).strip()


def classify(text):
    for label, pats in RULES:
        for p in pats:
            m = re.search(p, text, re.I)
            if m:
                s = max(0, m.start() - 60)
                return label, text[s:m.end() + 60][:140]
    for p in NO_PRICE:
        if re.search(p, text, re.I):
            return None, 'الصفحة بتحوّل للتواصل بدل سعر معلن'
    return None, None


NEGATION = re.compile(r'(لا\s|ليس|بدون|غير\s|مش\s|no\s|not\s|without\s|never\s)', re.I)


def attrs(text):
    """بترجع {اسم الحقل: (القيمة, الجملة)} للحقول اللي ليها جملة صريحة بس.

    قاعدة النفي: «لا تحتاج بطاقة ائتمان» مش إثبات إن فيه بطاقة. أي مطابقة
    للقيمة True وقبلها نفي في نفس الجملة بتترمي، والنفي الصريح بيتقرا من
    قواعده لوحده (بدون بطاقة = False).
    """
    out = {}
    for field, value, pats in ATTR_RULES:
        if field in out:
            continue
        for p in pats:
            m = re.search(p, text, re.I)
            if not m:
                continue
            if value is True and NEGATION.search(text[max(0, m.start() - 30):m.start()]):
                continue
            a = max(0, m.start() - 50)
            out[field] = (value, text[a:m.end() + 50][:140])
            break
    return out


def main(argv):
    root = [a for a in argv[1:] if not a.startswith('--')]
    root = root[0] if root else '.'
    st_path = os.path.join(root, STATE)
    st = load(st_path, {'visits': {}, 'results': {}})
    today = time.strftime('%Y-%m-%d')

    if '--report' in argv:
        res = st.get('results', {})
        tally = {}
        for v in res.values():
            tally[v.get('status')] = tally.get(v.get('status'), 0) + 1
        print('نتائج الفحص:', tally)
        got = sum(1 for v in res.values() if v.get('status') == 'evidence')
        print('نسبة الإصابة: %d/%d' % (got, len(res) or 1))
        return 0

    limit = 60
    if '--limit' in argv:
        limit = int(argv[argv.index('--limit') + 1])
    only_secs = None
    if '--sec' in argv:
        only_secs = {x.strip().upper() for x in argv[argv.index('--sec') + 1].split(',') if x.strip()}

    can_path = os.path.join(root, 'data/canonical.json')
    can = json.load(open(can_path, encoding='utf-8'))
    # --attrs: الزيارة دي مخصوصة لحقول البطاقة الستة (works_in_egypt أولها)،
    # مش للتكلفة. الهدف = أي سجل ناقصه حقل من الستة، بغض النظر عن cost_class.
    # القاعدة زي ما هي: الجملة + اللينك + التاريخ، وإلا الحقل يفضل null.
    attr_mode = '--attrs' in argv
    # --recheck-no-price: إعادة فحص السجلات اللي حكمها «غير معلن» وفيها cost_source.
    # --recheck-unsourced: السجلات اللي ليها حكم تكلفة وبلا مصدر مسجّل، بالأولوية
    # اللي اتفقنا عليها (paid وfree_limits الأول لأن الخطأ فيهم بيكلّف فلوس،
    # وبعدهم free_signup وfree_students/free_egypt، وأخيرًا open_access وopen_source).
    # الاتنين بيقروا من الصفحة نفسها ويسجّلوا الجملة + المصدر + التاريخ، أو
    # «غير معلن» بتاريخ الفحص لو مفيش جملة — عشان السجل ما يتزارش مرتين على الفاضي.
    recheck_np = '--recheck-no-price' in argv
    recheck_un = '--recheck-unsourced' in argv
    UN_PRIORITY = ['paid', 'free_limits', 'free_signup', 'free_students', 'free_egypt',
                   'open_access', 'open_source']
    targets = []
    for e in can['entries']:
        c = (e.get('views') or {}).get('catalog')
        if not c:
            continue
        if attr_mode:
            if all(c.get(f) is not None for f, _v, _p in ATTR_RULES if f in
                   ('works_in_egypt', 'commercial_use', 'needs_vpn', 'card_required', 'signup_required')):
                continue
        elif recheck_np:
            if c.get('cost_class') != 'no_price_listed' or not c.get('cost_source'):
                continue
        elif recheck_un:
            if c.get('cost_class') not in UN_PRIORITY or c.get('cost_source'):
                continue
        elif c.get('cost_class') not in (None, '', 'unknown'):
            continue
        url = norm_url(c.get('cost_source') if recheck_np else c.get('url'))
        if not url:
            continue
        host = urllib.parse.urlparse(url).netloc
        if st['visits'].get(host) == today:
            continue
        prev = st['results'].get(e.get('eid'), {})
        if prev.get('date') == today:
            continue
        if prev.get('status') == 'robots':
            continue                      # ممنوع بالـrobots = ممنوع للأبد، مش بيتزار تاني
        if prev.get('status') == 'blocked' and (prev.get('retry_after') or '') > today:
            continue                      # محجوب: مش بنعاود قبل ميعاد إعادة المحاولة
        sec = c.get('sec')
        if only_secs and (sec or '').upper() not in only_secs:
            continue
        prio = UN_PRIORITY.index(c.get('cost_class')) if recheck_un else 0
        targets.append((prio, 0 if sec in SEC_ORDER else 1, SEC_ORDER.index(sec) if sec in SEC_ORDER else 9, e['eid'], c, url, host))
    targets.sort()
    done = 0
    touched = []
    for _p, _, __, eid, c, url, host in targets[:limit]:
        touched.append(eid)
        st['visits'][host] = today
        rec = {'date': today, 'url': url}
        r = robots_ok(url)
        if r is False:
            rec.update(status='robots', reason='robots-disallowed')
            c['cost_reason'] = 'robots-disallowed'
            st['results'][eid] = rec
            done += 1
            continue
        else:
            try:
                final, html = fetch(url)
                txt = visible(html)
                label, quote = classify(txt)
                found = attrs(txt)
                for f, (val, ev) in found.items():
                    c[f] = val
                    c[f + '_evidence'] = ev
                    c[f + '_source'] = final
                    c[f + '_checked'] = today
                if label == 'free_limits' and quote:
                    c['free_limits'] = quote
                    c['free_limits_source'] = final
                    c['free_limits_checked'] = today
                if label:
                    c['cost_class'] = label
                    c['cost_source'] = final
                    c['cost_evidence'] = quote
                    c['cost_checked'] = today
                    c.pop('cost_reason', None)
                    rec.update(status='evidence', cls=label, quote=quote, source=final)
                elif quote:
                    c['cost_reason'] = quote[:140]
                    c['cost_source'] = final
                    c['cost_checked'] = today
                    rec.update(status='no_price', reason=quote[:140])
                else:
                    c['cost_reason'] = ('غير معلن — الصفحة اتقرت ومفيش فيها جملة تسعير'
                                        if (recheck_np or recheck_un) else 'مفيش جملة تسعير في الصفحة')
                    c['cost_source'] = final
                    c['cost_checked'] = today
                    rec.update(status='no_price', reason='مفيش جملة تسعير في الصفحة')
            except urllib.error.HTTPError as e:
                rec.update(status='blocked', code=e.code, reason='HTTP %d' % e.code,
                           retry_after=time.strftime('%Y-%m-%d', time.localtime(time.time() + 3 * 86400)))
                c['cost_reason'] = 'الصفحة ردت %d — غير متحقق' % e.code
                c['cost_checked'] = today
            except Exception as e:
                rec.update(status='error', reason=str(e)[:80])
                c['cost_reason'] = 'تعذّر الجلب: %s' % str(e)[:80]
                c['cost_checked'] = today
        st['results'][eid] = rec
        done += 1
        time.sleep(DELAY)
    json.dump(can, open(can_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(st, open(st_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('اتزار %d سجل · %s' % (done, {k: sum(1 for v in st['results'].values() if v.get('status') == k)
                                       for k in set(v.get('status') for v in st['results'].values())}))
    cyc = {'ts': time.strftime('%Y-%m-%dT%H:%M'), 'probed': done}
    for k in ('evidence', 'blocked', 'robots', 'no_price', 'error'):
        cyc[k] = sum(1 for e in touched if st['results'].get(e, {}).get('status') == k)
    st.setdefault('cycles', []).append(cyc)
    st['cycles'] = st['cycles'][-40:]
    json.dump(st, open(st_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('الدورة: %s · إصابة الدورة %.0f%%' % (cyc, 100.0 * cyc['evidence'] / max(1, done)))
    remaining = sum(1 for e in can['entries']
                    if (e.get('views') or {}).get('catalog', {}).get('cost_class') in (None, '', 'unknown'))
    print('متبقي unknown: %d' % remaining)
    last3 = st['cycles'][-3:]
    if len(last3) == 3:
        rate = sum(c['evidence'] for c in last3) / max(1, sum(c['probed'] for c in last3))
        print('متوسط آخر ٣ دورات: %.0f%%%s' % (100 * rate,
              ' ← تحت ١٥٪: وقّف وبلّغ main' if rate < 0.15 else ''))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
