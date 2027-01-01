#!/bin/bash
# v0.7 pilot stage 1 (run.sbatch): build fm02trace-v07 in $TMPDIR, environment digests, pilot items. All unpacking in $TMPDIR.
set -euo pipefail
module load eth_proxy
O=$R/work/v07-pilot; mkdir -p $O
E=$TMPDIR/env; mkdir -p $E; (cd $E && zstd -dc -T4 $R/env-437.tar.zst | tar xf -)
export PATH=$E/toolchain/lean-4.37.0-rc2/bin:$PATH
TB=$TMPDIR/tb; mkdir -p $TB; cp $F/tracer/{Fm02Trace.lean,lakefile.toml,lean-toolchain} $TB/
(cd $TB && lake build 2>&1 | tail -5)
cp $TB/.lake/build/bin/fm02trace $R/bin/fm02trace-v07; (cd $R/bin && sha256sum fm02trace-v07 > fm02trace-v07.sha256; cat fm02trace-v07.sha256)
$PY $F/py/v07_pilot.py envinv $E $R/env-437.leanpath $E/toolchain/lean-4.37.0-rc2/bin/lean $O/env.json
D=gdrive:proto-lean-corpus/formalmath-02/handoff; P=$TMPDIR/pk; mkdir -p $P/g $P/l
rclone copy $D/fm02-goedel-v2-rescue-v3/ $P/g/ --include sources.parquet --include decls.parquet
rclone copy $D/fm02-left-to-solve-v1/ $P/l/ --include sources.parquet --include decls.parquet
# rights-eligible LTS subset: proof ids from Apex's screened-02 (read-only)
$PY $F/py/v07_pilot.py prep $P/g/sources.parquet $P/l/sources.parquet $P/l/decls.parquet $P/g/decls.parquet \
  /cluster/scratch/spongnakintr/lvr-v061/data/left_to_solve/screened-02/train-000.parquet ${N_GOEDEL:-2000} $O/items.jsonl
