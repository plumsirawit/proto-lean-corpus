"""Verify rename candidates in the pinned 4.37 environment. Candidates: {old: [target, ...]}; keeps the first target that
exists, only when the old name no longer exists. Merged with an existing verified table (whose keys are skipped).

usage: renames_verify.py gen CAND.json BASE_VERIFIED.json CHECK.lean      (writes the #check file, prints pairs count)
       renames_verify.py read CAND.json BASE_VERIFIED.json CHECK.lean LEAN_JSON_OUT OUT_VERIFIED.json OUT_NEW.json"""
import sys, json
cmd, cand, base = sys.argv[1], json.load(open(sys.argv[2])), json.load(open(sys.argv[3]))
pairs = [(o, t) for o, ts in cand.items() if o not in base for t in ts]
olds = sorted({o for o, _ in pairs})
CHK = sys.argv[4]
if cmd == 'gen':
    L = ['import Mathlib', 'set_option autoImplicit false'] + [f'#check @{t}' for _, t in pairs] + [f'#check @{o}' for o in olds]
    open(CHK, 'w').write('\n'.join(L) + '\n'); print('pairs', len(pairs), 'olds', len(olds)); sys.exit()
err = set()
for l in open(sys.argv[5]):
    try: m = json.loads(l)
    except ValueError: continue
    if m.get('severity') == 'error': err.add(m['pos']['line'])
tgt_ok = {i for i in range(len(pairs)) if (3 + i) not in err}
old_gone = {o for j, o in enumerate(olds) if (3 + len(pairs) + j) in err}
new = {}
for i, (o, t) in enumerate(pairs):
    if o in new or o not in old_gone: continue
    if i in tgt_ok: new[o] = t
for o in olds:
    if o not in new: print('drop', o, 'old_gone' if o in old_gone else 'old_exists', cand[o])
out = dict(base); out.update(new)
json.dump(out, open(sys.argv[6], 'w'), ensure_ascii=False, indent=0); json.dump(new, open(sys.argv[7], 'w'), ensure_ascii=False, indent=0)
print('verified_new', len(new), 'of', len(olds), 'total', len(out))
