#!/bin/bash
# v0.7 pilot stage 5 (run.sbatch): cold-replay comparison, schema v1.0 tables, driver v2 interchange, metrics.
set -euo pipefail
O=$R/work/v07-pilot
export FM02_TRACER_SHA256=$(cut -d' ' -f1 $R/bin/fm02trace-v07.sha256) FM02_RUN_ID=pilot-$(date +%Y%m%dT%H%M)
$PY $F/py/v07_pilot.py compare $O/lin $O/replay $O/env.json
$PY $F/py/v07_pilot.py export $O/lin $O/env.json
