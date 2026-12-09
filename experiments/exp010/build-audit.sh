#!/bin/sh
# Reuses the CPU-only llama.cpp build of EXP-009 (same source tree c7b7db0 as the CUDA server).
set -eu
cd "$(dirname "$0")/../.."
umask 077
source=.local/exp005-probe/cuda-src-c7b7db0
build=.local/exp009-resource/build-cpu
out=.local/exp010-resource
mkdir -p "$out"
test -f "$build/common/libcommon.a" || sh experiments/exp009/build-audit.sh
c++ -std=c++20 -O2 -I"$source/include" -I"$source/ggml/include" -I"$source/common" \
    -I"$source/vendor" experiments/exp010/audit.cpp "$build/common/libcommon.a" \
    "$build/vendor/cpp-httplib/libcpp-httplib.a" "$build/bin/libllama.so" \
    "$build/bin/libggml.so" "$build/bin/libggml-base.so" \
    -Wl,-rpath,"$PWD/$build/bin" -pthread -o "$out/audit"
