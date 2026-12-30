#!/bin/bash
#SBATCH -A ls_math
#SBATCH -J fm02-setup
#SBATCH -n 1
#SBATCH --cpus-per-task=8
#SBATCH --mem-per-cpu=4G
#SBATCH --time=03:00:00
#SBATCH --tmp=20G
#SBATCH -o /cluster/scratch/spongnakintr/lvr-formalmath-02/logs/%x-%j.out
set -euo pipefail
module load eth_proxy
R=/cluster/scratch/spongnakintr/lvr-formalmath-02
TC=$R/toolchain/lean-4.37.0-rc2
if [ ! -x $TC/bin/lean ]; then
  cd $R/toolchain
  curl -sSL -o lean.tar.zst https://github.com/leanprover/lean4/releases/download/v4.37.0-rc2/lean-4.37.0-rc2-linux.tar.zst
  echo "21f6c1950765a2fcfd34d9925904fe0032f85ca0601df147037b38b3fe0a1ce6  lean.tar.zst" | sha256sum -c
  tar --zstd -xf lean.tar.zst && mv lean-4.37.0-rc2-linux lean-4.37.0-rc2 && rm lean.tar.zst
fi
export PATH=$TC/bin:$PATH
lean --version
W=$R/ws/mathlib
if [ ! -d $W/.git ]; then
  git clone -q https://github.com/leanprover-community/mathlib4.git $W
fi
cd $W && git checkout -q 0c200c9b54fe785fbaeea52be8f47c60245788bc && git rev-parse HEAD
cat lean-toolchain
lake exe cache get
lake build Mathlib 2>&1 | tail -3
# Archive and Counterexamples oleans (needed for source 5c)
lake build Archive Counterexamples 2>&1 | tail -3 || true
echo '#eval Lean.versionString' > /tmp/t.lean
time lake env lean /tmp/t.lean
printf 'import Mathlib\nexample : (2:ℕ)+2=4 := by norm_num\n' > /tmp/t2.lean
/usr/bin/time -v lake env lean /tmp/t2.lean 2>&1 | egrep 'Elapsed|Maximum resident'
du -sh $W/.lake
