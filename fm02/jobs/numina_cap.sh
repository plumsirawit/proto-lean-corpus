# Re-prep Numina with the maxHeartbeats cap and extract only the items whose code changed (to re-trace).
set -euo pipefail
mkdir -p $R/work/numina-cap
$PY $F/py/prep_numina.py $R/src $R/work/numina-cap
$PY - <<'PY'
import json
R = '/cluster/scratch/spongnakintr/lvr-formalmath-02/work'
old = {json.loads(l)['id']: json.loads(l)['code'] for l in open(f'{R}/numina/items.jsonl')}
n = 0; same_ids = True
with open(f'{R}/numina-cap/items_changed.jsonl', 'w') as fo:
    for l in open(f'{R}/numina-cap/items.jsonl'):
        it = json.loads(l)
        if it['id'] not in old: same_ids = False; continue
        if it['code'] != old[it['id']]:
            fo.write(l); n += 1
print('changed', n, 'ids_stable', same_ids, 'old', len(old))
PY
mkdir -p $R/work/numina-cap/chunks && cp $R/work/numina-cap/items_changed.jsonl $R/work/numina-cap/chunks/chunk-00000.jsonl
