#!/bin/bash
R=/cluster/scratch/spongnakintr/lvr-formalmath-02
export PATH=$R/toolchain/lean-4.37.0-rc2/bin:$PATH
cd $R/ws/mathlib
export LEAN_PATH=$(lake env printenv LEAN_PATH)
echo "LEAN_PATH entries: $(echo $LEAN_PATH | tr ':' '\n' | wc -l)"
head -3 $R/work/wb/items.jsonl > $TMPDIR/in.jsonl
T=$R/ws/tracer/.lake/build/bin/fm02trace
( timeout 240 /usr/bin/time -v $T items Mathlib $TMPDIR/in.jsonl $TMPDIR/out.jsonl 2>&1 | egrep 'Elapsed|Maximum res|Exit' ) &
sleep 30; p=$(pgrep -f "fm02trace items" | head -1); echo "after 30s: $(grep VmRSS /proc/$p/status) threads $(grep Threads /proc/$p/status) fds $(ls /proc/$p/fd | wc -l) wchan $(cat /proc/$p/wchan)"
wait
wc -l $TMPDIR/out.jsonl; head -c 1500 $TMPDIR/out.jsonl
echo; echo '--- lean direct'
printf 'import Mathlib\nexample : (2:ℕ)+2=4 := by norm_num\n' > $TMPDIR/t.lean
timeout 200 /usr/bin/time -v lean $TMPDIR/t.lean 2>&1 | egrep 'Elapsed|Maximum res|error'
