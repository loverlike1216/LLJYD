"""Static RV32 ELF evidence only. No execution of benchmarks or DUT."""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import re
import subprocess

V = Path(__file__).resolve().parents[2]
TOOLS = V / "env/.local/xpack-riscv-none-elf-gcc-15.2.0-1/bin"
GROUPS = {"core": "core", "sha-test": "darkmark/sha",
          "cjpeg-rose7-preset": "consumer_v2/cjpeg", "parser-125k": "darkmark/parser",
          "zip-test": "darkmark/zip", "linear_alg-mid-100x100-sp": "fp/linpack/SP",
          "loops-all-mid-10k-sp": "fp/loops/SP", "nnet_test": "fp/nnet",
          "radix2-big-64k": "fp/fft_radix2"}
INSN = re.compile(r"^\s*([0-9a-f]+):\s+([0-9a-f]+)\s+(\S+)\s*(.*)$")
SYMBOL = re.compile(r"^[0-9a-f]+ <(.+)>:$")


def run(tool, *args):
    return subprocess.check_output(
        [TOOLS / f"riscv-none-elf-{tool}.exe", *args], encoding="utf-8", errors="replace")


def measure(root, name):
    exe = root / "bin" / (name + ".exe")
    attrs = run("readelf", "-hA", exe)
    if not all(x in attrs for x in ("ELF32", "little endian", "single-float ABI", "rv32i")):
        raise ValueError(name + " ABI mismatch")
    obj = sorted((root / "obj/bench" / GROUPS[name]).glob("*.o"))
    if not obj:
        raise FileNotFoundError(name)
    symbols = set(re.findall(r"^(\S+) [tT] ", run("nm", "--defined-only", "--format=posix", *obj), re.M))
    counts = collections.Counter()
    seen = set()
    current = None
    for line in run("objdump", "-d", "-M", "no-aliases,numeric", exe).splitlines():
        sym = SYMBOL.match(line)
        if sym:
            current = sym[1]
            continue
        ins = INSN.match(line)
        if not ins or current not in symbols:
            continue
        seen.add(current)
        op = ins[3].removeprefix("c.")
        counts["n"] += 1
        counts["bytes"] += len(ins[2]) // 2
        counts["compressed"] += len(ins[2]) == 4
        counts["branch"] += op in "beq bne blt bge bltu bgeu beqz bnez".split()
        counts["mem"] += op in "lw lwsp sw swsp lb lbu lh lhu sb sh flw flwsp fsw fswsp".split()
        counts["fp"] += op.startswith("f") and not op.startswith(("fence", "flw", "fsw"))
        counts["fma"] += op.startswith(("fmadd.", "fmsub.", "fnmadd.", "fnmsub."))
        counts["divsqrt"] += op in ("fdiv.s", "fsqrt.s")
        counts["m"] += op in "mul mulhu mulhsu mulh div rem divu remu".split()
        counts["soft_df_sites"] += bool(re.search(r"<__(add|sub|mul|div)df3>", ins[4]))
        counts["d_ops"] += bool(re.search(r"\.d($|\.)", op) or op.startswith(("fld", "fsd")))
        if op.startswith((".", "unimp")):
            raise ValueError((name, line))
    if not seen or counts["d_ops"] or len(seen) != len(symbols):
        raise ValueError((name, symbols - seen, counts["d_ops"]))
    sizes = list(map(int, run("size", exe).splitlines()[-1].split()[:3]))
    return dict(counts, functions=len(seen), text_data_bss=sizes,
                elf_sha256=hashlib.sha256(exe.read_bytes()).hexdigest(),
                arch=re.search('Tag_RISCV_arch: "([^"]+)"', attrs)[1])


def report(original, sp):
    log = (sp / "build.log").read_text(errors="replace").splitlines()
    for src in ("linpack/linpack.c", "linpack/ref/inputs_f32.c", "loops/loops.c", "loops/ref-sp/10k.c"):
        if not any(src in line and "-DUSE_FP32" in line for line in log):
            raise ValueError(src)
    legacy = {n: measure(original, n) for n in GROUPS}
    selected = legacy.copy()
    for n in GROUPS:
        if n.endswith("-sp"):
            selected[n] = measure(sp, n)
            if not selected[n]["fp"]:
                raise ValueError(n)
    return {"method": "static-linked-bench-symbols", "binutils": run("objdump", "-v").splitlines()[0],
            "selected": selected, "before_explicit_SP": {n: legacy[n] for n in GROUPS if n.endswith("-sp")}}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("sp", type=Path)
    p.add_argument("--base", type=Path, default=V / "artifacts/environment/fresh-20261212-104450/SOFTWARE/coremark-build")
    args = p.parse_args()
    print(json.dumps(report(args.base, args.sp), indent=2))
