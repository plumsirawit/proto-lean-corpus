#!/bin/bash
# Wave B v0.7 run (run.sbatch, ~6 cores): trace (fm02trace file mode, backported library build on LEAN_PATH) -> linearize
# -> cold replay -> compare + stratified driver-v2 sample + package + Drive upload/check (handoff/fm02-waveb-pfr-apap-v07).
set -euo pipefail
module load eth_proxy
WB=$R/work/wave-b; W=$R/work/v07/waveb; mkdir -p $W; NW=${SLURM_CPUS_PER_TASK:-6}
sha256sum -c $WB/build.tar.zst.sha256
if [ "${FINAL_ONLY:-0}" != 1 ]; then
E=$TMPDIR/env; mkdir -p $E $TMPDIR/wbbuild; (cd $E && zstd -dc -T4 $R/env-437.tar.zst | tar xf -)
zstd -dc $WB/build.tar.zst | tar -C $TMPDIR/wbbuild -xf -
cp $R/bin/fm02trace-v07 $TMPDIR/fm02trace; export FM02_TRACER=$TMPDIR/fm02trace
export FM02_LEAN_PATH=$TMPDIR/wbbuild:$(sed "s|\([^:]*\)|$E/\1|g" $R/env-437.leanpath) FM02_TRACE_MODE=file FM02_STEPS_ALWAYS=1
export PATH=$E/toolchain/lean-4.37.0-rc2/bin:$PATH
cp $WB/items.jsonl $W/items.jsonl; cp $R/work/v07-pilot/env.json $W/env.json
if [ "${SKIP_TRACE:-0}" != 1 ]; then rm -rf $W/trace; $PY $F/py/wb_trace.py $W/items.jsonl $W/trace $NW 0; fi
rm -rf $W/lin; $PY $F/py/v07_pilot.py linearize $W/items.jsonl $W/trace $W/lin
rm -rf $W/replay; $PY $F/py/wb_trace.py $W/lin/flat_items.jsonl $W/replay $NW 0
fi   # FINAL_ONLY=1: compare / sample / package on the existing lin + replay (1 core)
export FM02_TRACER_SHA256=$(cut -d' ' -f1 $R/bin/fm02trace-v07.sha256) FM02_RUN_ID=waveb-$(date +%Y%m%dT%H%M) \
       FM02_TRACER_REV=$(git -C ~/lvr-formalmath-02 rev-parse --short HEAD)
rm -rf $W/out; mkdir -p $W/out
$PY $F/py/v07.py compare $W/lin $W/replay $W/env.json $W/out > $W/out/compare.log; tail -c 2500 $W/out/compare.log
$PY $F/py/v07.py sample $W/lin $W/out $W/env.json ${PER_STRATUM:-60}
[ "${NO_PACKAGE:-0}" = 1 ] && exit 0
cp $W/lin/lin_stats.json $W/out/
EX="$W/out/lin_stats.json=lin_stats.json $W/env.json=env.json $WB/receipts.jsonl=migration_receipts.jsonl"
for f in $WB/legal/*; do EX="$EX $f"; done
for r in AddCombi apap pfr; do for p in $WB/patches/$r/*.patch; do EX="$EX $p=patches/$r-$(basename $p)"; done; done
PK=$W/pkg/fm02-waveb-pfr-apap-v07; rm -rf $PK; mkdir -p $PK/patches
$PY $F/py/v07.py package $W/out $PK waveb-pfr-apap Apache-2.0 $EX
D=gdrive:proto-lean-corpus/formalmath-02/handoff/fm02-waveb-pfr-apap-v07
rclone copy $PK/ $D/; ck=$TMPDIR/ck.txt; rc=0; rclone check $PK/ $D/ > $ck 2>&1 || rc=$?; cat $ck
[ $rc -eq 0 ] && grep -q ": 0 differences found" $ck || { echo "DRIVE CHECK FAILED"; exit 1; }
(cd $PK && cat SHA256SUMS && sha256sum SHA256SUMS)
