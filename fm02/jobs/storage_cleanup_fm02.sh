# PROPOSED storage cleanup (Eigen/Plum audit, 1 Jan 2027). NOT RUN: run only after Plum/Eigen sign-off, via
#   sbatch -J fm02-cleanup -n 1 --cpus-per-task=4 --mem-per-cpu=2G --time=01:00:00 \
#     --export=ALL,SCRIPT=$HOME/lvr-formalmath-02/fm02/jobs/storage_cleanup_fm02.sh,ARGS="<sections>" fm02/slurm/run.sbatch
# ARGS selects sections (space-separated): scratch-caches scratch-archive home-caches
# Touches only FM02-owned, re-creatable trees under $R and pure caches under ~/.cache. Never lvr-prover, lvr-v061,
# director, other agents' trees, or anything a running job uses.
set -euo pipefail
S=" $* "
log() { echo "$(date '+%F %T') $*"; }
if [[ $S == *" scratch-caches "* ]]; then
  # uv download cache (76,834 files, 9.29 GB) and the December generation venv (84,409 files, 9.40 GB; re-creatable
  # with fm02/slurm/setup_gen.sbatch); neither is used by any job or by the tracing path
  for d in $R/uv-cache $R/venv-gen; do log "remove $d"; rm -rf "$d"; done
fi
if [[ $S == *" scratch-archive "* ]]; then
  # Lean workspace (156,466 files) and toolchain (19,379 files): archived to one verified .tar.zst each, then removed.
  # The tracer binary is kept unpacked at $R/bin/fm02trace (trace.sbatch must point there if tracing resumes).
  mkdir -p $R/bin; cp -p $R/ws/tracer/.lake/build/bin/fm02trace $R/bin/fm02trace
  for d in ws toolchain; do
    log "archive $R/$d"
    tar -C $R -cf - $d | zstd -T4 -q -o $R/$d.tar.zst
    n_tar=$(zstd -dc $R/$d.tar.zst | tar -tf - | wc -l); n_fs=$(find $R/$d | wc -l)
    log "$d entries: archive $n_tar, tree $n_fs"
    [ "$n_tar" -eq "$n_fs" ] || { log "MISMATCH, keeping $R/$d"; exit 1; }
    (cd $R && sha256sum $d.tar.zst > $d.tar.zst.sha256)
    rm -rf "$R/$d"; log "removed $R/$d"
  done
fi
if [[ $S == *" home-caches "* ]]; then
  # re-fetchable caches only: Mathlib olean downloads (lake exe cache get), uv, vllm, node
  for d in $HOME/.cache/mathlib $HOME/.cache/uv $HOME/.cache/vllm $HOME/.cache/node; do log "remove $d"; rm -rf "$d"; done
fi
log done
