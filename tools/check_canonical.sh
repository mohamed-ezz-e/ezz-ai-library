#!/usr/bin/env bash
# Rejects drift between the canonical database and everything generated from it.
# The canonical file is the only source; the two view files and every displayed
# number must be reproducible from it. Reverse import (build_canonical.py) is for
# recovery or migration only and is not part of this check.
set -euo pipefail
cd "$(dirname "$0")/.."
echo "== 1/2 view files reproduce byte-for-byte from the canonical database"
python3 tools/gen_views.py . --check
echo "== 2/2 lossless roundtrip and every displayed number"
python3 tools/verify_roundtrip.py .
echo "OK: no drift"
