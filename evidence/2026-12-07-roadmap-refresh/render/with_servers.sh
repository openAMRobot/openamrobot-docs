#!/bin/bash
# Usage: with_servers.sh <command...>; exports VB (viewer base url) and DB (direct CAD page base url), fresh ports per call.
W=/work
export LD_LIBRARY_PATH=$W/syslibs/usr/lib/x86_64-linux-gnu PLAYWRIGHT_BROWSERS_PATH=$W/pw NODE_PATH=$W/node/node_modules
P1=$((20000 + RANDOM % 20000)); P2=$((P1 + 1))
(cd ${VROOT:-$W/openamrobot-docs/docs/assets/roadmap} && exec python3 -m http.server $P1 >/dev/null 2>&1) & S1=$!
(cd $W/cad/direct && exec python3 -m http.server $P2 >/dev/null 2>&1) & S2=$!
for i in $(seq 1 40); do curl -sf -o /dev/null http://localhost:$P1/model/look.js && curl -sf -o /dev/null http://localhost:$P2/meta.json && break; sleep 0.25; done
export VB=http://localhost:$P1/ DB=http://localhost:$P2/
sed -i "s#http://localhost:[0-9]*/model/three-r160.min.js#http://localhost:$P1/model/three-r160.min.js#" $W/cad/direct/index.html
"$@"; rc=$?
kill $S1 $S2 2>/dev/null
exit $rc
