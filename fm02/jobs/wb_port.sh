#!/bin/bash
# Wave B 4.37 backport (run.sbatch). Sources cloned at the pinned revisions into $TMPDIR; patches (private) from
# $R/work/wave-b/patches/<repo>/*.patch are applied with `git apply`; then the probe compiles everything on 4.37/0c200c9b.
#   STAGE=errors : compile, dump full diagnostics of failing modules to $R/work/wave-b/errors/ (iteration loop)
#   STAGE=items  : additionally write the constructed items (upstream or migrated) + patch receipts for tracing
set -euo pipefail
module load eth_proxy
O=$R/work/wave-b; S=$TMPDIR/src; mkdir -p $S
clone() { git clone -q --filter=blob:none "$1" $S/$2 && git -C $S/$2 checkout -q "$3"; }
clone https://github.com/teorth/pfr pfr 8435cbc9043f
clone https://github.com/YaelDillies/APAP apap 245576cc
clone https://github.com/leanprover-community/add-combi.git AddCombi 2c5566ec511fe222049b031366503688df58ac4d
for r in AddCombi apap pfr; do for p in $O/patches/$r/*.patch; do [ -e "$p" ] || continue; git -C $S/$r apply --whitespace=nowarn "$p" && echo "applied $r/$(basename $p)"; done; done
E=$TMPDIR/env; mkdir -p $E; (cd $E && zstd -dc -T4 $R/env-437.tar.zst | tar xf -)
export LEAN=$E/toolchain/lean-4.37.0-rc2/bin/lean FM02_LEAN_PATH=$(sed "s|\([^:]*\)|$E/\1|g" $R/env-437.leanpath)
rm -rf $O/errors; mkdir -p $O/errors; export PROBE_ERRDIR=$O/errors
$PY $F/py/port_probe.py $TMPDIR/bp ${SLURM_CPUS_PER_TASK:-6} 'Palomar' AddCombi=$S/AddCombi/:AddCombi apap=$S/apap/:APAP pfr=$S/pfr/:PFR > $TMPDIR/bp.log 2>&1 || echo "probe rc=$?"
cp $TMPDIR/bp/results.tsv $TMPDIR/bp/summary.json $O/errors/
awk -F'\t' '{print $1, $3}' $O/errors/results.tsv | sort | uniq -c
if [ "${STAGE:-errors}" = items ]; then
  $PY $F/py/wb_items.py $S $O/patches $O/errors/results.tsv $O/items.jsonl $O/receipts.jsonl
  tar -C $TMPDIR/bp/build -cf - . | zstd -q -T4 > $O/build.tar.zst; sha256sum $O/build.tar.zst | tee $O/build.tar.zst.sha256
  for r in AddCombi apap pfr; do echo "$r lakefile options:"; grep -h -A8 -i "leanOptions\|moreServerArgs\|weak\." $S/$r/lakefile.* 2>/dev/null | head -12; done
  mkdir -p $O/legal; for r in AddCombi apap pfr; do for f in LICENSE NOTICE; do [ -e $S/$r/$f ] && cp $S/$r/$f $O/legal/$f-$r; done; done; ls $O/legal
fi
