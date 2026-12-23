#!/usr/bin/env bash
# Rejects drift between the canonical database and everything generated from it.
# The canonical file is the only source; the two view files and every displayed
# number must be reproducible from it. Reverse import (build_canonical.py) is for
# recovery or migration only and is not part of this check.
set -euo pipefail
cd "$(dirname "$0")/.."
echo "== 1/16 view files reproduce byte-for-byte from the canonical database"
python3 tools/gen_views.py . --check
echo "== 2/16 lossless roundtrip and every displayed number"
python3 tools/verify_roundtrip.py .
echo "== 3/16 sitemap matches the pages that exist"
python3 tools/gen_sitemap.py . --check
echo "== 4/16 feed.xml matches the current data"
python3 tools/gen_feed_xml.py . --check
echo "== 5/16 every displayed number comes from data/stats.json"
python3 tools/sync_numbers.py . --check
echo "== 6/16 section notice dates come from the data"
python3 tools/sync_notes.py --check
echo "== 7/16 facebook feed matches the data and every card image exists"
python3 tools/gen_feed.py --check
echo "== 8/16 post_queue caption numbers come from the data"
python3 tools/sync_queue_numbers.py --check
echo "== 9/16 poster numbers come from the data and the images were not hand-edited"
python3 tools/check_posters.py
echo "== 10/16 every paid card names its free alternative"
python3 tools/check_free_alt.py
echo "== 11/16 no resource is repeated across the library or the catalog"
python3 tools/check_dupes.py .
echo "== 12/16 changelog.json matches the additions in the data"
python3 tools/gen_changelog.py . --check
echo "== 13/16 every section has a share card and Open Graph tags"
python3 tools/gen_og.py . --check
echo "== 14/16 a partial-free card that states its limits states them with a source"
python3 tools/check_free_facts.py .
echo "== 15/16 the feeds and the runtime data files are never served from a cache"
python3 - <<'CHK'
import io, sys
h = io.open('_headers', encoding='utf-8').read()
blocks = {}
cur = None
for line in h.splitlines():
    if line and not line[0].isspace() and not line.startswith('#'):
        cur = line.strip()
        blocks.setdefault(cur, '')
    elif cur and line.strip():
        blocks[cur] += line
bad = [p for p in ('/facebook-feed.xml', '/feed.xml')
       if p not in blocks or 'no-store' not in blocks[p] or 'CDN-Cache-Control' not in blocks[p]]
if bad:
    print('FAIL these feeds can be cached: %s' % ', '.join(bad)); sys.exit(1)
# the pages read these at runtime, so a cached copy hides records that are
# already live in the HTML: the search index went stale exactly that way.
stale = [p for p in ('/data/*', '/catalog/data/*')
         if p not in blocks or 'no-cache' not in blocks[p] or 'CDN-Cache-Control' not in blocks[p]]
if stale:
    print('FAIL these data files can be cached: %s' % ', '.join(stale)); sys.exit(1)
print('PASS both feeds are no-store and the runtime data files are no-cache on the CDN')
CHK
echo "== 16/16 every list page ships its cards in the HTML, not only in JS"
python3 tools/prerender_lists.py --check
echo "OK: no drift"
