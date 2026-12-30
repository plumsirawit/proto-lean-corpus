#!/bin/bash
#SBATCH -A ls_math
#SBATCH -J fm02-mkenv
#SBATCH -n 1
#SBATCH --cpus-per-task=8
#SBATCH --mem-per-cpu=2G
#SBATCH --time=01:00:00
#SBATCH -o /cluster/scratch/spongnakintr/lvr-formalmath-02/logs/%x-%j.out
set -euo pipefail
R=/cluster/scratch/spongnakintr/lvr-formalmath-02
cd $R
L=(toolchain/lean-4.37.0-rc2 ws/tracer/.lake/build/bin ws/mathlib/.lake/build/lib/lean)
for p in ws/mathlib/.lake/packages/*/.lake/build/lib/lean; do L+=($p); done
printf '%s\n' "${L[@]}"
time tar --exclude='*.ilean' --exclude='*.hash' --exclude='*.trace' --exclude='*.log.json' -cf - "${L[@]}" | zstd -T8 -3 -q -o $R/env-437.tar.zst.tmp
mv $R/env-437.tar.zst.tmp $R/env-437.tar.zst
ls -la $R/env-437.tar.zst; sha256sum $R/env-437.tar.zst > $R/env-437.tar.zst.sha256; cat $R/env-437.tar.zst.sha256
# record the LEAN_PATH order relative to $R
export PATH=$R/toolchain/lean-4.37.0-rc2/bin:$PATH
(cd ws/mathlib && lake env printenv LEAN_PATH) | sed "s|$R/||g" > $R/env-437.leanpath
cat $R/env-437.leanpath
# time a local import
mkdir -p $TMPDIR/env && cd $TMPDIR/env && time (zstd -dc $R/env-437.tar.zst | tar xf -)
export PATH=$TMPDIR/env/toolchain/lean-4.37.0-rc2/bin:$PATH
export LEAN_PATH=$(sed "s|\([^:]*\)|$TMPDIR/env/\1|g" $R/env-437.leanpath)
printf 'import Mathlib\nexample : (2:ℕ)+2=4 := by norm_num\n' > $TMPDIR/t.lean
/usr/bin/time -v lean $TMPDIR/t.lean 2>&1 | egrep 'Elapsed|Maximum res|error'
du -sh $TMPDIR/env
