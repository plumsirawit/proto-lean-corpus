#!/bin/bash
# Quick check of the 2 Jan exporter fixes on the pilot (no re-trace): re-linearize, compare (v07.py), stratified sample.
# Also confirms the flat constructed files are byte-identical to the ones cold-replayed (so the pilot replay stays valid).
set -euo pipefail
O=$R/work/v07-pilot; N=$O/lin-v2; rm -rf $N $O/out-v2; mkdir -p $N $O/out-v2
$PY $F/py/v07_pilot.py linearize $O/items.jsonl $O/trace $N
cmp <(sha256sum < $O/lin/flat_items.jsonl) <(sha256sum < $N/flat_items.jsonl) && echo "FLAT_IDENTICAL yes" || echo "FLAT_IDENTICAL no"
export FM02_TRACER_SHA256=$(cut -d' ' -f1 $R/bin/fm02trace-v07.sha256) FM02_RUN_ID=pilot-v2-$(date +%Y%m%dT%H%M) \
       FM02_TRACER_REV=$(git -C ~/lvr-formalmath-02 rev-parse --short HEAD)
$PY $F/py/v07.py compare $N $O/replay $O/env.json $O/out-v2 > $O/out-v2/compare.log
tail -c 3000 $O/out-v2/compare.log
$PY $F/py/v07.py sample $N $O/out-v2 $O/env.json ${PER_STRATUM:-60}
cat $N/lin_stats.json
