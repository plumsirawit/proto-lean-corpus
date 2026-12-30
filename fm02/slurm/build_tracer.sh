#!/bin/bash
R=/cluster/scratch/spongnakintr/lvr-formalmath-02
export PATH=$R/toolchain/lean-4.37.0-rc2/bin:$PATH
T=$R/ws/tracer
mkdir -p $T && cp ~/lvr-formalmath-02/fm02/tracer/{lakefile.toml,lean-toolchain,Fm02Trace.lean} $T/
cd $T && lake build 2>&1 | grep -E '^error|^✔|Build completed|^\s+[a-z]' | grep -v '•' | head -40
