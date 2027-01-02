"""Wave B diagnostics (aggregate + a few snippets of public upstream code): decl_kind histogram, flat-file parse failures."""
import json, sys, collections, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v07_pilot import read_jsonl_zst
W = sys.argv[1]
K = collections.Counter(); ex = {}
for l in read_jsonl_zst(f'{W}/trace/raw-0.jsonl.zst'):
    r = json.loads(l)
    for c in r.get('cmds') or []:
        if c and c.get('decl_name'):
            K[(c.get('decl_kind'), bool(c.get('val_span')))] += 1
            ex.setdefault(c.get('decl_kind'), (r['id'], c['decl_name']))
print('decl_kind histogram:'); [print(' ', v, k, ex[k[0]]) for k, v in K.most_common()]
flats = {json.loads(l)['id']: json.loads(l)['code'] for l in open(f'{W}/lin/flat_items.jsonl')}
for l in read_jsonl_zst(f'{W}/replay/raw-0.jsonl.zst'):
    r = json.loads(l)
    if r['ok'] or not r.get('errors'):
        continue
    ln = r['errors'][0]['line']; code = flats[r['id']].split('\n')
    print('=' * 20, r['id'], r['errors'][0]['msg'][:100]); print('\n'.join(f'{i+1:5d}| {code[i]}' for i in range(max(0, ln - 8), min(len(code), ln + 2))))
    if sum(1 for _ in [0]) and len(sys.argv) > 2: break
