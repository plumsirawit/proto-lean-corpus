#!/bin/bash
# FC port-feasibility probe (v0.7 survey). Runs under run.sbatch (R, PY, F set). All unpacking in $TMPDIR.
# Source: $R/src/formal-conjectures if present, else the custody archive (src/ archived 1 Jan 2027).
set -euo pipefail
N=${N:-300}
E=$TMPDIR/env; mkdir -p $E; (cd $E && zstd -dc -T4 $R/env-437.tar.zst | tar xf -)
FC=$TMPDIR/fc; mkdir -p $FC
if [ -d $R/src/formal-conjectures/FormalConjecturesForMathlib ]; then
  cp -a $R/src/formal-conjectures/. $FC/
else
  zstd -dc -T4 $R/fm02-custody-20270101.tar.zst | tar -C $TMPDIR -xf - --wildcards 'src/formal-conjectures/*'
  cp -a $TMPDIR/src/formal-conjectures/. $FC/; rm -rf $TMPDIR/src
fi
export LEAN=$E/toolchain/lean-4.37.0-rc2/bin/lean
export FM02_LEAN_PATH=$(sed "s|\([^:]*\)|$E/\1|g" $R/env-437.leanpath)
O=$TMPDIR/fcout; mkdir -p $O
$PY $F/py/fc_port_test.py $FC $O ${SLURM_CPUS_PER_TASK:-8} $N
D=$R/work/fc-port${FC_SOFT:+-soft}${FC_PATCH:+-patch}; mkdir -p $D; cp $O/results.tsv $O/summary.json $D/
