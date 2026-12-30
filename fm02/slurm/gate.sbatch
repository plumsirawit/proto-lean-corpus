#!/bin/bash
#SBATCH -A ls_math
#SBATCH -J fm02-gate
#SBATCH -n 1
#SBATCH --cpus-per-task=4
#SBATCH --mem-per-cpu=6G
#SBATCH --time=02:00:00
#SBATCH --tmp=30G
#SBATCH -o /cluster/scratch/spongnakintr/lvr-formalmath-02/logs/%x-%j.out
set -euo pipefail
R=/cluster/scratch/spongnakintr/lvr-formalmath-02; G=$R/src/repl-gate
E=$TMPDIR/env; mkdir -p $E; (cd $E && zstd -dc -T4 $R/env-437.tar.zst | tar xf -); cp $R/ws/tracer/.lake/build/bin/fm02trace $E/ws/tracer/.lake/build/bin/fm02trace
export PATH=$E/toolchain/lean-4.37.0-rc2/bin:$PATH
LP=$(sed "s|\([^:]*\)|$E/\1|g" $R/env-437.leanpath)
P=$TMPDIR/repl1
python3 -O -c 1 >/dev/null
cd $G && python3 prepare_repl.py 1 $G/repl $P
cd $P
ORDER=$(python3 - <<'PY'
import re,glob
mods={f[:-5].replace('/','.'):f for f in glob.glob('REPL/**/*.lean',recursive=True)}
deps={m:[x for x in re.findall(r'(?m)^import\s+(\S+)',open(f).read()) if x in mods] for m,f in mods.items()}
out=[];seen=set()
def v(m):
  if m in seen: return
  seen.add(m); [v(d) for d in deps[m]]; out.append(m)
[v(m) for m in sorted(mods)]
print(' '.join(m for m in out if m!='REPL.Main'))
PY
)
for m in $ORDER; do f=${m//.//}; LEAN_PATH=$P:$LP lean -j1 -o $f.olean $f.lean; done
echo built $ORDER
W=$TMPDIR/gate; mkdir -p $W
$R/venv/bin/python -I - $R/work/smoke/out/sources-0.parquet $W <<'PY'
import sys, pyarrow.parquet as pq
for i, r in enumerate(pq.read_table(sys.argv[1]).to_pylist()[:60]):
    open(f'{sys.argv[2]}/f{i:03d}.lean', 'w').write(r['code'])
PY
for f in $W/*.lean; do
  b=${f%.lean}
  printf '{"path":"%s","allTactics":true}\n\n' $f | (cd $E/ws && LEAN_PATH=$P:$LP timeout 300 lean -j1 --run $P/REPL/Main.lean) > $b.repl.json 2> $b.repl.err || true
  (cd $E/ws && LEAN_PATH=$LP timeout 300 $E/ws/tracer/.lake/build/bin/fm02trace file $f $b.mine.json) 2> $b.mine.err || true
done
$R/venv/bin/python -I ~/lvr-formalmath-02/fm02/py/gate_compare.py $W $G | tee $R/work/smoke/gate-v3.json
