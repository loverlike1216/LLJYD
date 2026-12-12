#!/usr/bin/env bash
# Isolated SP probe. Preserve the original Stage 01 outputs.
set -euo pipefail
v=$(cd "$(dirname "$0")/../.." && pwd -P)
cm="$v/env/.local/coremark-pro"
export PATH="$v/env/.local/xpack-riscv-none-elf-gcc-15.2.0-1/bin:$PATH"
cd "$v/artifacts/planning"
out=$(mktemp -d "$PWD/sp.XXXXXX")
export TMPDIR="$out"
echo "$out"
cc="riscv-none-elf-gcc -march=rv32imafc_zicsr_zifencei -mabi=ilp32f"
make -C "$cm" -I "$cm/util/make" -f Makefile.mak -j1 \
    wbuild-linear_alg-mid-100x100-sp wbuild-loops-all-mid-10k-sp \
    TARGET=linux64 PLATFORM=rv32-build-only TOPDIR="$cm/" DIR_TARGET="$out" TAG=1.1.2743 \
    "CC=$cc" "LD=$cc" AR=riscv-none-elf-ar SIZE=riscv-none-elf-size \
    PRECISION=SP WORKLOAD_DEFINES=-DUSE_FP32 \
    'PLATFORM_DEFINES=EE_SIZEOF_INT=4 EE_SIZEOF_LONG=4 USE_CLOCK=1 USE_SINGLE_CONTEXT=1 NO_ALIGNED_ALLOC' \
    'COMPILER_DEFINES=USE_NATIVE_PTHREAD=0 HAVE_PTHREAD=0 GCC_INLINE_MACRO=1 NO_RESTRICT_QUALIFIER=1' \
    'COMPILER_FLAGS=-O2 -DNDEBUG -DHOST_EXAMPLE_CODE=1 -std=gnu11 -Wno-incompatible-pointer-types -Wno-implicit-function-declaration' \
    'LINKER_FLAGS=--specs=nosys.specs' 'LINKER_LAST=-lm' >"$out/build.log" 2>&1
for pattern in 'linpack/linpack.c' 'linpack/ref/inputs_f32.c' 'loops/loops.c' 'loops/ref-sp/10k.c'; do
    grep -F -- "-DUSE_FP32" "$out/build.log" | grep -F -- "$pattern" >/dev/null
done
echo "SP_KERNEL_FLAGS_OK"
