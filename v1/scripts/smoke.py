"""Run the LLJYD Stage 01 smoke cases and preserve their raw tool evidence."""

import argparse
import hashlib
from itertools import zip_longest
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import struct
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / "env" / ".local"
SOURCE = ROOT / "verification" / "env_smoke"
ARTIFACTS = ROOT / "artifacts" / "environment"
MSYS = LOCAL / "msys64"
XPACK = LOCAL / "xpack-riscv-none-elf-gcc-15.2.0-1" / "bin"
FLOAT = LOCAL / "berkeley-softfloat-3"
TESTFLOAT = LOCAL / "berkeley-testfloat-3"
FLOAT_PLATFORM = Path("build/Win64-MinGW-w64")
sys.path.insert(0, str(ROOT / "tools"))
from program_image import load_elf, write_images


class MissingTool(RuntimeError):
    pass


def require(path):
    if not path.is_file():
        raise MissingTool(f"missing {path}")
    return path


def check(condition, message):
    if not condition:
        raise RuntimeError(message)


def riscv(tool):
    return require(XPACK / f"riscv-none-elf-{tool}.exe")


def posix_path(path):
    path = Path(path).resolve()
    return f"/{path.drive[0].lower()}/{path.as_posix()[3:]}"


CONFIGURATIONS = [
    ("rv32i", "ilp32", (), ()),
    ("rv32im", "ilp32", ("SMOKE_M",), ("mul", "div")),
    ("rv32imf_zicsr", "ilp32", ("SMOKE_M", "SMOKE_F"), ("fadd.s", "fmadd.s", "csrwi")),
    ("rv32imf_zicsr", "ilp32f", ("SMOKE_M", "SMOKE_F"), ("fadd.s", "fmadd.s", "csrwi")),
    ("rv32ima_zicsr_zifencei", "ilp32", ("SMOKE_M", "SMOKE_A"), ("mul", "div", "amoadd.w", "fence.i")),
    ("rv32imafc_zicsr_zifencei", "ilp32f", ("SMOKE_M", "SMOKE_F", "SMOKE_A"),
     ("fadd.s", "fmadd.s", "amoadd.w", "fence.i")),
]
SPIKE_CONFIGURATIONS = [CONFIGURATIONS[i][:2] for i in (0, 1, 3)]


def abi_matches(headers, abi):
    flags = re.findall(r"(?m)^\s*Flags:\s+0x([0-9a-f]+)", headers)
    expected = 2 if abi == "ilp32f" else 0
    return bool(flags) and all(int(flag, 16) & 6 == expected for flag in flags)


