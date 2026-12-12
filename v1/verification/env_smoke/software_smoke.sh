#!/usr/bin/env bash
# Cross-build upstream reference software and inspect the resulting ELFs.
set -euo pipefail
set -x
src=$(cd "$(dirname "$0")" && pwd -P)
local_tools=$(cd "$src/../../env/.local" && pwd -P)
gcc=riscv-none-elf-gcc
readelf=riscv-none-elf-readelf
artifact=$(pwd -P)

case "${1:-all}" in
    all|rtthread|coremark) ;;
    *) echo "Usage: $0 [all|rtthread|coremark]" >&2; exit 2 ;;
esac

if [[ ${1:-all} != coremark ]]; then
    rt="$local_tools/rtthread-nano/rt-thread"
    bsp="$rt/bsp/gd32vf103-blink"
    port="$rt/libcpu/risc-v"
    riscv="$bsp/libraries/RISCV"
    vendor="$bsp/libraries/GD32VF103_standard_peripheral"
    startup="$riscv/env_Eclipse"
    grep -qE '^#define RT_VERSION +3L' "$rt/include/rtdef.h"
    grep -qE '^#define RT_SUBVERSION +1L' "$rt/include/rtdef.h"
    grep -qE '^#define RT_REVISION +5L' "$rt/include/rtdef.h"
    "$gcc" -march=rv32imac_zicsr_zifencei -mabi=ilp32 -std=gnu11 -Os \
        -ffunction-sections -fdata-sections \
        -I"$rt/include" -I"$bsp" -I"$bsp/drivers" -I"$port/common" \
        -I"$rt/components/finsh" -I"$vendor" -I"$vendor/Include" -I"$riscv/drivers" \
        "$rt/src/"*.c "$bsp/applications/"*.c "$bsp/drivers/"*.c \
        "$port/common/"*.c "$port/common/"*.S "$port/bumblebee/"*.S \
        "$riscv/drivers/"*.c "$riscv/stubs/"*.c "$startup/"*.S \
        "$startup/init.c" "$startup/handlers.c" \
        "$vendor/system_gd32vf103.c" "$vendor/Source/"*.c \
        -T "$startup/GD32VF103xB.lds" -nostartfiles -Wl,--gc-sections \
        -Wl,-Map,rtthread-gd32vf103.map -o rtthread-gd32vf103.elf
    "$readelf" -hAl rtthread-gd32vf103.elf > rtthread-gd32vf103.readelf.txt
    grep -q ELF32 rtthread-gd32vf103.readelf.txt
    grep -q RISC-V rtthread-gd32vf103.readelf.txt
fi

if [[ ${1:-all} != rtthread ]]; then
    cm="$local_tools/coremark-pro"
    mkdir -p "$artifact/coremark-build"
    targets=(core sha-test cjpeg-rose7-preset parser-125k zip-test
             linear_alg-mid-100x100-sp loops-all-mid-10k-sp nnet_test radix2-big-64k)
    jobs=()
    for target in "${targets[@]}"; do jobs+=("wbuild-$target"); done
    isa="-march=rv32imafc_zicsr_zifencei -mabi=ilp32f"
    make -C "$cm" -I "$cm/util/make" -f Makefile.mak -j1 "${jobs[@]}" \
        TARGET=linux64 PLATFORM=rv32-build-only TOPDIR="$cm/" \
        DIR_TARGET="$artifact/coremark-build" TAG=1.1.2743 \
        "CC=$gcc $isa" "LD=$gcc $isa" AR=riscv-none-elf-ar SIZE=riscv-none-elf-size \
        'PLATFORM_DEFINES=EE_SIZEOF_INT=4 EE_SIZEOF_LONG=4 USE_CLOCK=1 USE_SINGLE_CONTEXT=1 NO_ALIGNED_ALLOC' \
        'COMPILER_DEFINES=USE_NATIVE_PTHREAD=0 HAVE_PTHREAD=0 GCC_INLINE_MACRO=1 NO_RESTRICT_QUALIFIER=1' \
        'COMPILER_FLAGS=-O2 -DNDEBUG -DHOST_EXAMPLE_CODE=1 -std=gnu11 -Wno-incompatible-pointer-types -Wno-implicit-function-declaration' \
        'LINKER_FLAGS=--specs=nosys.specs' 'LINKER_LAST=-lm'
    for target in "${targets[@]}"; do
        "$readelf" -hAl "$artifact/coremark-build/bin/$target.exe" > "$target.readelf.txt"
        grep -q ELF32 "$target.readelf.txt"
        grep -q 'single-float ABI' "$target.readelf.txt"
    done
fi
