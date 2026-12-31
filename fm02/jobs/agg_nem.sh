set -euo pipefail
W=$R/work
$PY $F/py/agg_stats.py $W/agg-nem-1.json nemotron=$W/nemotron/trace-v3 nemotron_m1=$W/nemotron/trace-v3-m1 nemotron_p2=$W/nemotron/trace-p2