class Smoke:
    def __init__(self, path, part):
        self.path = path
        self.part = part
        self.results = {}
        self.env = os.environ.copy()
        self.env.update(
            PATH=os.pathsep.join(map(str, [MSYS / "ucrt64/bin", MSYS / "usr/bin",
                                           XPACK, self.env["PATH"]])),
            TEMP=str(path), TMP=str(path), MSYSTEM="UCRT64", CHERE_INVOKING="1",
            PYTHONDONTWRITEBYTECODE="1", MSYS2_PATH_TYPE="inherit",
        )

    def command(self, name, argv, *, marker=None, negative=False, stdin=None,
                cwd=None, timeout=180):
        argv = list(map(str, argv))
        logfile = self.cwd / f"{name}.log"
        start = time.monotonic()
        record = {"name": name, "argv": argv, "cwd": str(cwd or self.cwd),
                  "input_file": str(stdin) if stdin else None, "expected_marker": marker,
                  "expected_exit": "nonzero" if negative else 0,
                  "log": logfile.relative_to(self.path).as_posix()}
        self.commands.append(record)
        stream = Path(stdin).open("rb") if stdin else None
        try:
            with logfile.open("wb") as log:
                result = subprocess.run(argv, cwd=cwd or self.cwd, env=self.env,
                                        stdin=stream or subprocess.DEVNULL, stdout=log,
                                        stderr=subprocess.STDOUT, timeout=timeout)
            record["exit_code"] = result.returncode
            output = logfile.read_text(encoding="utf-8", errors="replace")
            record["marker_found"] = marker in output if marker else None
            passed = not negative and not result.returncode and (not marker or marker in output)
            record["outcome"] = "PASS" if passed else "FAIL"
            if negative and result.returncode and marker and marker in output:
                record["outcome"] = "EXPECTED_FAILURE_DETECTED"
                return output
            check(passed,
                  f"{name}: exit {result.returncode}, expected marker {marker!r}; see {logfile}")
            return output
        except (OSError, subprocess.TimeoutExpired):
            record["outcome"] = "FAIL"
            raise
        finally:
            if stream:
                stream.close()
            record["elapsed_s"] = round(time.monotonic() - start, 3)

    def bash(self, name, script, **kwargs):
        return self.command(name, [require(MSYS / "usr/bin/bash.exe"), "-lc", script], **kwargs)

    def rtl(self):
        src = shlex.quote(posix_path(SOURCE))
        modules = " ".join(f"{src}/{name}.sv" for name in
                           ("counter_types", "env_counter", "counter_tb"))
        options = "--top-module counter_tb --assert --coverage --timescale 1ns/1ps"
        self.bash("verilator-version", "verilator --version")
        self.bash("verilator-lint", f"verilator --lint-only {options} {modules}")
        python = shlex.quote("PYTHON3=" + Path(sys.executable).as_posix())
        self.bash("verilator-build",
                  f"verilator --cc --exe --build -j 4 --trace-vcd {options} "
                  '-CFLAGS "-std=c++17 -DVL_TIME_CONTEXT" '
                  f"-MAKEFLAGS {python} {modules} {src}/counter_driver.cpp", timeout=300)
        binary = self.cwd / "obj_dir" / "Vcounter_tb.exe"
        if not binary.is_file():
            binary = binary.with_suffix("")
        self.command("rtl-positive", [require(binary)], marker="LLJYD_RTL_SMOKE_PASS")
        for filename in ("counter.vcd", "counter-coverage.dat"):
            check(require(self.cwd / filename).stat().st_size > 50, f"empty {filename}")

    def compile(self):
        gcc, objdump, readelf = (riscv(name) for name in ("gcc", "objdump", "readelf"))
        for tool in ("gcc", "as", "ld", "objcopy", "readelf"):
            self.command(f"{tool}-version", [riscv(tool), "--version"])
        self.command("multilib", [gcc, "--print-multi-lib"])
        for isa, abi, defines, instructions in CONFIGURATIONS:
            key = f"{isa}-{abi}"
            options = [f"-march={isa}", f"-mabi={abi}"]
            library = self.command(f"{key}-libgcc", [gcc, *options, "-print-file-name=libgcc.a"])
            library_path = Path(library.strip())
            check(library_path.is_file(), f"{key}: no libgcc found")
            lib_headers = self.command(f"{key}-libgcc-headers", [readelf, "-h", library_path])
            check("ELF32" in lib_headers and "ELF64" not in lib_headers,
                  f"{key}: selected libgcc is not RV32")
            check(abi_matches(lib_headers, abi), f"{key}: libgcc ABI mismatch")
            output = self.cwd / f"{key}.elf"
            self.command(f"{key}-link", [gcc, *options, "-nostdlib", "-Wl,--no-relax",
                                         "-T", SOURCE / "smoke.ld",
                                         *(f"-D{item}" for item in defines),
                                         SOURCE / "riscv_program.S", "-o", output])
            attributes = self.command(f"{key}-attributes", [readelf, "-hAl", output])
            check("ELF32" in attributes and "RISC-V" in attributes and abi_matches(attributes, abi),
                  f"{key}: ELF ISA/ABI mismatch")
            check("0x80000000" in attributes and "rv32i" in attributes, f"{key}: ELF entry or ISA")
            for extension in ["m", "a", "f", "c", "zicsr", "zifencei"]:
                required = (extension in isa.split("_")[0][5:] if len(extension) == 1
                            else extension in isa.split("_")[1:])
                if required:
                    check(re.search(r"_" + extension + r"\d+p\d+", attributes),
                          f"{key}: ELF attributes omit {extension}")
            disasm = self.command(f"{key}-disassembly", [objdump, "-d", output])
            for instruction in instructions:
                check(re.search(rf"\b{re.escape(instruction)}\b", disasm), f"{key}: missing {instruction}")
            obj = self.cwd / f"{key}-c.o"
            self.command(f"{key}-compile-c", [gcc, *options, "-O2", "-ffreestanding",
                                               "-c", SOURCE / "abi_probe.c", "-o", obj])
            c_disasm = self.command(f"{key}-c-disassembly", [objdump, "-dr", obj])
            if "SMOKE_F" in defines:
                check("fadd.s" in c_disasm, f"{key}: floating-point C used no F instruction")
            if "SMOKE_M" in defines:
                check(re.search(r"\bdiv\b", c_disasm), f"{key}: C division used no M instruction")

    def spike(self):
        spike_dir = shlex.quote(posix_path(LOCAL / "spike-build-cxx23"))
        binary = require(LOCAL / "spike-build-cxx23/spike.exe")
        if binary.stat().st_size == 0:
            raise MissingTool("Spike executable is still being linked")
        self.bash("spike-version", f"{spike_dir}/spike --help", marker="Spike RISC-V ISA Simulator")
        for isa, abi in SPIKE_CONFIGURATIONS:
            key = f"{isa}-{abi}"
            program = require(self.path / "ENV-002" / f"{key}.elf")
            symbols = self.command(f"{key}-symbols", [riscv("nm"), program])
            endpoint = re.search(r"(?m)^([0-9a-f]{8})\s+\S\s+tohost$", symbols)
            check(endpoint, f"{key}: missing tohost symbol")
            self.bash(f"{key}-trace",
                      f"{spike_dir}/spike --isa={isa} -m0x80000000:0x100000 -l "
                      f"--log-commits --log={key}.trace {shlex.quote(posix_path(program))}",
                      timeout=30)
            trace = require(self.cwd / f"{key}.trace").read_text(encoding="ascii")
            check(re.search(r"\b0x80000000\b", trace)
                  and f"mem 0x{endpoint[1]} 0x00000001" in trace,
                  f"{key}: missing entry or successful HTIF completion store in trace")
            if "rv32im" in isa:
                check("mul " in trace and "div " in trace, f"{key}: missing M in trace")
            if "rv32imf" in isa:
                check("fadd.s" in trace and "fmadd.s" in trace, f"{key}: missing F in trace")
        upstream = LOCAL / "riscv-tests"
        for key in ("rv32ui/add", "rv32um/mul", "rv32uf/fadd"):
            program = self.cwd / (key.replace("/", "-") + ".elf")
            test = require(upstream / f"isa/{key}.S")
            self.command(program.stem + "-link", [riscv("gcc"), "-march=rv32imaf_zicsr_zifencei",
                         "-mabi=ilp32f", "-static", "-mcmodel=medany", "-fvisibility=hidden",
                         "-nostdlib", "-nostartfiles", "-I", upstream / "env/p", "-I",
                         upstream / "isa/macros/scalar", "-T", upstream / "env/p/link.ld",
                         test, "-o", program])
            self.bash(program.stem + "-run",
                      f"{spike_dir}/spike --isa=rv32imaf_zicsr_zifencei "
                      f"{shlex.quote(posix_path(program))}", timeout=30)

    def float_reference(self):
        library = require(FLOAT / FLOAT_PLATFORM / "softfloat.a")
        generator = require(TESTFLOAT / FLOAT_PLATFORM / "testfloat_gen.exe")
        verifier = require(TESTFLOAT / FLOAT_PLATFORM / "testfloat_ver.exe")
        slow = require(TESTFLOAT / FLOAT_PLATFORM / "testsoftfloat.exe")
        exe = self.cwd / "float_probe.exe"
        self.command("build-probe", [require(MSYS / "ucrt64/bin/gcc.exe"), "-std=c11",
                                     "-Wall", "-Wextra", "-Werror", "-I", FLOAT / "source/include",
                                     SOURCE / "float_probe.c", library, "-o", exe])
        self.command("ieee-directed", [exe])
        for op in ("f32_add", "f32_mul", "f32_div", "f32_mulAdd"):
            for mode, rounding in enumerate(("rnear_even", "rminMag", "rmin", "rmax", "rnear_maxMag")):
                key = f"{op}-{rounding}"
                options = [f"-{rounding}", "-tininessafter"]
                self.command(f"{key}-generate", [generator, "-seed", "20261212", "-level", "1",
                                                *options, op])
                vectors = self.cwd / f"{key}-generate.log"
                self.command(f"{key}-calculate", [exe, op, mode], stdin=vectors)
                computed = self.cwd / f"{key}-calculate.log"
                with vectors.open() as expected, computed.open() as actual:
                    check(all(a == b for a, b in zip_longest(expected, actual)),
                          f"{key}: deterministic generator and C bridge disagree")
                self.command(f"{key}-verify", [verifier, *options, op], stdin=computed)
            self.command(f"{op}-slow-reference", [slow, "-seed", "20261212", "-rnear_even", op],
                         timeout=120)

    def images(self):
        program = require(self.path / "ENV-002" / "rv32imf_zicsr-ilp32f.elf")
        prefix = self.cwd / "program"
        metadata = write_images(program, prefix)
        self.command("gnu-bin", [riscv("objcopy"), "-O", "binary", program, "objcopy.bin"])
        expected = prefix.with_suffix(".bin").read_bytes()
        hex_bytes = bytes.fromhex(prefix.with_suffix(".hex").read_text())
        mem = prefix.with_suffix(".mem").read_text().split()
        coe = prefix.with_suffix(".coe").read_text().split("memory_initialization_vector=")[1]
        words = [int(word, 16) for word in coe.replace(";", "").split(",")]
        check(expected == hex_bytes == (self.cwd / "objcopy.bin").read_bytes(),
              "BIN/HEX/GNU objcopy mismatch")
        check(expected == b"".join(struct.pack("<I", word) for word in words)
              and words == [int(word, 16) for word in mem], "MEM/COE little-endian mismatch")
        check(metadata["entry_virtual"] == metadata["entry_load_address"]
              == metadata["base_address"] == 0x80000000, "incorrect mapped entry")
        check(expected[-16:] == bytes(16), "tohost/fromhost initialization mismatch")
        # Independent RV32 ELF fixture covers two segments with distinct VMA/LMA,
        # a file-to-memory tail, an inter-segment gap and word alignment padding.
        payload = bytearray(135)
        struct.pack_into("<16sHHIIIIIHHHHHH", payload, 0, b"\x7fELF\x01\x01\x01",
                         2, 243, 1, 0x80000004, 52, 0, 0, 52, 32, 2, 0, 0, 0)
        struct.pack_into("<IIIIIIII", payload, 52, 1, 116, 0x80000000, 0x1000, 8, 9, 5, 4)
        struct.pack_into("<IIIIIIII", payload, 84, 1, 132, 0x80000010, 0x1010, 3, 5, 6, 4)
        payload[116:124], payload[132:135] = b"abcdefgh", b"ABC"
        sparse = self.cwd / "sparse-fixture.elf"
        sparse.write_bytes(payload)
        image, sparse_meta = load_elf(sparse)
        check(image == b"abcdefgh" + bytes(8) + b"ABC" + bytes(5)
              and sparse_meta["entry_load_address"] == 0x1004
              and sparse_meta["entry_virtual"] == 0x80000004, "sparse load image mapping failed")
        bad = self.cwd / "truncated-fixture.elf"
        bad.write_bytes(payload[:-1])
        self.command("reject-truncated-elf", [sys.executable, ROOT / "tools/program_image.py",
                     bad, self.cwd / "invalid"], marker="invalid PT_LOAD segment", negative=True)
        (self.cwd / "image-verification.json").write_text(json.dumps({
            "sample_bytes": len(expected), "sample_sha256": hashlib.sha256(expected).hexdigest(),
            "formats_equal": True, "sparse_fixture": sparse_meta,
        }, indent=2) + "\n")

    def fpga(self):
        bin_dir = os.environ.get("LLJYD_VIVADO_BIN")
        if not bin_dir:
            raise MissingTool("LLJYD_VIVADO_BIN is unset")
        bin_dir = Path(bin_dir)
        def tool(name):
            return require(bin_dir / f"{name}.bat")

        # Check independent Vivado and XSIM flows even if either one fails.
        failures = []
        try:
            self.command("xvlog-console", [tool("xvlog"), "-sv", SOURCE / "counter_types.sv",
                                   SOURCE / "env_counter.sv", SOURCE / "xsim_tb.sv"])
            self.command("xelab-console", [tool("xelab"), "xsim_tb", "-debug", "typical",
                                   "-s", "smoke_snapshot"])
            self.command("xsim-console", [tool("xsim"), "smoke_snapshot", "-runall"],
                         marker="LLJYD_XSIM_SMOKE_PASS")
            check(require(self.cwd / "xsim_counter.vcd").stat().st_size > 50, "empty XSIM VCD")
        except (RuntimeError, OSError, subprocess.SubprocessError) as error:
            failures.append(str(error))
        try:
            self.command("vivado-console", [tool("vivado"), "-mode", "batch", "-source",
                                    SOURCE / "vivado_smoke.tcl", "-tclargs", SOURCE, self.part],
                         marker=f"LLJYD_VIVADO_ROUTE_PASS {self.part}", timeout=420)
            for report in ("timing_summary.rpt", "utilization.rpt", "route_status.rpt",
                           "installed_parts.txt", "counter-routed.dcp"):
                require(self.cwd / report)
            route = (self.cwd / "route_status.rpt").read_text(errors="replace")
            check(re.search(r"# of nets with routing errors[ .:]+0\b", route, re.IGNORECASE),
                  "route report lacks zero routing errors")
        except (RuntimeError, OSError, subprocess.SubprocessError) as error:
            failures.append(str(error))
        check(not failures, "; ".join(failures))

    def negative(self):
        obj = self.path / "ENV-001" / "obj_dir" / "Vcounter_tb"
        binary = obj.with_suffix(".exe") if obj.with_suffix(".exe").is_file() else obj
        self.command("rtl-expected-failure", [require(binary), "--inject-error"],
                     marker="LLJYD_EXPECTED_ASSERTION", negative=True)
        self.command("python-positive", [sys.executable, "-c", "print('LLJYD_HARNESS_PASS')"],
                     marker="LLJYD_HARNESS_PASS")
        self.command("python-expected-failure", [sys.executable, "-c",
                     "raise SystemExit('LLJYD_EXPECTED_NONZERO')"],
                     marker="LLJYD_EXPECTED_NONZERO", negative=True)

    def software(self):
        script = shlex.quote(posix_path(SOURCE / "software_smoke.sh"))
        failures = []
        for target in ("rtthread", "coremark"):
            try:
                self.bash(target, f"bash {script} {target}", timeout=420)
            except (RuntimeError, OSError, subprocess.SubprocessError) as error:
                failures.append(str(error))
        check(not failures, "; ".join(failures))
        core = require(self.cwd / "coremark-build/bin/core.exe")
        metadata = write_images(core, self.cwd / "coremark-image")
        check(metadata["entry_load_address"] > metadata["base_address"],
              "CoreMark ELF entry did not resolve inside the image")

    def tools(self):
        bin_dir = MSYS / "ucrt64/bin"
        def tool(name):
            return require(bin_dir / f"{name}.exe")

        for name in ("gcc", "g++", "cmake", "ninja", "yosys", "z3"):
            self.command(name + "-version", [tool(name), "--version"])
        self.command("make-version", [require(MSYS / "usr/bin/make.exe"), "--version"])
        self.command("cmake-configure", [tool("cmake"), "-G", "Ninja", "-S",
                     SOURCE / "host_build", "-B", "host", f"-DCMAKE_MAKE_PROGRAM={tool('ninja')}",
                     f"-DCMAKE_C_COMPILER={tool('gcc')}", f"-DCMAKE_CXX_COMPILER={tool('g++')}"])
        self.command("cmake-build", [tool("cmake"), "--build", "host"])
        self.command("host-c-cpp", [require(self.cwd / "host/host_smoke.exe")],
                     marker="LLJYD_HOST_BUILD_PASS")
        self.command("iverilog-version", [tool("iverilog"), "-V"])
        self.command("iverilog-compile", [tool("iverilog"), "-g2012", "-s", "xsim_tb", "-o",
                     "icarus.vvp", SOURCE / "counter_types.sv", SOURCE / "env_counter.sv",
                     SOURCE / "xsim_tb.sv"])
        self.command("iverilog-sim", [tool("vvp"), "icarus.vvp"], marker="LLJYD_XSIM_SMOKE_PASS")
        yosys_source = (SOURCE / "aux_comb.v").as_posix()
        self.command("yosys-synth", [tool("yosys"), "-Q", "-p",
                     f'read_verilog "{yosys_source}"; synth -top aux_comb; check -assert; write_json aux.json'])
        netlist = json.loads(require(self.cwd / "aux.json").read_text())
        check(bool(netlist["modules"]["aux_comb"]["cells"]), "Yosys netlist is empty")
        proof = self.cwd / "aux.smt2"
        proof.write_text("(set-logic QF_BV)\n(declare-const x (_ BitVec 8))\n"
                         "(assert (distinct (bvadd x #x00) x))\n(check-sat)\n")
        result = self.command("z3-unsat", [tool("z3"), proof], marker="unsat")
        check(result.strip() == "unsat", f"unexpected Z3 result {result!r}")
        dts = shlex.quote(posix_path(SOURCE / "aux_soc.dts"))
        self.bash("dtc-version", "dtc --version")
        self.bash("dtc-roundtrip", f"dtc -I dts -O dtb -o aux_soc.dtb {dts} && "
                  "dtc -I dtb -O dts -o aux_soc-roundtrip.dts aux_soc.dtb")
        check('compatible = "lljyd,environment-smoke";' in
              (self.cwd / "aux_soc-roundtrip.dts").read_text(), "DTC lost compatible property")

    def test(self, name, check_case):
        self.cwd = self.path / name
        self.cwd.mkdir()
        self.commands = []
        start = time.monotonic()
        result = {"status": "PASS", "commands": self.commands}
        try:
            check_case()
        except MissingTool as error:
            result.update(status="BLOCKED", detail=str(error))
        except (RuntimeError, OSError, ValueError, subprocess.SubprocessError) as error:
            result.update(status="FAIL", detail=str(error))
        result["elapsed_s"] = round(time.monotonic() - start, 3)
        self.results[name] = result
        (self.path / "results.json").write_text(json.dumps(self.results, indent=2) + "\n",
                                               encoding="utf-8")
        print(name, result["status"], result.get("detail", ""), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True)
    parser.add_argument("--part", required=True)
    parser.add_argument("--test", action="append")
    args = parser.parse_args()
    if args.run in (".", "..") or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", args.run):
        parser.error("invalid run name")
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    if ARTIFACTS.resolve() != ARTIFACTS:
        parser.error("artifact directory points outside the expected path")
    path = ARTIFACTS / args.run
    path.mkdir()
    smoke = Smoke(path, args.part)
    cases = {
        "ENV-001": smoke.rtl, "ENV-002": smoke.compile, "ENV-003": smoke.spike,
        "ENV-004": smoke.float_reference, "ENV-005": smoke.images, "ENV-006": smoke.fpga,
        "ENV-007": smoke.negative, "SOFTWARE": smoke.software, "TOOLS": smoke.tools,
    }
    selection = set(args.test or cases)
    if not selection <= cases.keys():
        parser.error("unknown test")
    dependencies = {"ENV-003": "ENV-002", "ENV-005": "ENV-002", "ENV-007": "ENV-001"}
    selection.update(dependencies[test] for test in dependencies.keys() & selection)
    for name, case in cases.items():
        if name in selection:
            smoke.test(name, case)
    return any(result["status"] != "PASS" for result in smoke.results.values())


if __name__ == "__main__":
    sys.exit(main())
