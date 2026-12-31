#!/usr/bin/env python3
"""يبني data/sa-index.json لصفحة /search-advanced.html من المصادر الحقيقية:
resources.json (781) + opps/assets/data/opps-*.json (60) + data/life_services.json (51).
بيتطبّع اللغة لـ3 قيم، وبيصنّف موعد الفرصة (متاح/قرب يقفل/مفتوح دائم/غير محدد/انتهى) من الداتا فقط.
شغّله من جذر الريبو: python3 tools/gen_sa_index.py
"""
import json, glob, re, datetime, collections, os

TODAY = datetime.date(2026, 12, 28)

def lang3(v):
    v = (v or '').strip()
    if not v: return 'غير محدد'
    has_ar = 'عرب' in v
    has_en = ('إنجليز' in v or 'انجليز' in v)
    if 'متعدد' in v or (has_ar and has_en): return 'متعدد'
    if has_ar: return 'عربي'
    if has_en: return 'إنجليزي'
    return 'غير محدد'

def ar(o, k):
    v = o.get(k)
    return v.get('ar', '') if isinstance(v, dict) else (v or '')

def main():
    R = json.load(open('resources.json'))
    # (٢٩ ديسمبر) المكتبة الرئيسية ٧٩٠ سجل، والفهرس الشامل ١٣٤٢. البحث كان شايف
    # المكتبة بس، فـ٥٥٣ سجل موجودين على الموقع ومش موجودين في البحث. القاعدة الجديدة:
    # البحث يشوف كل سجل في الفهرس الشامل. السجل اللي مش في المكتبة بيتعلّم cat='1'
    # ورابطه صفحته /r/<id> بدل الرابط الخارجي.
    cat_records = []
    try:
        _c = json.load(open('data/canonical.json', encoding='utf-8'))
        _res_urls = {str(r.get('u') or '').rstrip('/').lower() for r in R['resources']}
        _res_names = {str(r.get('n') or '').strip() for r in R['resources']}
        for _e in _c.get('entries', []):
            _r = _e.get('views', {}).get('catalog') or {}
            _u = str(_r.get('source_url') or _r.get('url') or '').rstrip('/').lower()
            _nm = str(_r.get('name') or '').strip()
            # (٣١ ديسمبر) السجل اللي رابط مصدره ميت ومعلّم unavailable مايدخلش
            # البحث ولا الفهرس — بدل ما الزائر يفتحه ويلاقي 404. السجل نفسه بيفضل
            # في canonical.json بسببه، عشان الـregeneration مايرجّعهوش.
            if (_r.get('status') or '') == 'unavailable' or (_r.get('status_reason') or '') == 'dead-link':
                continue
            if not _nm or _nm in _res_names or (_u and _u in _res_urls):
                continue
            cat_records.append({
                'id': _e['eid'], 'n': _nm, 'e': _r.get('en') or '',
                's': (_r.get('sec') or '').lower(), 'c': _r.get('sub') or '',
                't': _r.get('type') or '', 'l': lang3(_r.get('lang_ar') or _r.get('lang')),
                'f': _r.get('cost_ar') or '', 'hot': '0',
                'ar': '1' if _r.get('status3') == 'works' else '0',
                'v': (_r.get('checked') or '')[:10],
                'u': '/r/%s' % _e['eid'],
                'd': (_r.get('desc') or '')[:400],
                'tags': _r.get('tags') or [],
                'cat': '1',
            })
    except Exception:
        cat_records = []

    # (٢٩ ديسمبر) الوصف والوسوم كانوا بره الفهرس، فبحث «بديل الفوتوشوب» كان بيرجع صفر
    # حتى لو الوصف بيقول «بديل». بنجيب الوسوم من canonical بمطابقة الرابط، والوصف من
    # resources.json نفسه.
    tags_by_url = {}
    try:
        canon = json.load(open('data/canonical.json', encoding='utf-8'))
        for e in canon.get('entries', []):
            rec = e.get('views', {}).get('catalog') or {}
            u = str(rec.get('source_url') or rec.get('url') or '').rstrip('/').lower()
            if u and rec.get('tags'):
                tags_by_url[u] = rec['tags']
    except Exception:
        pass
    res = [{'id': r['id'], 'n': r.get('n', ''), 'e': r.get('e', ''), 's': r.get('s', ''), 'c': r.get('c', ''),
            't': r.get('t', ''), 'l': lang3(r.get('l')), 'f': r.get('f', ''),
            'hot': '1' if r.get('hot') is True else '0', 'ar': '1' if r.get('arch') else '0',
            'v': r.get('v', ''), 'u': r.get('u', ''),
            'd': (r.get('d') or '')[:400],
            'tags': tags_by_url.get(str(r.get('u') or '').rstrip('/').lower(), [])}
           for r in R['resources']]
    raw = []
    for f in sorted(glob.glob('opps/assets/data/opps-*.json')):
        try: j = json.load(open(f))
        except Exception: continue
        for v in (j.values() if isinstance(j, dict) else [j]):
            if isinstance(v, list): raw += [o for o in v if isinstance(o, dict) and 'kind' in o]
    opps = []
    for o in raw:
        dates = o.get('dates') or {}
        dl = dates.get('deadline')
        rolling = bool(re.search(r'دائم|مستمر|rolling|على مدار العام', json.dumps(dates, ensure_ascii=False)))
        if dl:
            try:
                dd = datetime.date.fromisoformat(str(dl)[:10])
                state = 'انتهى' if dd < TODAY else ('قرب يقفل' if (dd - TODAY).days <= 30 else 'متاح')
            except Exception:
                state = 'غير محدد'
        elif rolling:
            state = 'مفتوح دائم'
        else:
            state = 'غير محدد'
        cids = o.get('country_ids') or []
        opps.append({'id': o.get('id') or ar(o, 'title_ar'), 'n': ar(o, 'title_ar') or ar(o, 'name'),
                     'o': ar(o, 'publisher_ar'), 's': ar(o, 'summary'), 'kind': o.get('kind', ''),
                     'status': o.get('status', ''), 'country': cids[0] if cids else '',
                     'mode': o.get('mode', ''), 'field': (o.get('field_ids') or [])[:3],
                     'lang': (o.get('language_ids') or [])[:3], 'dl': str(dl)[:10] if dl else '',
                     'state': state, 'u': (o.get('links') or {}).get('apply') or o.get('url') or ''})
    LS = json.load(open('data/life_services.json'))
    sv = [{'id': s['id'], 'n': s.get('name', ''), 'sub': s.get('sub', ''), 'cat': s.get('cat', ''),
           'aud': (s.get('audience') or [])[:3] if isinstance(s.get('audience'), list) else ([s.get('audience')] if s.get('audience') else []),
           'ent': s.get('entity', ''), 'u': s.get('url', '')} for s in LS['services']]
    lk = json.load(open('opps/assets/data/lookups.json'))
    labels = {'secs': {s['id']: s['title'] for s in R['sections']},
              'subs': {x['key']: x['ar'] for x in LS['subsections']},
              'fields': {x['id']: x['ar'] for x in lk.get('fields', [])},
              'countries': {x['id']: x['ar'] for x in lk.get('countries', [])},
              'languages': {x['id']: x['ar'] for x in lk.get('languages', [])},
              'kinds': {'job': 'وظيفة', 'course': 'دورة', 'scholarship': 'منحة', 'internship': 'تدريب', 'fellowship': 'زمالة'},
              'statuses': {'open': 'مفتوح', 'upcoming': 'قريبًا', 'pending': 'قيد المراجعة', 'closed': 'مغلق', 'archived': 'مؤرشف'},
              'modes': {'onsite': 'حضوري', 'online': 'أونلاين', 'remote': 'عن بعد'}}
    res = res + cat_records
    out = {'meta': {'generated': TODAY.isoformat(),
                    'counts': {'resources': len(res), 'opps': len(opps), 'services': len(sv)},
                    'labels': labels},
           'resources': res, 'opps': opps, 'services': sv}
    json.dump(out, open('data/sa-index.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('resources', len(res), 'opps', len(opps), 'services', len(sv),
          'states', dict(collections.Counter(o['state'] for o in opps)),
          'bytes', os.path.getsize('data/sa-index.json'))

if __name__ == '__main__':
    main()
