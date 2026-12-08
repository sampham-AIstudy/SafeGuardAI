#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
umask 077
source=.local/exp005-probe/cuda-src-c7b7db0
resource=.local/exp009-resource
build="$resource/build-cpu"
mkdir -p "$resource"
cmake -S "$source" -B "$build" -G Ninja -DCMAKE_BUILD_TYPE=Release \
    -DGGML_CUDA=OFF -DGGML_VULKAN=OFF -DLLAMA_CURL=OFF -DLLAMA_BUILD_COMMON=ON \
    -DLLAMA_BUILD_TESTS=OFF -DLLAMA_BUILD_TOOLS=OFF -DLLAMA_BUILD_EXAMPLES=OFF
cmake --build "$build" --target common llama -j 4
c++ -std=c++20 -O2 -I"$source/include" -I"$source/ggml/include" -I"$source/common" \
    -I"$source/vendor" experiments/exp009/audit.cpp "$build/common/libcommon.a" \
    "$build/vendor/cpp-httplib/libcpp-httplib.a" "$build/bin/libllama.so" \
    "$build/bin/libggml.so" "$build/bin/libggml-base.so" \
    -Wl,-rpath,"$PWD/$build/bin" -pthread -o "$resource/audit"
