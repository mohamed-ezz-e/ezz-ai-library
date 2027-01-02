#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يسجّل نتيجة نشر تيك توك/يوتيوب في الطابور — الحلقة اللي كانت ناقصة.

المشكلة (١ يناير ٢٠٢٧): الناشر (وكيل الميديا) **مش قادر يكتب في الريبو**، فـ
`tiktok_state` عمره ما بيبقى `published`، والناشر لو اعتمد على الطابور هيعيد
نشر نفس السلوت تاني يوم. تليجرام عنده الحلقة دي (telegram_state بيتكتب)،
وتيك توك لأ.

الاستخدام:
    python3 tools/tiktok_ledger.py . ledger.json [--write]

ledger.json: قائمة زي
    [{"guid": "ezz-1200-2027-01-01", "published_at": "2027-01-01T10:01:00Z",
      "url": "https://www.tiktok.com/@ezzlibrary/video/123", "platform": "tiktok"}]

بيقبل كمان {"posts": [...]} أو سطر JSON لكل سطر. `platform` الافتراضي tiktok؛
لو youtube بيكتب في youtube_state/youtube_url.
مفيش إدخال لسلوت مش موجود = خطأ صريح، مش تجاهل صامت.
"""
import json
import os
import sys

QUEUE = 'data/post_queue.json'


def load_ledger(path):
    raw = open(path, encoding='utf-8').read().strip()
    try:
        data = json.loads(raw)
    except Exception:
        data = [json.loads(l) for l in raw.splitlines() if l.strip()]
    if isinstance(data, dict):
        data = data.get('posts') or data.get('entries') or [data]
    return data


def main(argv):
    root = argv[1] if len(argv) > 1 and not argv[1].startswith('-') else '.'
    rest = [a for a in argv[1:] if not a.startswith('-') and a != root]
    if not rest:
        print('usage: tiktok_ledger.py <repo> <ledger.json> [--write]')
        return 2
    write = '--write' in argv
    qp = os.path.join(root, QUEUE)
    q = json.load(open(qp, encoding='utf-8'))
    by_guid = {s.get('guid'): s for s in q['slots']}
    entries = load_ledger(rest[0])
    done, missing = 0, []
    for e in entries:
        g = e.get('guid')
        s = by_guid.get(g)
        if not s:
            missing.append(g)
            continue
        plat = (e.get('platform') or 'tiktok').lower()
        when = e.get('published_at') or e.get('at') or ''
        url = e.get('url') or ''
        if plat.startswith('you'):
            s['youtube_state'] = 'published'
            s['youtube_published_at'] = when
            s['youtube_url'] = url
        else:
            s['tiktok_state'] = 'published'
            s['tiktok_published_at'] = when
            s['tiktok_url'] = url
        done += 1
        print('  %-24s %-8s %s %s' % (g, plat, when, url))
    if write and done:
        json.dump(q, open(qp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('سُجّل %d · مش موجود %d%s' % (done, len(missing), (': ' + ', '.join(map(str, missing))) if missing else ''))
    return 0 if not missing else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
