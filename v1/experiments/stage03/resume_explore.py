"""Resume an interrupted Explore run on its optimized netlist and keep Default intact."""
import hashlib
import os
import subprocess
import sys
import time
from pathlib import Path

base = Path(__file__).resolve().parent
root = base.parents[1] / "artifacts/stage03/r1"
cases = {"cut3": ("09", 5), "queue": ("09", 4),
         "poc-07/bank2": ("07", 6), "poc-08/impl2": ("08", 1)}
case = sys.argv[1]
number, count = cases[case]
batch = root / case
single = number == "08"
work = batch / "v0" if single else batch
checkpoint = work / "optimized.dcp"
log = batch / "console.log"
prior = log.read_bytes()
variants = " ".join(map(str, range(count)))
if (batch / "done.txt").exists() or (work / "Explore/routed.dcp").exists():
    raise FileExistsError(work)
if not (work / "Default/routed.dcp").exists() or f"ROUTED {number} {variants} Default".encode() not in prior:
    raise ValueError("Incomplete Default")
if (batch / "sources.sha256").exists():
    for line in (batch / "sources.sha256").read_text().splitlines():
        digest, filename = line.split(" ", 1)
        assert hashlib.sha256((base / filename).read_bytes()).hexdigest() == digest.lower()

# Extract the same implementation and reporting commands used by the original flow.
flow = (base / ("route.tcl" if single else "bank.tcl")).read_text()
body = flow[flow.index("file mkdir $strategy"):flow.index("cd ..")]
resume = work / "resume_explore.tcl"
resume.write_text(f"""set_param general.maxThreads 4
set number {number}
set variants {{{variants}}}
set v 0
set strategy Explore
open_checkpoint optimized.dcp
{body}
puts "BATCH_DONE"
""")
os.environ.update(TEMP=str(work), TMP=str(work))
argv = [str(Path(os.environ["LLJYD_VIVADO_BIN"]) / "vivado.bat"), "-mode", "batch",
        "-journal", "resume.jou", "-log", "resume.log", "-source", resume.name]
start = time.monotonic()
with (batch / "explore-resume.log").open("xb") as output:
    rc = subprocess.run(argv, cwd=work, stdout=output, stderr=output).returncode
elapsed = time.monotonic() - start
result = (batch / "explore-resume.log").read_bytes()
if rc or b"BATCH_DONE" not in result or f"ROUTED {number} {variants} Explore".encode() not in result:
    raise RuntimeError((rc, result[-500:]))
assert (work / "Explore/routed.dcp").stat().st_size > 0
assert prior == log.read_bytes()
with log.open("ab") as output:
    output.write(b"\n--- Explore resumed from optimized.dcp ---\n" + result)
(batch / "done.txt").write_text(f"Explore resume exit {rc} elapsed {elapsed:.2f} optimized_sha256 {hashlib.sha256(checkpoint.read_bytes()).hexdigest()}")
print(case, rc, elapsed)
