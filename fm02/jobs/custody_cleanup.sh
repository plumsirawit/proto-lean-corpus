# Deep FM02 scratch cleanup (Plum-authorized via Cobra, 1 Jan 2027), gated. Scope: $R only (lvr-formalmath-02).
# Kept in place: bin/ (fm02trace), venv/ (job python), hf-home/, logs/, env-437.*, ws.tar.zst*, toolchain.tar.zst*, the custody archive.
# Gates, in order, each aborting before any rm: (1) no running job other than this one references $R;
# (2) custody archive built, entry count == list count, sha256 written; (3) archive mirrored to my Drive folder and
# `rclone check` (hash) shows 0 differences; (4) every handoff/ package size-checks 0 differences against Drive.
# Archive content: all unique FM02 metadata (prepared items with lineage, parents, receipts, selections, trace outcome
# items-*.jsonl with error positions, stats, audits, Left-To-Solve + formal-conjectures sources, upstream SHA256SUMS/READMEs,
# full pre-cleanup file inventory). Not archived (duplicates or re-derivable from pinned upstream + committed code): trace
# rows/decls/sources parquet (in the Drive packages), chunk copies, upstream payloads, the Goedel-Prover-V2-8B model,
# Nemotron map-*.jsonl, superseded Nemotron v0/v1 + per-uuid + pass2-candidate files, pilot/test dirs.
set -euo pipefail
module load eth_proxy
A=fm02-custody-20270101.tar.zst; D=gdrive:proto-lean-corpus/formalmath-02/custody-archive
log() { echo "$(date '+%F %T') $*"; }
cd $R
# gate 1
others=$(squeue -u $USER -h -t R,PD -o "%i %j %Z %o" | grep -v "^${SLURM_JOB_ID} " \
  | awk '$2 ~ /^fm02-/ || /\/cluster\/scratch\/spongnakintr\/lvr-formalmath-02/' || true)
[ -z "$others" ] || { log "ABORT gate1: jobs reference \$R:"; echo "$others"; exit 1; }
log "gate1 ok: no other job references $R"
log "before: $(du -sb $R | cut -f1) bytes, $(find $R | wc -l) entries"
# re-run after a gate-3/4 false abort: reuse a verified existing archive (and its inventory/list) instead of rebuilding
REUSE=0
if [ -f $A ] && [ -f $A.sha256 ] && [ -f ${A%.tar.zst}.list.txt ] && sha256sum -c --status $A.sha256; then
  n_list=$(wc -l < ${A%.tar.zst}.list.txt); n_tar=$(zstd -dc $R/$A | tar -tf - | wc -l)
  [ "$n_tar" -eq "$n_list" ] && REUSE=1 && log "gate2 reuse: existing archive verified (sha256 ok, entries $n_tar = list $n_list)"
fi
if [ $REUSE = 0 ]; then
find work src models logs handoff -type f -printf '%s\t%p\n' > work/storage-audit/inventory_before.tsv
# list
$PY - work/storage-audit/inventory_before.tsv work/storage-audit/custody_final.txt <<'PY'
import sys, re
SUP = re.compile(r'^work/(nemotron-v0|nemotron-v1|pilot-v3|lts-pilot|rebind-test|goedel-v2-s0|smoke|test-reatom|numina-sol|screen)/'
                 r'|^work/nemotron/(items\.per-uuid\.jsonl|pass2_candidates\.jsonl|map-[^/]*\.jsonl)$')
keep = []
for l in open(sys.argv[1]):
    p = l.rstrip('\n').split('\t', 1)[1]
    if p.startswith(('handoff/', 'models/', 'logs/')): continue
    if re.search(r'/(rows|decls|sources)-[^/]*\.parquet$', p) or '/sealed/' in p or re.search(r'/chunks(-[^/]*)?/', p): continue
    if p.startswith('src/') and not re.search(r'(SHA256SUMS|README\.md|SOURCE|LICENSE|NOTICE)$', p) and \
       not p.startswith(('src/left-to-solve', 'src/formal-conjectures', 'src/panels', 'src/repl-gate')): continue
    if SUP.search(p): continue
    keep.append(p)
keep += ['work/storage-audit/inventory_before.tsv'] if 'work/storage-audit/inventory_before.tsv' not in keep else []
open(sys.argv[2], 'w').write('\n'.join(sorted(set(keep))) + '\n')
print('custody files', len(set(keep)))
PY
# gate 2
tar -C $R -cf - --files-from=work/storage-audit/custody_final.txt | zstd -T4 -q -o $R/$A
n_list=$(wc -l < work/storage-audit/custody_final.txt); n_tar=$(zstd -dc $R/$A | tar -tf - | wc -l)
log "archive entries $n_tar, list $n_list, size $(stat -c %s $R/$A)"
[ "$n_tar" -eq "$n_list" ] || { log "ABORT gate2: entry mismatch"; exit 1; }
sha256sum $A > $A.sha256; cp work/storage-audit/custody_final.txt $R/${A%.tar.zst}.list.txt
fi
cat $A.sha256
# gate 3
rclone copy $R/$A $D/ --transfers 1; rclone copy $R/$A.sha256 $D/; rclone copy $R/${A%.tar.zst}.list.txt $D/
# (fix 1 Jan 23:45: no `tee | grep -q` under pipefail -- grep's early exit SIGPIPEs tee and fails a clean check)
ck=$TMPDIR/ck3.txt; rc=0
rclone check $R $D --include "$A" --include "$A.sha256" --include "${A%.tar.zst}.list.txt" > $ck 2>&1 || rc=$?
grep -v "Can't follow symlink" $ck
[ $rc -eq 0 ] && grep -q ": 0 differences found" $ck && grep -q ": 3 matching files" $ck \
  || { log "ABORT gate3: Drive mirror check failed (rc=$rc)"; exit 1; }
log "gate3 ok: archive mirrored to $D"
# gate 4
for p in $(ls handoff); do
  ck=$TMPDIR/ck4.txt; rc=0
  rclone check --size-only handoff/$p gdrive:proto-lean-corpus/formalmath-02/handoff/$p > $ck 2>&1 || rc=$?
  [ $rc -eq 0 ] && grep -q ": 0 differences found" $ck || { cat $ck; log "ABORT gate4: $p differs from Drive (rc=$rc)"; exit 1; }
done
log "gate4 ok: $(ls handoff | wc -l) handoff packages verified on Drive"
# remove
for d in work src models handoff; do log "remove $R/$d"; rm -rf "$R/$d"; done
log "after: $(du -sb $R | cut -f1) bytes, $(find $R | wc -l) entries"; ls -la $R
log done
