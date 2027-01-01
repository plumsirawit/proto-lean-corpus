#!/bin/bash
# v0.7 pilot stage 3 (run.sbatch): linearize original traces -> flat constructed files + expected trajectories.
set -euo pipefail
O=$R/work/v07-pilot
$PY $F/py/v07_pilot.py linearize $O/items.jsonl $O/trace $O/lin
