#!/usr/bin/env bash
# Rejects drift between the canonical database and everything generated from it.
# The canonical file is the only source; the two view files and every displayed
# number must be reproducible from it. Reverse import (build_canonical.py) is for
# recovery or migration only and is not part of this check.
set -euo pipefail
cd "$(dirname "$0")/.."
echo "== 1/6 view files reproduce byte-for-byte from the canonical database"
python3 tools/gen_views.py . --check
echo "== 2/6 lossless roundtrip and every displayed number"
python3 tools/verify_roundtrip.py .
echo "== 3/6 sitemap matches the pages that exist"
python3 tools/gen_sitemap.py . --check
echo "== 4/6 feed.xml matches the current data"
python3 tools/gen_feed_xml.py . --check
echo "== 5/6 every displayed number comes from data/stats.json"
python3 tools/sync_numbers.py . --check
echo "== 6/6 section notice dates come from the data"
python3 tools/sync_notes.py --check
echo "OK: no drift"
