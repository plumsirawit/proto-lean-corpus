set -euo pipefail
L=$R/work/lanes
$PY $F/py/agg_stats.py $R/work/agg-lanes-1.json stp=$L/stp/trace lwm=$L/lwm/trace
