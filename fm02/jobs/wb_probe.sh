#!/bin/bash
# Wave B probe (run.sbatch, ~6 cores): PFR@8435cbc9 (without PFRPalomar), APAP@245576cc and their AddCombi dependency.
#   A. backport: compile on our 4.37.0-rc2 / Mathlib 0c200c9b env (port_probe.py, patch mode)
#   B. native: elan + 4.38.0-rc2 toolchain + Mathlib cache at the pinned rev, `lake build` (time-capped), and the tracer on 4.38
# Everything (sources, elan, caches, HOME) lives in $TMPDIR; only aggregates and per-module results go to $R/work/wave-b.
set -euo pipefail
module load eth_proxy
O=$R/work/wave-b; mkdir -p $O; S=$TMPDIR/src; mkdir -p $S
clone() { git clone -q --filter=blob:none "$1" $S/$2 && git -C $S/$2 checkout -q "$3" && echo "$2 $(git -C $S/$2 rev-parse HEAD)"; }
clone https://github.com/teorth/pfr pfr 8435cbc9
clone https://github.com/YaelDillies/APAP apap 245576cc
for p in pfr apap; do echo "== $p toolchain $(cat $S/$p/lean-toolchain)"; $PY -c "
import json,sys; m=json.load(open('$S/$p/lake-manifest.json'))
for q in m['packages']: print(q['name'], q.get('url'), q.get('rev'))"; done | tee $O/manifests.txt
ECO='^(mathlib|batteries|aesop|Qq|proofwidgets|importGraph|LeanSearchClient|plausible|Cli|checkdecls|doc-gen4|MD4Lean|UnicodeBasic|BibtexQuery|«doc-gen4»)$'
grep -v '^==' $O/manifests.txt | sort -u | while read n u r; do
  if ! [[ $n =~ $ECO ]] && [ ! -d $S/$n ]; then clone $u $n $r; fi; done | tee $O/extra_deps.txt
roots() { for d in $1/*/; do b=$(basename $d); case $b in .lake|scripts|blueprint|docs|test|tests|home_page|website) continue;; esac
          [ -e $1/$b.lean ] && echo -n "$b,"; done | sed 's/,$//'; }
SPECS=""; for d in $S/*/; do n=$(basename $d); r=$(roots $d); [ -n "$r" ] && SPECS="$SPECS $n=$d:$r"; done; echo "SPECS $SPECS"
# ---- A. backport
E=$TMPDIR/env; mkdir -p $E; (cd $E && zstd -dc -T4 $R/env-437.tar.zst | tar xf -)
export LEAN=$E/toolchain/lean-4.37.0-rc2/bin/lean FM02_LEAN_PATH=$(sed "s|\([^:]*\)|$E/\1|g" $R/env-437.leanpath)
t0=$(date +%s); $PY $F/py/port_probe.py $TMPDIR/bp ${SLURM_CPUS_PER_TASK:-6} 'Palomar' $SPECS > $TMPDIR/bp.log 2>&1 || echo "port_probe rc=$?"
echo "backport wall $(( $(date +%s)-t0 )) s"; mkdir -p $O/backport; cp $TMPDIR/bp/results.tsv $TMPDIR/bp/summary.json $O/backport/; cat $O/backport/summary.json
rm -rf $E $TMPDIR/bp
# ---- B. native 4.38.0-rc2 (time-capped)
export HOME=$TMPDIR/home ELAN_HOME=$TMPDIR/elan XDG_CACHE_HOME=$TMPDIR/cache; mkdir -p $HOME
curl -sSfL https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh | sh -s -- -y --no-modify-path --default-toolchain none > /dev/null
export PATH=$ELAN_HOME/bin:$PATH
for p in apap pfr; do
  cd $S/$p; t0=$(date +%s)
  timeout 20m lake exe cache get > $O/native-$p-cache.log 2>&1 && echo "$p cache ok $(( $(date +%s)-t0 ))s" || echo "$p cache rc=$? $(( $(date +%s)-t0 ))s"
  t0=$(date +%s); rc=0; timeout ${NATIVE_MIN:-40}m lake build -j ${SLURM_CPUS_PER_TASK:-6} > $O/native-$p-build.log 2>&1 || rc=$?
  echo "$p native build rc=$rc wall $(( $(date +%s)-t0 ))s built=$(grep -c '✔' $O/native-$p-build.log || true) errors=$(grep -c 'error:' $O/native-$p-build.log || true) $(grep -o 'Build completed successfully[^.]*' $O/native-$p-build.log | tail -1)"
  rm -rf $S/$p/.lake/packages   # keep TMPDIR small for the next project
done
TB=$TMPDIR/tb; mkdir -p $TB; cp $F/tracer/{Fm02Trace.lean,lakefile.toml} $TB/; echo leanprover/lean4:v4.38.0-rc2 > $TB/lean-toolchain
(cd $TB && timeout 20m lake build > $O/native-tracer-build.log 2>&1 && echo "tracer on 4.38.0-rc2: builds" || { echo "tracer on 4.38.0-rc2: rc=$?"; grep -m5 'error' $O/native-tracer-build.log; })
