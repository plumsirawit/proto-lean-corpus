# v0.7 supply survey, metadata only (GitHub API via gh; no clone, no download). usage: survey_v07_repos.sh OUT.tsv
GH=~/gh_2.104.0_linux_amd64/bin/gh; OUT=$1
REPOS="teorth/pfr thefundamentaltheor3m/Sphere-Packing-Lean AlexKontorovich/PrimeNumberTheoremAnd YaelDillies/LeanCamCombi
google-deepmind/formal-conjectures lecopivo/SciLean Verified-zkEVM/CompPoly dtumad/VCV-io Verified-zkEVM/ArkLib YaelDillies/APAP
teorth/analysis teorth/equational_theories mo271/FormalBook leanprover-community/sphere-eversion RemyDegenne/brownian-motion
RemyDegenne/testing-lower-bounds optsuite/optlib madvorak/duality madvorak/vcsp girving/ray emilyriehl/infinity-cosmos
hrmacbeth/math2001 djvelleman/HTPILeanPackage fpvandoorn/LeanCourse24 ImperialCollegeLondon/FLT fpvandoorn/carleson
lean-forward/logical_verification_2025 b-mehta/ErdosProblems leanprover-community/mathlib4 FrenzyMath/Infinite-Dimensional-Lie-Algebras
math-inc/strongpnt Kiiyya/lean-zfc lean-dojo/LeanDojo"
printf 'repo\tlicense\tpushed\tstars\tsize_kb\tlean_files\ttoolchain\tmathlib_rev\n' > $OUT
for r in $REPOS; do
  j=$($GH api repos/$r 2>/dev/null) || { printf '%s\tNOT_FOUND\n' $r >> $OUT; continue; }
  lic=$(echo "$j" | jq -r '.license.spdx_id // "none"'); br=$(echo "$j" | jq -r .default_branch)
  pushed=$(echo "$j" | jq -r '.pushed_at[:10]'); st=$(echo "$j" | jq -r .stargazers_count); kb=$(echo "$j" | jq -r .size)
  tc=$($GH api repos/$r/contents/lean-toolchain?ref=$br -H "Accept: application/vnd.github.raw" 2>/dev/null | tr -d '\n' | sed 's/leanprover\/lean4://')
  ml=$($GH api repos/$r/contents/lake-manifest.json?ref=$br -H "Accept: application/vnd.github.raw" 2>/dev/null | jq -r '.packages[]? | select(.name=="mathlib") | .rev[:8]' 2>/dev/null)
  nl=$($GH api "repos/$r/git/trees/$br?recursive=1" 2>/dev/null | jq '[.tree[]? | select(.path|endswith(".lean"))] | length' 2>/dev/null)
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$r" "$lic" "$pushed" "$st" "$kb" "${nl:-?}" "${tc:-?}" "${ml:--}" >> $OUT
done
