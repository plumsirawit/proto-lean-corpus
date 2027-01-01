# Read-only storage audit (Eigen/Plum 1 Jan 2027): per top-level entry bytes (du -sb) and inodes (du -s --inodes).
# Director-private folders are not scanned. Output: $R/work/storage-audit/{home,scratch,fm02}.tsv
set -uo pipefail
O=$R/work/storage-audit; mkdir -p $O
scan() { # $1 = path -> "bytes<TAB>inodes<TAB>path"
  b=$(du -sb "$1" 2>/dev/null | cut -f1); i=$(du -s --inodes "$1" 2>/dev/null | cut -f1); printf '%s\t%s\t%s\n' "$b" "$i" "$1"; }
export -f scan
skip='/lvr-director-private$|/director$'
ls -A -d $HOME/* $HOME/.[!.]* 2>/dev/null | grep -Ev "$skip" | xargs -P 4 -I{} bash -c 'scan "$@"' _ {} | sort -k1,1nr > $O/home.tsv
ls -A -d /cluster/scratch/spongnakintr/* 2>/dev/null | grep -Ev "$skip" | xargs -P 4 -I{} bash -c 'scan "$@"' _ {} | sort -k2,2nr > $O/scratch.tsv
ls -A -d $R/* $R/work/* $R/src/* $HOME/.cache/* 2>/dev/null | xargs -P 4 -I{} bash -c 'scan "$@"' _ {} | sort -k2,2nr > $O/fm02.tsv
wc -l $O/*.tsv
