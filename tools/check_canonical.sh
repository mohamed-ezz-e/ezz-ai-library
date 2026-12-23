#!/usr/bin/env bash
# Rejects drift between the canonical database and everything generated from it.
# The canonical file is the only source; the two view files and every displayed
# number must be reproducible from it. Reverse import (build_canonical.py) is for
# recovery or migration only and is not part of this check.
set -euo pipefail
cd "$(dirname "$0")/.."
echo "== 1/14 view files reproduce byte-for-byte from the canonical database"
python3 tools/gen_views.py . --check
echo "== 2/14 lossless roundtrip and every displayed number"
python3 tools/verify_roundtrip.py .
echo "== 3/14 sitemap matches the pages that exist"
python3 tools/gen_sitemap.py . --check
echo "== 4/14 feed.xml matches the current data"
python3 tools/gen_feed_xml.py . --check
echo "== 5/14 every displayed number comes from data/stats.json"
python3 tools/sync_numbers.py . --check
echo "== 6/14 section notice dates come from the data"
python3 tools/sync_notes.py --check
echo "== 7/14 facebook feed matches the data and every card image exists"
python3 tools/gen_feed.py --check
echo "== 8/14 post_queue caption numbers come from the data"
python3 tools/sync_queue_numbers.py --check
echo "== 9/14 poster numbers come from the data and the images were not hand-edited"
python3 tools/check_posters.py
echo "== 10/14 every paid card names its free alternative"
python3 tools/check_free_alt.py
echo "== 11/14 no resource is repeated across the library or the catalog"
python3 tools/check_dupes.py .
echo "== 12/14 changelog.json matches the additions in the data"
python3 tools/gen_changelog.py . --check
echo "== 13/14 every section has a share card and Open Graph tags"
python3 tools/gen_og.py . --check
echo "== 14/14 a partial-free card that states its limits states them with a source"
python3 tools/check_free_facts.py .
echo "OK: no drift"
