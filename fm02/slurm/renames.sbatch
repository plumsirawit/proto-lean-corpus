#!/bin/bash
#SBATCH -A ls_math
#SBATCH -J fm02-ren
#SBATCH -n 1
#SBATCH --cpus-per-task=2
#SBATCH --mem-per-cpu=6G
#SBATCH --time=00:30:00
#SBATCH --tmp=30G
#SBATCH -o /cluster/scratch/spongnakintr/lvr-formalmath-02/logs/%x-%j.out
set -euo pipefail
R=/cluster/scratch/spongnakintr/lvr-formalmath-02
E=$TMPDIR/env; mkdir -p $E; (cd $E && zstd -dc $R/env-437.tar.zst | tar xf -)
export PATH=$E/toolchain/lean-4.37.0-rc2/bin:$PATH
export LEAN_PATH=$(sed "s|\([^:]*\)|$E/\1|g" $R/env-437.leanpath)
D=~/lvr-formalmath-02/fm02/data
lean --json $D/renames_check.lean > $TMPDIR/out.json 2>&1 || true
$R/venv/bin/python -I - $D/renames_check.lean $TMPDIR/out.json $D/renames_candidates.json $D/renames_verified.json <<'PY'
import sys, json
src = open(sys.argv[1]).read().split('\n'); errl = set()
for l in open(sys.argv[2]):
    try: m = json.loads(l)
    except ValueError: continue
    if m.get('severity') == 'error': errl.add(m['pos']['line'])
cand = json.load(open(sys.argv[3])); keys = list(cand)
n = len(keys); base = 3   # line numbers: 1 import, 2 set_option, then targets, then old names
ok = {}
for i, k in enumerate(keys):
    tgt_ok = (base + i) not in errl
    old_gone = (base + n + i) in errl
    if tgt_ok and old_gone: ok[k] = cand[k]
    else: print('drop', k, '->', cand[k], 'target_ok' if tgt_ok else 'target_missing', 'old_gone' if old_gone else 'old_exists')
json.dump(ok, open(sys.argv[4], 'w'), ensure_ascii=False, indent=0)
print('verified', len(ok), 'of', n)
PY
