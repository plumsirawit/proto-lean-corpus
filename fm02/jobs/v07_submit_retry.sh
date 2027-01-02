#!/bin/bash
# login node (sbatch only): ids -> retry replay (FM02_STALL=1800) -> merge -> final (REPLAY_DIR=replay-merged, PKG_VER)
# usage: v07_submit_retry.sh NAME NT CONC CPUS PKG_VER [LICENCE]
set -euo pipefail
NAME=$1; NT=$2; K=$3; C=$4; PV=$5; LIC=${6:-}
R=/cluster/scratch/spongnakintr/lvr-formalmath-02; W=$R/work/v07/$NAME; F=~/lvr-formalmath-02/fm02; L=$R/logs; S="sbatch --parsable -A ls_math"
I=$($S -J v07-$NAME-rids ${DEP:+-d $DEP} -c 1 --mem-per-cpu=16G -t 00:40:00 -o $L/%x-%j.out --export=ALL,SCRIPT=$F/jobs/v07_retry.sh,ARGS="ids $NAME" $F/slurm/run.sbatch)
P=$($S -J v07-$NAME-retry -d afterok:$I --array=0-$((NT-1))%$K -c $C --mem-per-cpu=12G -t 06:00:00 \
     --export=ALL,ITEMS=$W/retry_items.jsonl,OUTDIR=$W/replay-retry,NT=$NT,W=$C,TRACER_BIN=$R/bin/fm02trace-v07,FM02_STEPS_ALWAYS=1,FM02_RAW_ONLY=1,FM02_STALL=1800 $F/slurm/trace.sbatch)
M=$($S -J v07-$NAME-merge -d afterok:$P -c 1 --mem-per-cpu=16G -t 00:40:00 -o $L/%x-%j.out --export=ALL,SCRIPT=$F/jobs/v07_retry.sh,ARGS="merge $NAME" $F/slurm/run.sbatch)
Fi=$($S -J v07-$NAME-final -d afterok:$M -c 1 --mem-per-cpu=${FINAL_MEM:-64G} --tmp=100G -t 06:00:00 -o $L/%x-%j.out \
     --export=ALL,SCRIPT=$F/jobs/v07_corpus.sh,ARGS="final $NAME",REPLAY_DIR=$W/replay-merged,PKG_VER=$PV,LICENCE=$LIC $F/slurm/run.sbatch)
echo "$NAME retry: ids=$I replay=$P merge=$M final=$Fi"
