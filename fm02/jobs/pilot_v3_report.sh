set -euo pipefail
P=$R/work/pilot-v3
$PY $F/py/pilot_v3.py report $P $1 $F/data/renames_v3_verified.json
