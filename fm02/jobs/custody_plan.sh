# Read-only: classify FM02 scratch files for the custody archive (unique metadata/items/receipts/outcomes/logs/src provenance)
# vs duplicates of Drive packages (trace rows/decls/sources parquet, chunk copies) vs re-downloadable upstream payloads.
set -euo pipefail
O=$R/work/storage-audit; cd $R
find work src models logs -type f -printf '%s\t%p\n' > $O/all_files.tsv
$PY - $O/all_files.tsv $O/custody_list.txt <<'PY'
import sys, re, collections
C = collections.Counter(); B = collections.Counter(); keep = []
for l in open(sys.argv[1]):
    s, p = l.rstrip('\n').split('\t', 1); s = int(s)
    if re.search(r'/(rows|decls|sources)-[^/]*\.parquet$', p) or '/sealed/' in p: k = 'dup_trace_parquet'
    elif re.search(r'/chunks(-[^/]*)?/', p): k = 'dup_chunks'
    elif p.startswith('models/'): k = 'model_redownloadable'
    elif p.startswith('src/') and not re.search(r'(SHA256SUMS|README\.md|SOURCE|LICENSE|NOTICE)$', p) and not p.startswith(('src/left-to-solve', 'src/formal-conjectures', 'src/panels', 'src/repl-gate')): k = 'src_payload_redownloadable'
    elif p.startswith('work/nemotron/map-') and p.endswith('.jsonl'): k = 'nemotron_map_rederivable'
    else: k = 'custody'; keep.append(p)
    C[k] += 1; B[k] += s
for k in sorted(B): print(f'{k:28s} {B[k]/1e9:8.2f} GB {C[k]:7d} files')
open(sys.argv[2], 'w').write('\n'.join(keep) + '\n')
big = sorted(((int(l.split('\t')[0]), l.split('\t')[1].strip()) for l in open(sys.argv[1])), reverse=True)
ks = set(keep); print('largest custody files:'); [print(f'  {s/1e9:6.2f} GB {p}') for s, p in big if p in ks][:0]
n = 0
for s, p in big:
    if p in ks and n < 15: print(f'  {s/1e9:6.2f} GB {p}'); n += 1
PY
