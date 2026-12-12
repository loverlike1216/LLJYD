#!/usr/bin/env bash
set -euo pipefail
v=$(cd "$(dirname "$0")/../.." && pwd -P)
cm="$v/env/.local/coremark-pro"
export PATH="$v/env/.local/xpack-riscv-none-elf-gcc-15.2.0-1/bin:$PATH"
cd "$v/artifacts/stage03/r1/poc-08"
out=$(mktemp -d "$PWD/software.XXXXXX")
export TMPDIR="$out"
echo "$out"
cc="riscv-none-elf-gcc -march=rv32imafc_zicsr_zifencei -mabi=ilp32f"
cd "$out"
bash "$v/verification/env_smoke/software_smoke.sh" rtthread >rt.log 2>&1
for target in core sha-test cjpeg-rose7-preset parser-125k zip-test linear_alg-mid-100x100-sp loops-all-mid-10k-sp nnet_test radix2-big-64k; do
    sub="$out/$target"
    mkdir -p "$sub"
    extra=()
    if [[ "$target" == *-sp ]]; then extra=(PRECISION=SP WORKLOAD_DEFINES=-DUSE_FP32); fi
    make -C "$cm" -I "$cm/util/make" -f Makefile.mak -j1 "wbuild-$target" \
     TARGET=linux64 PLATFORM=rv32-build-only TOPDIR="$cm/" DIR_TARGET="$sub" TAG=1.1.2743 \
     "CC=$cc" "LD=$cc" AR=riscv-none-elf-ar SIZE=riscv-none-elf-size "${extra[@]}" \
     'PLATFORM_DEFINES=EE_SIZEOF_INT=4 EE_SIZEOF_LONG=4 USE_CLOCK=1 USE_SINGLE_CONTEXT=1 NO_ALIGNED_ALLOC' \
     'COMPILER_DEFINES=USE_NATIVE_PTHREAD=0 HAVE_PTHREAD=0 GCC_INLINE_MACRO=1 NO_RESTRICT_QUALIFIER=1' \
     'COMPILER_FLAGS=-O2 -fstack-usage -DNDEBUG -DHOST_EXAMPLE_CODE=1 -std=gnu11 -Wno-incompatible-pointer-types -Wno-implicit-function-declaration' \
     "LINKER_FLAGS=--specs=nosys.specs -Wl,-Map,$sub/link.map" 'LINKER_LAST=-lm' >"$sub/build.log" 2>&1
    exe="$sub/bin/$target.exe"
    riscv-none-elf-readelf -hAlW "$exe" >"$sub/elf.txt"
    grep -q 'single-float ABI' "$sub/elf.txt"
    test -s "$sub/link.map"
    riscv-none-elf-size "$exe"
done
echo BUILD_COMPLETE
