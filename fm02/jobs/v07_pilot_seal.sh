#!/bin/bash
# v0.7 pilot: checksum the private pilot outputs (stay on $SCRATCH; only aggregates go to git)
set -euo pipefail
cd $R/work/v07-pilot/lin
sha256sum driver_v2_input.jsonl proofs.parquet steps.parquet replay.parquet metrics.json lin_stats.json ../env.json > SHA256SUMS
cat SHA256SUMS; ls -la driver_v2_input.jsonl proofs.parquet steps.parquet replay.parquet
$PY - <<'PY'
import pyarrow.parquet as pq, collections, json
R = pq.read_table('replay.parquet').to_pylist()
print('segments', len(R), collections.Counter((r['status'], r['failure_class']) for r in R).most_common())
S = pq.read_table('steps.parquet', columns=['in_trajectory', 'action_kind', 'is_compound', 'projection_status', 'is_shortened_head']).to_pylist()
t = [s for s in S if s['in_trajectory']]
print('steps', len(S), 'in_traj', len(t), collections.Counter(s['action_kind'] for s in t).most_common())
print('unbound_heads_in_traj', sum(1 for s in t if s['action_kind'] == 'head' and s['projection_status'] != 'rewritten'),
      'compound_unflagged', sum(1 for s in t if s['action_kind'] in ('compound_line', 'compound_block') and not s['is_compound']))
P = pq.read_table('proofs.parquet', columns=['closure_status', 'linearization']).to_pylist()
print('proofs', len(P), collections.Counter((p['closure_status'], p['linearization']) for p in P).most_common())
PY
