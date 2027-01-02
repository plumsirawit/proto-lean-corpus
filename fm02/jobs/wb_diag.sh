#!/bin/bash
set -euo pipefail
$PY $F/py/wb_diag.py $R/work/v07/waveb 2>&1 | head -${LINES_MAX:-260}
