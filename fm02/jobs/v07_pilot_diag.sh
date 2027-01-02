#!/bin/bash
set -euo pipefail
$PY $F/py/v07_pilot.py ${DIAG:-diag} $R/work/v07-pilot/lin $R/work/v07-pilot/replay
