# STP first (lwm dedups against stp's items), then 2,000-item chunks for each lane.
set -euo pipefail
L=$R/work/lanes; mkdir -p $L
$PY $F/py/prep_lanes.py stp $R/src/stp-0320 $L/stp
bash $F/jobs/split_by_2000.sh $L/stp/items.jsonl $L/stp/chunks
$PY $F/py/prep_lanes.py lwm $R/src/lwm-sft $L/lwm
bash $F/jobs/split_by_2000.sh $L/lwm/items.jsonl $L/lwm/chunks
