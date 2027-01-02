#!/bin/bash
# v0.7 schema v1.0 production, one corpus (run.sbatch, ARGS="STAGE NAME"). All unpacking in $TMPDIR; outputs in $R/work/v07/NAME.
#   prep: fetch the v0.6.1 package tables from Drive, build items;   lin: linearize TRACE_DIR (default $W/trace)
#   final: compare + stratified driver-v2 sample + package + Drive upload/check (handoff/fm02-NAME-v07)
set -euo pipefail
module load eth_proxy
STAGE=$1; NAME=$2; W=$R/work/v07/$NAME; mkdir -p $W
D=gdrive:proto-lean-corpus/formalmath-02/handoff; P=$TMPDIR/pk
fetch() { mkdir -p $P/$1; rclone copy $D/$1/ $P/$1/ --include sources.parquet --include decls.parquet --include statements.parquet \
          --include LICENSE --include NOTICE --include LICENSE_SOURCE.txt; }
fetchr() { fetch $1; rclone copy $D/$1/ $P/$1/ --include 'rows-*.parquet' --include migration_receipt.jsonl --include NOTICE; }
case $STAGE in
prep)
  case $NAME in
  lts) fetch fm02-left-to-solve-v1; S="lts|$P/fm02-left-to-solve-v1/sources.parquet|$P/fm02-left-to-solve-v1/decls.parquet|$P/fm02-left-to-solve-v1/statements.parquet|Apache-2.0|eligible=/cluster/scratch/spongnakintr/lvr-v061/data/left_to_solve/screened-02/train-000.parquet" ;;
  numina) fetch fm02-numina-v1; fetch fm02-numina-rescue-v3; A=$P/fm02-numina-v1; B=$P/fm02-numina-rescue-v3
    S="numina|$A/sources.parquet,$B/sources.parquet|$A/decls.parquet,$B/decls.parquet|$A/statements.parquet,$B/statements.parquet|Apache-2.0|all" ;;
  workbook) fetch fm02-workbook-v1; A=$P/fm02-workbook-v1
    S="workbook|$A/sources.parquet|$A/decls.parquet|$A/statements.parquet|bysource=goedel-lean-workbook-proofs:MIT;internlm-lean-workbook:Apache-2.0|all" ;;
  nemotron) fetch fm02-nemotron-cc-by-v1; fetch fm02-nemotron-cc-by-rescue-v3; A=$P/fm02-nemotron-cc-by-v1; B=$P/fm02-nemotron-cc-by-rescue-v3
    for q in fm02-nemotron-cc-by_sa-v1 fm02-nemotron-cc-by_sa-rescue-v3; do mkdir -p $P/$q; rclone copy $D/$q/ $P/$q/ --include sources.parquet; done
    S="nemotron|$A/sources.parquet,$B/sources.parquet|$A/decls.parquet,$B/decls.parquet|$A/statements.parquet,$B/statements.parquet|cc-by-4.0|all+disjoint=$P/fm02-nemotron-cc-by_sa-v1/sources.parquet,$P/fm02-nemotron-cc-by_sa-rescue-v3/sources.parquet" ;;
  stp) fetchr fm02-stp-v2; A=$P/fm02-stp-v2     # per-proof licence from the original lane items (custody archive), cross-checked against rows
    S="stp|$A/sources.parquet|$A/decls.parquet|$A/statements.parquet|map=$W/lane_licence.jsonl|all+rowsmeta=$A/rows-*.parquet+allow=MIT^MIT; statement Apache-2.0 (Lean Workbook)" ;;
  lwm) fetchr fm02-lwm-v1; A=$P/fm02-lwm-v1     # per-proof statement licence (MIT Goedel-Pset-v1 vs Apache-2.0 EPFL solved set): lane map + rows cross-check
    S="lwm|$A/sources.parquet|$A/decls.parquet|$A/statements.parquet|map=$W/lane_licence.jsonl|all+rowsmeta=$A/rows-*.parquet+allow=Apache-2.0 (dataset); statement Apache-2.0 (EPFL solved set)^Apache-2.0 (dataset); statement MIT (Goedel-Pset-v1)" ;;
  goedel-v2) fetchr fm02-goedel-v2-v2; fetchr fm02-goedel-v2-rescue-v3; A=$P/fm02-goedel-v2-v2; B=$P/fm02-goedel-v2-rescue-v3
    for q in fm02-nemotron-cc-by_sa-v1 fm02-nemotron-cc-by_sa-rescue-v3; do mkdir -p $P/$q; rclone copy $D/$q/ $P/$q/ --include sources.parquet; done
    S="goedel-v2|$A/sources.parquet,$B/sources.parquet|$A/decls.parquet,$B/decls.parquet|$A/statements.parquet,$B/statements.parquet|rows|all+rowsmeta=$P/fm02-goedel-v2-*/rows-*.parquet+allow=Apache-2.0+receipts=$A/migration_receipt.jsonl,$B/migration_receipt.jsonl+disjoint=$P/fm02-nemotron-cc-by_sa-v1/sources.parquet,$P/fm02-nemotron-cc-by_sa-rescue-v3/sources.parquet" ;;
  esac
  $PY $F/py/v07.py prep $W/items.jsonl.tmp "$S"; mv $W/items.jsonl.tmp $W/items.jsonl
  mkdir -p $W/legal; cp $P/*/LICENSE $P/*/NOTICE $P/*/LICENSE_SOURCE.txt $W/legal/ 2>/dev/null || true
  cp $R/work/v07-pilot/env.json $W/env.json ;;
lin)
  $PY $F/py/v07_pilot.py linearize $W/items.jsonl ${TRACE_DIR:-$W/trace} $W/lin ;;
final)
  export FM02_TRACER_SHA256=$(cut -d' ' -f1 $R/bin/fm02trace-v07.sha256) FM02_RUN_ID=$NAME-$(date +%Y%m%dT%H%M) \
         FM02_TRACER_REV=$(git -C ~/lvr-formalmath-02 rev-parse --short HEAD)
  rm -rf $W/out; mkdir -p $W/out
  $PY $F/py/v07.py compare $W/lin ${REPLAY_DIR:-$W/replay} $W/env.json $W/out
  $PY $F/py/v07.py sample $W/lin $W/out $W/env.json ${PER_STRATUM:-60}
  cp $W/lin/lin_stats.json $W/out/
  EX="$W/out/lin_stats.json=lin_stats.json $W/env.json=env.json"; for f in $W/legal/*; do [ -e "$f" ] && EX="$EX $f"; done
  PK=$W/pkg/fm02-$NAME-${PKG_VER:-v07}; rm -rf $PK
  $PY $F/py/v07.py package $W/out $PK $NAME "${LICENCE:-see manifest sources}" $EX
  rclone copy $PK/ $D/fm02-$NAME-${PKG_VER:-v07}/; ck=$TMPDIR/ck.txt; rc=0
  rclone check $PK/ $D/fm02-$NAME-${PKG_VER:-v07}/ > $ck 2>&1 || rc=$?; cat $ck
  [ $rc -eq 0 ] && grep -q ": 0 differences found" $ck || { echo "DRIVE CHECK FAILED"; exit 1; }
  (cd $PK && cat SHA256SUMS && sha256sum manifest.json SHA256SUMS) ;;
esac
