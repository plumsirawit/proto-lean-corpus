#!/bin/bash
R=/cluster/scratch/spongnakintr/lvr-formalmath-02
export PATH=$R/toolchain/lean-4.37.0-rc2/bin:$PATH
cd $R/ws/mathlib
export LEAN_PATH=$(lake env printenv LEAN_PATH)
which strace
nproc
for m in Init Batteries Mathlib.Logic.Basic Mathlib; do
  printf "import $m\n#eval 1\n" > $TMPDIR/t.lean
  s=$(date +%s.%N); timeout 150 lean $TMPDIR/t.lean > $TMPDIR/o.txt 2>&1; rc=$?; e=$(date +%s.%N)
  echo "$m rc=$rc $(echo "$e - $s" | bc) s $(head -c 200 $TMPDIR/o.txt)"
done
ls -la $R/ws/mathlib/.lake/build/lib/lean/Mathlib.olean
