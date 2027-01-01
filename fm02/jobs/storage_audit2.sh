# Read-only storage audit, pass 2: one stat pass per unit (find -printf), results appended as each unit finishes.
# Units: every second-level entry of the scratch root (first level for plain files), and the second level of the large
# $HOME dot-dirs. Director-private folders are not scanned. Output: $R/work/storage-audit/{scratch2,home2}.tsv
set -uo pipefail
O=$R/work/storage-audit; mkdir -p $O; : > $O/scratch2.tsv; : > $O/home2.tsv
one() { find "$2" -xdev -printf '%s\n' 2>/dev/null | awk -v p="$2" '{b+=$1; n++} END{printf "%d\t%d\t%s\n", b, n, p}' >> "$1"; }
export -f one
skip='/lvr-director-private$|/director$'
S=/cluster/scratch/spongnakintr
# big-first ordering is unknown; list units: dirs at depth 2 under each top-level scratch dir, plus top-level files
{ for d in $(ls -A -d $S/* | grep -Ev "$skip"); do
    if [ -d "$d" ]; then ls -A -d "$d"/* 2>/dev/null || echo "$d"; else echo "$d"; fi; done; } > $O/units.txt
wc -l $O/units.txt
for d in .t3 .elan .codex .cache .local .claude; do ls -A -d $HOME/$d/* 2>/dev/null; done | xargs -P 2 -I{} bash -c 'one "$0" "$1"' $O/home2.tsv {} &
xargs -P 6 -I{} bash -c 'one "$0" "$1"' $O/scratch2.tsv {} < $O/units.txt
wait; wc -l $O/*.tsv
