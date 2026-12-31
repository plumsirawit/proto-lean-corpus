set -euo pipefail
W=$R/work
$PY $F/py/agg_stats.py $W/agg-v2-1.json goedel_v2=$W/goedel-v2/trace-v3 goedel_v2_m1b1=$W/goedel-v2/trace-v3-m1-b1
