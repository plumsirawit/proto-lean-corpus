import sys, json, pyarrow.parquet as pq, collections, re
t = pq.read_table(sys.argv[1])
print(t.schema); print('rows', t.num_rows)
rows = t.slice(0, 2000).to_pylist()
C = collections.Counter()
for r in rows:
    for m in r.get('messages') or []:
        C[m['role']] += 1
print(C)
r = rows[0]
for m in r['messages']:
    c = m['content']; print('---', m['role'], len(c)); print(c[:1500]); print(' ... ', c[-2500:])
nblocks = collections.Counter()
for r in rows:
    a = [m['content'] for m in r['messages'] if m['role'] == 'assistant']
    nblocks[len(re.findall(r'```lean4?\n', a[-1] if a else ''))] += 1
print('lean blocks in last assistant msg', nblocks)
print({k: collections.Counter(str(r.get(k))[:40] for r in rows).most_common(5) for k in t.schema.names if k != 'messages'})
