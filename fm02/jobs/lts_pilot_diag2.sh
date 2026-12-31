set -euo pipefail
$PY - $R/work/lts-pilot <<'PY'
import sys, json, glob, collections, re
O = sys.argv[1]; items = {json.loads(l)['id']: json.loads(l) for l in open(O + '/items.jsonl')}
alt = collections.Counter(); chk = collections.Counter(); n = 0
for it in items.values(): chk[str(it['provenance'].get('checked_against'))[:40]] += 1
for f in glob.glob(O + '/trace/items-*.jsonl'):
    for l in open(f):
        r = json.loads(l)
        for L, c, m in r.get('errors_pos') or []:
            if 'Invalid alternative name' in m:
                alt[m[:160]] += 1
                if n < 2:
                    n += 1; lines = items[r['id']]['code'].split('\n'); print('----', r['id'], L); print('\n'.join(lines[max(0, L - 4):L + 2]))
        if r.get('exception', '') and 'unsupported' in r['exception'] and n < 4:
            n += 1; print('---- IMPORTS', [x for x in items[r['id']]['code'].split('\n') if 'import' in x][:6])
print(chk.most_common(5)); print(alt.most_common(8))
PY
