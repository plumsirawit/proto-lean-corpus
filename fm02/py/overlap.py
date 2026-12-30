"""Cross-source statement-cluster overlap (provisional problem_cluster_id = alpha-normalized statement hash).

usage: overlap.py OUT.json NAME=ITEMS.jsonl [NAME=ITEMS.jsonl ...]
For each source: distinct clusters, clusters shared with each other source, and clusters unique to it in priority order
(the order given: a cluster counts for the first source that has it). Aggregates only."""
import sys, json, collections

OUT = sys.argv[1]
S = collections.OrderedDict()
for a in sys.argv[2:]:
    name, path = a.split('=', 1)
    ks = set()
    for l in open(path):
        i = l.find('"norm_statement_sha256": "')
        if i >= 0:
            ks.add(l[i + 26:i + 26 + 64])
    S[name] = ks
res = dict(clusters={k: len(v) for k, v in S.items()}, pairwise={}, new_in_priority_order={})
names = list(S)
for i, a in enumerate(names):
    for b in names[i + 1:]:
        res['pairwise'][f'{a}&{b}'] = len(S[a] & S[b])
seen = set()
for a in names:
    new = S[a] - seen
    res['new_in_priority_order'][a] = len(new); seen |= S[a]
res['all_clusters'] = len(seen)
json.dump(res, open(OUT, 'w'), indent=1)
print(json.dumps(res, indent=1))
