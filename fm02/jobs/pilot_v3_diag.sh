set -euo pipefail
P=$R/work/pilot-v3
$PY - $P $F/py <<'PY'
import sys, json, glob, collections
sys.path.insert(0, sys.argv[2]); import pilot_v3 as V
P = sys.argv[1]; T = V.trace([P + '/r0/trace']); n = 0; shapes = collections.Counter()
for l in open(P + '/r0/items.jsonl'):
    it = json.loads(l); r = T.get(it['id'])
    if not r or r.get('ok'): continue
    lines = it['code'].split('\n')
    for line, col, msg in r.get('errors_pos') or []:
        if not V.DEL.search(msg or ''): continue
        kind = 'noprog' if 'made no progress' in msg else 'closed'
        if V.delete(lines, line, col, kind) is not None: continue
        L = lines[line - 1] if line and line <= len(lines) else ''
        pre = L[:col] if col is not None else ''
        why = 'pre_ws' if pre.strip() == '' else 'mid:' + pre.rstrip()[-6:]
        shapes[why if why == 'pre_ws' else 'mid:' + pre.rstrip().split()[-1][-8:] if pre.strip() else why] += 1
        if n < 25:
            n += 1; print('----', kind, msg[:60].replace('\n', ' '), '| col', col)
            for k in range(max(0, line - 3), min(len(lines), line + 2)): print(('>>' if k == line - 1 else '  ') + lines[k][:150])
print(shapes.most_common(25))
PY
