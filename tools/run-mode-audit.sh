#!/usr/bin/env bash
# (١ يناير ٢٠٢٧) تشغيل mode-audit بطريقة بتعيش بعد نهاية النداء.
# السبب: أي عملية تتطلق من نداء bash بتتقتل لما النداء يرجع، والجولة بتطلع
# partial=yes وبتقول رقم ناقص. setsid + disown بيخلّيها تكمل لحد الآخر.
# الاستخدام: bash tools/run-mode-audit.sh dark /tmp/out.json [pages-file]
set -u
MODE="${1:-dark}"; OUT="${2:-/tmp/mode-$MODE.json}"; PAGES="${3:-/workspace/monitor-pages.txt}"
setsid nohup node tools/mode-audit.js --mode "$MODE" --pages "$PAGES" --out "$OUT" \
  > "${OUT%.json}.log" 2>&1 < /dev/null &
disown
echo "started mode=$MODE out=$OUT log=${OUT%.json}.log"
