"""Unique ATOM supervised characters, best proof per statement vs all variants (aggregates only).

usage: unique_best.py OUT.json NAME=TRACE_DIR[,TRACE_DIR...] [...]
Rows of verified proofs (rows-*.parquet; a later dir overrides an earlier one for the same proof id). Statement = provisional
cluster (norm_statement_sha256). Best proof per statement = the verified proof with the fewest supervised chars (a lower
bound). Row identity = (goals_before, tactic); supervised chars = len(tactic) + 1 (EOS). Uniqueness is within each NAME."""
import sys, json, glob, hashlib, collections
import numpy as np, pyarrow.parquet as pq
OUT = sys.argv[1]; res = {}
key = lambda g, t: hashlib.blake2b(json.dumps([g, t], ensure_ascii=False).encode(), digest_size=8).digest()
def uniq(keys, sup):
    if not keys: return 0
    k = np.frombuffer(b''.join(keys), dtype='<u8'); s = np.asarray(sup, dtype=np.int64)
    _, i = np.unique(k, return_index=True); return int(s[i].sum())
for a in sys.argv[2:]:
    name, ds = a.split('=', 1); files = []
    for d in ds.split(','): files += [(d, f) for f in sorted(glob.glob(d + '/rows-*.parquet'))]
    owner, psup, pclu = {}, collections.Counter(), {}
    for di, (d, f) in enumerate(files):
        t = pq.read_table(f, columns=['proof_id', 'norm_statement_sha256', 'tactic'])
        seen = set()
        for pid, c, tac in zip(t.column('proof_id').to_pylist(), t.column('norm_statement_sha256').to_pylist(), t.column('tactic').to_pylist()):
            if pid not in seen:
                seen.add(pid)
                if owner.get(pid) != d: psup[pid] = 0
                owner[pid] = d
            psup[pid] += len(tac) + 1; pclu[pid] = c
    best = {}
    for pid, c in pclu.items():
        if c not in best or psup[pid] < psup[best[c]]: best[c] = pid
    bestset = set(best.values())
    ka, sa, kb, sb = [], [], [], []
    for d, f in files:
        t = pq.read_table(f, columns=['proof_id', 'goals_before', 'tactic'])
        for pid, g, tac in zip(t.column('proof_id').to_pylist(), t.column('goals_before').to_pylist(), t.column('tactic').to_pylist()):
            if owner.get(pid) != d: continue
            k = key(g, tac); s = len(tac) + 1
            ka.append(k); sa.append(s)
            if pid in bestset: kb.append(k); sb.append(s)
    res[name] = dict(proofs=len(pclu), statements=len(best), rows_all=len(ka), sup_all=int(sum(sa)), unique_sup_all=uniq(ka, sa),
                     rows_best=len(kb), sup_best=int(sum(sb)), unique_sup_best=uniq(kb, sb))
    print(name, res[name], flush=True)
json.dump(res, open(OUT, 'w'), indent=1)
