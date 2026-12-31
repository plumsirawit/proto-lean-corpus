"""CPU-bottleneck metrics for trace runs (aggregates only).

usage: pilot_metrics.py OUT.json NAME=TRACE_DIR [NAME=TRACE_DIR ...]
Per run: per-proof wall ms p50/p95/p99 (all attempts and verified only; stalls count at the stall limit), stall count,
core-hours per 1,000 attempts (sum over tasks of wall_s x 8 cores), supervised chars, unique supervised chars
(distinct (goals_before, tactic) rows), and unique supervised chars per core-hour."""
import sys, json, glob, hashlib
import numpy as np, pyarrow.parquet as pq

OUT = sys.argv[1]; res = {}
for a in sys.argv[2:]:
    name, d = a.split('=', 1)
    ms_all, ms_ok, stalls, n = [], [], 0, 0
    for f in glob.glob(d + '/items-*.jsonl'):
        for l in open(f):
            r = json.loads(l); n += 1
            if r.get('exception') == 'stall':
                stalls += 1; ms_all.append(45000); continue
            if r.get('ms') is not None:
                ms_all.append(r['ms'])
                if r.get('ok'): ms_ok.append(r['ms'])
    wall = sum(json.load(open(f)).get('wall_s', 0) for f in glob.glob(d + '/stats-*.json'))
    coreh = wall * 8 / 3600
    keys, sup = set(), 0; usup = 0
    for f in glob.glob(d + '/rows-*.parquet'):
        t = pq.read_table(f, columns=['goals_before', 'tactic'])
        for g, tac in zip(t.column('goals_before').to_pylist(), t.column('tactic').to_pylist()):
            s = len(tac) + 1; sup += s
            k = hashlib.blake2b(json.dumps([g, tac], ensure_ascii=False).encode(), digest_size=8).digest()
            if k not in keys:
                keys.add(k); usup += s
    p = lambda v, q: round(float(np.percentile(v, q))) if v else None
    res[name] = dict(attempts=n, verified=len(ms_ok), stalls=stalls,
                     ms_all={'p50': p(ms_all, 50), 'p95': p(ms_all, 95), 'p99': p(ms_all, 99)},
                     ms_verified={'p50': p(ms_ok, 50), 'p95': p(ms_ok, 95), 'p99': p(ms_ok, 99)},
                     core_h=round(coreh, 1), core_h_per_1k=round(coreh / max(n, 1) * 1000, 2),
                     sup_chars=sup, unique_sup_chars=usup, unique_sup_chars_per_core_h=round(usup / max(coreh, 1e-9)))
json.dump(res, open(OUT, 'w'), indent=1); print(json.dumps(res, indent=1))
