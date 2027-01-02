#!/bin/bash
# Submit the v0.7 chain for one corpus (login node: sbatch only): trace array -> linearize -> cold-replay array -> final.
# usage: v07_submit_corpus.sh NAME NT CONC      (8 cores per array task; CONC tasks at once)
set -euo pipefail
NAME=$1; NT=$2; K=$3
R=/cluster/scratch/spongnakintr/lvr-formalmath-02; W=$R/work/v07/$NAME; F=~/lvr-formalmath-02/fm02; L=$R/logs
S="sbatch --parsable -A ls_math"
T=$($S -J v07-$NAME-trace ${DEP:+-d $DEP} --array=0-$((NT-1))%$K --mem-per-cpu=12G -t 04:00:00 \
     --export=ALL,ITEMS=$W/items.jsonl,OUTDIR=$W/trace,NT=$NT,TRACER_BIN=$R/bin/fm02trace-v07,FM02_STEPS_ALWAYS=1,FM02_RAW_ONLY=1,FM02_STALL=${STALL:-300} $F/slurm/trace.sbatch)
Li=$($S -J v07-$NAME-lin -d afterok:$T -c 1 --mem-per-cpu=48G -t 03:00:00 -o $L/%x-%j.out \
     --export=ALL,SCRIPT=$F/jobs/v07_corpus.sh,ARGS="lin $NAME" $F/slurm/run.sbatch)
P=$($S -J v07-$NAME-replay -d afterok:$Li --array=0-$((NT-1))%$K --mem-per-cpu=12G -t 04:00:00 \
     --export=ALL,ITEMS=$W/lin/flat_items.jsonl,OUTDIR=$W/replay,NT=$NT,TRACER_BIN=$R/bin/fm02trace-v07,FM02_STEPS_ALWAYS=1,FM02_RAW_ONLY=1,FM02_STALL=${STALL:-300} $F/slurm/trace.sbatch)
if [ "${NO_FINAL:-0}" = 1 ]; then echo "$NAME trace=$T lin=$Li replay=$P"; exit 0; fi   # finals via v07_submit_retry.sh
Fi=$($S -J v07-$NAME-final -d afterok:$P -c 1 --mem-per-cpu=64G -t 04:00:00 -o $L/%x-%j.out \
     --export=ALL,SCRIPT=$F/jobs/v07_corpus.sh,ARGS="final $NAME",PER_STRATUM=${PER_STRATUM:-60} $F/slurm/run.sbatch)
echo "$NAME trace=$T lin=$Li replay=$P final=$Fi"
