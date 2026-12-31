"""Cross-source statement-cluster overlap (provisional problem_cluster_id = alpha-normalized statement hash).

usage: overlap.py OUT.json NAME=ITEMS.jsonl[,ITEMS2.jsonl...][@TRACE_DIR,TRACE_DIR...] [...]
For each source: distinct clusters among candidates and, when trace dirs are given, among verified proofs (ok=true in
items-*.jsonl of any listed dir); clusters shared pairwise; and clusters new in priority order (the order given: a cluster
counts for the first source that has it). Aggregates only."""
import sys, json, glob, collections

OUT = sys.argv[1]
CAND, VER = collections.OrderedDict(), collections.OrderedDict()
for a in sys.argv[2:]:
    name, spec = a.split('=', 1)
    path, _, tdirs = spec.partition('@')
    ok = None
    if tdirs:
        ok = set()
        for d in tdirs.split(','):
            for f in glob.glob(d + '/items-*.jsonl'):
                for l in open(f):
                    r = json.loads(l)
                    if r.get('ok'): ok.add(r['id'])
    ks, kv = set(), set()
    for l in (l for p in path.split(',') for l in open(p)):
        i = l.find('"norm_statement_sha256": "')
        if i < 0: continue
        k = l[i + 26:i + 26 + 64]; ks.add(k)
        if ok is not None:
            j = l.find('"id": "'); pid = l[j + 7:l.find('"', j + 7)]
            if pid in ok: kv.add(k)
    CAND[name] = ks
    if ok is not None: VER[name] = kv

def summ(S):
    res = dict(clusters={k: len(v) for k, v in S.items()}, pairwise={}, new_in_priority_order={})
    names = list(S)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            res['pairwise'][f'{a}&{b}'] = len(S[a] & S[b])
    seen = set()
    for a in names:
        res['new_in_priority_order'][a] = len(S[a] - seen); seen |= S[a]
    res['all_clusters'] = len(seen)
    return res
res = dict(candidates=summ(CAND), verified=summ(VER) if VER else None)
json.dump(res, open(OUT, 'w'), indent=1); print(json.dumps(res, indent=1))
