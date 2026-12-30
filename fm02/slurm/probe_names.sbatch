#!/bin/bash
#SBATCH -A ls_math
#SBATCH -J fm02-probe
#SBATCH -n 1
#SBATCH --cpus-per-task=2
#SBATCH --mem-per-cpu=6G
#SBATCH --time=00:20:00
#SBATCH --tmp=30G
#SBATCH -o /cluster/scratch/spongnakintr/lvr-formalmath-02/logs/%x-%j.out
# usage: sbatch --export=ALL,NAMES=file probe_names.sbatch   -> prints "EXISTS name" / "MISSING name" and each signature
set -euo pipefail
R=/cluster/scratch/spongnakintr/lvr-formalmath-02
E=$TMPDIR/env; mkdir -p $E; (cd $E && zstd -dc -T2 $R/env-437.tar.zst | tar xf -)
export PATH=$E/toolchain/lean-4.37.0-rc2/bin:$PATH
export LEAN_PATH=$(sed "s|\([^:]*\)|$E/\1|g" $R/env-437.leanpath)
F=$TMPDIR/probe.lean; { echo "import Mathlib"; echo "set_option pp.unicode.fun true"; sed 's/^/#check @/' $NAMES; } > $F
lean --json $F > $TMPDIR/out.json 2>&1 || true
$R/venv/bin/python -I - $NAMES $TMPDIR/out.json <<'PY'
import sys, json
names = [l.strip() for l in open(sys.argv[1]) if l.strip()]
msgs = {}
for l in open(sys.argv[2]):
    try: m = json.loads(l)
    except ValueError: continue
    msgs.setdefault(m['pos']['line'], []).append(m)
for i, n in enumerate(names):
    ms = msgs.get(3 + i, [])
    if any(m.get('severity') == 'error' for m in ms): print('MISSING', n)
    else: print('EXISTS', n, '::', ' '.join((ms[0]['data'] if ms else '').split())[:300])
PY
