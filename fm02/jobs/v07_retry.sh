#!/bin/bash
# run.sbatch: ARGS="ids NAME" or "merge NAME"  (W = $R/work/v07/NAME)
set -euo pipefail
W=$R/work/v07/$2
case $1 in
ids)   $PY $F/py/v07_retry.py ids $W/replay $W/lin/flat_items.jsonl $W/retry_items.jsonl ;;
merge) rm -rf $W/replay-merged; $PY $F/py/v07_retry.py merge $W/replay $W/replay-retry $W/replay-merged ;;
esac
