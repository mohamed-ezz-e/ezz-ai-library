#!/usr/bin/env python3
"""حالة الرابط: مصدر واحد بيتكتب في الفهرس.

بيقرأ link-state.json (مخرج tools/link_report.py من فحص lychee اليومي)
وبيكتب status3 + link_detail + checked على سجلات catalog/data/catalog.json.

الحالات: works · down · blocked · recheck
  blocked = محجوب عن الفحص الآلي (403/429/503/شهادة) — مش رابط ميت، بيفتح في المتصفح.

الاستخدام:
  python3 tools/apply_link_state.py . --state link-state.json --report   # يعرض بلا كتابة
  python3 tools/apply_link_state.py . --state link-state.json --apply    # يكتب
"""
import json
import sys

STATES = ('works', 'down', 'blocked', 'recheck', 'manual')
CAT = 'catalog/data/catalog.json'


def load(root, state_path):
    cat = json.load(open('%s/%s' % (root, CAT), encoding='utf-8'))
    state = json.load(open(state_path, encoding='utf-8'))
    return cat, state


def apply(cat, state, max_change_pct=10.0):
    checked = state.get('checked') or ''
    urls = state.get('urls') or {}
    changed = 0
    counts = dict((s, 0) for s in STATES)
    for rec in cat.get('records', []):
        url = (rec.get('url') or '').strip()
        cur = rec.get('status3') or 'works'
        hit = urls.get(url)
        if hit:
            new = hit.get('state')
            detail = hit.get('why') or ''
        else:
            new = 'works'
            detail = ''
        if new not in STATES:
            new = 'recheck'
        moved = cur != new or (detail or '') != (rec.get('link_detail') or '')
        if moved:
            changed += 1
            rec['status3'] = new
            rec['link_detail'] = detail
            if checked:
                rec['checked'] = checked
        counts[new] += 1
    return changed, counts


def main(argv):
    root = argv[1] if len(argv) > 1 else '.'
    state_path = 'link-state.json'
    if '--state' in argv:
        state_path = argv[argv.index('--state') + 1]
    cat, state = load(root, state_path)
    total = len(cat.get('records', []))
    if not (state.get('urls') or {}):
        print('link-state.json فاضي — مفيش كتابة. الحالة القديمة أأمن.')
        return 0
    changed, counts = apply(cat, state)
    print('سجلات: %d · اتغيرت: %d' % (total, changed))
    print(' · '.join('%s=%d' % (k, counts[k]) for k in STATES))
    pct = (100.0 * changed / total) if total else 0.0
    limit = 10.0
    if '--max-change-pct' in argv:
        limit = float(argv[argv.index('--max-change-pct') + 1])
    if pct > limit:
        print('تحذير: التغيير %.1f%% من الفهرس (الحد %.1f%%) — مش هيكتب. '
              'الكوميت اليومي مش مكان يقلب الفهرس بسبب عطل في الفحص.' % (pct, limit))
        return 0
    if changed == 0:
        print('مفيش تغيير حقيقي — مفيش كتابة.')
        return 0
    if '--apply' in argv:
        with open('%s/%s' % (root, CAT), 'w', encoding='utf-8') as fh:
            json.dump(cat, fh, ensure_ascii=False, separators=(',', ':'))
            fh.write('\n')
        print('اتكتب في %s' % CAT)
    else:
        print('(تجربة — مفيش كتابة. استخدم --apply)')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
