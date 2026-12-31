set -euo pipefail
$PY - $R/work/lts-pilot <<'PY'
import sys, json, glob, collections, re
O = sys.argv[1]; ax = collections.Counter(); ex = collections.Counter(); first = collections.Counter(); C = collections.Counter()
items = {json.loads(l)['id']: json.loads(l) for l in open(O + '/items.jsonl')}
seen = set()
for f in glob.glob(O + '/trace/items-*.jsonl'):
    for l in open(f):
        r = json.loads(l); seen.add(r['id'])
        for a in r.get('bad_axioms') or []: ax[re.sub(r'S_[A-Za-z0-9_]+', 'S_*', a)] += 1
        if r.get('exception'): ex[str(r['exception'])[:100]] += 1
        if not r.get('ok') and r.get('errors_pos'):
            it = items[r['id']]; L = r['errors_pos'][0][0] or 0
            C['first_err_in_prelude' if L <= it['prelude_lines'] else 'first_err_in_proof'] += 1
            if L <= it['prelude_lines']: first[re.sub(r'`[^`]*`', '`_`', r['errors_pos'][0][2])[:80]] += 1
missing = [i for i in items if i not in seen]
C['missing'] = len(missing); C['missing_native'] = sum('native_decide' in items[i]['code'] for i in missing)
print(dict(C)); print('AXIOMS', ax.most_common(10)); print('EXC', ex.most_common(10)); print('PRELUDE-ERR', first.most_common(10))
for i in list(items)[:400]:
    pass
PY
