set -euo pipefail
mkdir -p $R/work/survey61
$PY $F/py/fail_survey.py $R/work/survey61/fail_survey_v2.json
