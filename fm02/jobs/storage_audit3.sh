# Read-only audit of the FM02 scratch tree, one level inside work/ src/ models/ handoff/ (Cobra, v0.7 reclaim check).
set -uo pipefail
O=$R/work/storage-audit; : > $O/fm02_units.tsv
one() { find "$2" -xdev -printf '%s %T@\n' 2>/dev/null | awk -v p="$2" '{b+=$1; n++; if ($2>m) m=$2} END{printf "%d\t%d\t%d\t%s\n", b, n, m, p}' >> "$1"; }
export -f one
{ ls -A -d $R/work/* $R/src/* $R/models/* $R/handoff/*; ls -A -d $R/* | grep -Ev "/(work|src|models|handoff)$"; } | xargs -P 4 -I{} bash -c 'one "$0" "$1"' $O/fm02_units.tsv {}
sort -t$'\t' -k1,1nr $O/fm02_units.tsv -o $O/fm02_units.tsv; wc -l $O/fm02_units.tsv
