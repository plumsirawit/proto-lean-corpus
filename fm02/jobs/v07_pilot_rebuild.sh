#!/bin/bash
# v0.7 pilot: rebuild fm02trace-v07 only (in $TMPDIR)
set -euo pipefail
E=$TMPDIR/env; mkdir -p $E; (cd $E && zstd -dc -T4 $R/toolchain.tar.zst | tar xf - 2>/dev/null || zstd -dc -T4 $R/env-437.tar.zst | tar xf -)
LB=$(ls -d $E/toolchain/lean-4.37.0-rc2/bin 2>/dev/null || ls -d $E/lean-4.37.0-rc2/bin)
export PATH=$LB:$PATH
TB=$TMPDIR/tb; mkdir -p $TB; cp $F/tracer/{Fm02Trace.lean,lakefile.toml,lean-toolchain} $TB/
(cd $TB && lake build 2>&1 | tail -3)
cp $TB/.lake/build/bin/fm02trace $R/bin/fm02trace-v07; (cd $R/bin && sha256sum fm02trace-v07 > fm02trace-v07.sha256; cat fm02trace-v07.sha256)
