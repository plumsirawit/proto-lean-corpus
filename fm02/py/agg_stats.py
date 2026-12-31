"""Sum per-task trace stats (aggregates only).

usage: agg_stats.py OUT.json NAME=TRACE_DIR[,TRACE_DIR...] [...]
Per name: tasks, items attempted, pass, fail classes, skips, emitted ATOM rows (parquet metadata), sup/total chars,
core-hours (wall_s x 8), and derived per-proof and per-1k figures."""
import sys, json, glob, collections
import pyarrow.parquet as pq
OUT = sys.argv[1]; res = {}
KEEP = ('items', 'pass', 'fail', 'fail_error', 'fail_axioms', 'fail_stall', 'fail_nodecl', 'fail_other', 'fail_exception',
        'skip_statement_mismatch', 'skip_native_decide', 'sup_chars', 'total_chars', 'wall_s', 'restarts')
for a in sys.argv[2:]:
    name, ds = a.split('=', 1); C = collections.Counter(); rows = 0; tasks = 0
    for d in ds.split(','):
        for f in glob.glob(d + '/stats-*.json'):
            s = json.load(open(f)); tasks += 1
            for k in KEEP:
                if isinstance(s.get(k), (int, float)): C[k] += s[k]
        for f in glob.glob(d + '/rows-*.parquet'):
            rows += pq.ParquetFile(f).metadata.num_rows
    n, p = C['items'], C['pass']; ch = C['wall_s'] * 8 / 3600
    res[name] = dict(C, tasks=tasks, rows=rows, core_h=round(ch, 1), pass_rate=round(p / max(n, 1), 4),
                     rows_per_proof=round(rows / max(p, 1), 1), sup_per_proof=round(C['sup_chars'] / max(p, 1)),
                     total_per_proof=round(C['total_chars'] / max(p, 1)), core_h_per_1k=round(ch / max(n, 1) * 1000, 2))
json.dump(res, open(OUT, 'w'), indent=1); print(json.dumps(res, indent=1))
