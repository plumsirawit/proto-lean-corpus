# Nemotron Pass 2 prep: items_p2.jsonl from the variants outside the best 2, then 2,000-item chunks.
set -euo pipefail
W=$R/work/nemotron
$PY $F/py/prep_nemotron.py pass2 $W
bash $F/jobs/split_by_2000.sh $W/items_p2.jsonl $W/chunks-p2
