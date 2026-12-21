#!/usr/bin/env bash
# اختبار فلاتر الفهرس في متصفح حقيقي: بيختار من القائمة نفسها (مش من الرابط)
# ويتأكد إن العدد بيتغير والرابط بيتحدث، وإن زرار الإفراغ بيرجّع كل حاجة.
# التشغيل من جذر المستودع: bash tools/probe_catalog.sh
set -euo pipefail
cd "$(dirname "$0")/.."
PORT="${PORT:-8099}"
TMP="catalog/_probe.html"
cleanup() { rm -f "$TMP"; [ -n "${SRV:-}" ] && kill "$SRV" 2>/dev/null || true; }
trap cleanup EXIT

python3 - "$TMP" <<'PY'
import sys
t = open('catalog/search.html', encoding='utf-8').read()
probe = '''<script>window.addEventListener("load",function(){
  var out=[];
  function count(){return document.querySelectorAll("#recs .rec").length;}
  function pick(v){var s=document.getElementById("fAud"); if(!s) return false;
    s.value=v; s.dispatchEvent(new Event("change",{bubbles:true})); return true;}
  setTimeout(function(){
    var sel=document.getElementById("fAud");
    if(!sel){document.title="NO_AUD_SELECT";return;}
    var base=count();
    var cats=["researcher","school","senior","freelance","home","uni","employee"];
    var i=0;
    (function step(){
      if(i>=cats.length){
        var r=document.getElementById("fReset");
        if(r){ r.click(); }
        setTimeout(function(){
          out.push({reset:count(), resetUrl:location.search});
          document.title=JSON.stringify({base:base,cases:out});
        },600); return;
      }
      var c=cats[i++];
      pick(c);
      setTimeout(function(){
        out.push({cat:c, n:count(), url:location.search});
        step();
      },600);
    })();
  },1800);
});</script>'''
open(sys.argv[1], 'w', encoding='utf-8').write(t.replace('</body>', probe + '\n</body>', 1))
PY

python3 -m http.server "$PORT" >/tmp/probe-server.log 2>&1 &
SRV=$!
sleep 1.5
CHROME="$(command -v google-chrome || command -v chromium || true)"
[ -z "$CHROME" ] && { echo "SKIP: no chrome on this machine"; exit 0; }
"$CHROME" --headless=new --disable-gpu --no-sandbox --window-size=1200,900 \
  --virtual-time-budget=12000 --dump-dom "http://127.0.0.1:$PORT/$TMP" 2>/dev/null \
  | grep -o '<title>[^<]*</title>' | sed 's/<[^>]*>//g' > /tmp/probe-result.json
cat /tmp/probe-result.json
python3 - <<'PY'
import json, sys
raw = open('/tmp/probe-result.json', encoding='utf-8').read().strip()
if not raw or raw == 'NO_AUD_SELECT':
    print('FAIL: the beneficiary select is missing'); sys.exit(1)
d = json.loads(raw)
fails = []
for c in d['cases']:
    if 'cat' not in c:
        continue
    if c['n'] == d['base']:
        fails.append('%s: count did not change (%d)' % (c['cat'], c['n']))
    if 'aud=' + c['cat'] not in c['url']:
        fails.append('%s: url did not carry the filter (%r)' % (c['cat'], c['url']))
reset = [c for c in d['cases'] if 'reset' in c]
if not reset or reset[0]['reset'] != d['base']:
    fails.append('reset did not restore the list (%s vs %s)' % (reset[0]['reset'] if reset else None, d['base']))
print('\n'.join('FAIL: ' + f for f in fails) if fails else 'PASS: every category filters, the url follows, and reset restores')
sys.exit(1 if fails else 0)
PY
