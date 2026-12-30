"""Split ITEMS.jsonl into OUTDIR/chunk-NNNNN.jsonl by line index modulo N (same mapping as trace_chunk.py).
Optionally skip the indices already covered by an earlier modulo-NT0 pilot: SKIP_NT0, SKIP_TASKS (comma list).
usage: split_items.py ITEMS.jsonl OUTDIR N [NT0 TASKS]"""
import sys, os
inp, out, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
nt0 = int(sys.argv[4]) if len(sys.argv) > 4 else 0
skip = {int(x) for x in sys.argv[5].split(',')} if len(sys.argv) > 5 else set()
os.makedirs(out, exist_ok=True)
fs = [open(f'{out}/chunk-{k:05d}.jsonl', 'w') for k in range(n)]
j = 0
for i, l in enumerate(open(inp)):
    if nt0 and i % nt0 in skip:
        continue
    fs[j % n].write(l); j += 1
for f in fs: f.close()
print('items', j, 'chunks', n)
