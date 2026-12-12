"""Validate planning records without starting RTL work. Run with -B."""
from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
DOCS = ROOT / "v1/docs/planning"
REPORTS = ROOT / "v1/reports/planning"
SHARED = ROOT / "shared"
EXPECTED = """
REQUIREMENTS_TRACEABILITY_MATRIX TECHNOLOGY_RESEARCH ARCHITECTURE_TRADEOFF
SYSTEM_ARCHITECTURE CPU_MICROARCHITECTURE FPU_ARCHITECTURE MEMORY_SUBSYSTEM
INTERFACE_SPECIFICATION INNOVATION_ANALYSIS PERFORMANCE_TARGETS LINUX_READINESS
COMPETITION_PROFILES VERIFICATION_PLAN STAGE03_POC_PLAN DEVELOPMENT_ROADMAP RISK_REGISTER
""".split()


def check(cond, why):
    if not cond:
        raise ValueError(why)


def read(path):
    return path.read_text(encoding="utf-8")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate():
    files = [DOCS / (name + ".md") for name in EXPECTED]
    files += [REPORTS / (name + ".md") for name in ("STAGE02_HANDOFF", "STAGE02_REVIEW_SUMMARY")]
    for path in files:
        check(len(read(path)) > 500, path.name)
    other = [ROOT / n for n in ("README.md", "guide.md", "AI-chat-memory/INDEX.md",
                                 "AI-interaction-memory/INDEX.md")]
    for d in (REPORTS, SHARED, ROOT / "AI-problem/problem", ROOT / "AI-problem/decision",
              ROOT / "AI-interaction-memory/codex", ROOT / "AI-interaction-memory/tool-flow"):
        other.extend(d.glob("*.md"))
    markdown = set(files + other)
    links = graphs = 0
    for path in sorted(markdown):
        s = read(path)
        check(s.count("```") % 2 == 0, path)
        graphs += s.count("```mermaid")
        for link in re.findall(r"\]\(([^)]+)\)", s):
            if link.startswith(("https://", "http://", "#")):
                continue
            dest = (path.parent / link.split("#")[0]).resolve()
            check(dest.is_relative_to(ROOT) and dest.is_file(), (path.name, link))
            links += 1
        cols = None
        for line in s.splitlines():
            if line.startswith("|"):
                cols = cols or line.count("|")
                check(line.count("|") == cols, (path.name, line[:60]))
            else:
                cols = None
    trace = read(files[0])
    rows = re.findall(r"^\|([GPRNUE]\d\d)\|", trace, re.M)
    check(len(rows) == len(set(rows)) == 32, rows)
    check(len(re.findall(r"^\|N03[a-i]\|", trace, re.M)) == 9, "load identifiers")
    for prefix, n in (("G", 8), ("P", 5), ("R", 8), ("N", 7), ("U", 3), ("E", 1)):
        check(all(f"{prefix}{i:02d}" in rows for i in range(1, n+1)), prefix)
    check(graphs >= 6, "diagram sources")
    verify = read(DOCS / "VERIFICATION_PLAN.md")
    check(len(set(re.findall(r"^\|(V\d\d)\|", verify, re.M))) == 13, "V matrix")
    plan = read(DOCS / "STAGE03_POC_PLAN.md")
    for i in range(1, 9):
        block = plan.split(f"## POC-{i:02d} ")[1].split("\n## ")[0]
        for token in (f"poc-{i:02d}", str(20300+i), "假设", "证据", "门槛"):
            check(token in block, (i, token))
    state, cp, version = [json.loads(read(SHARED / (x + ".json"))) for x in
                          ("PROJECT_STATE", "CONTEXT_CHECKPOINT", "VERSION_STATE")]
    check(state["latest_context_checkpoint"] == cp["checkpoint_id"], "checkpoint")
    for key in ("project_id", "branch", "active_version", "current_stage", "open_ai_problems"):
        check(state[key] == cp[key], key)
    check(state["active_version"] == version["highest_version"] == version["active_version"] == "v1",
          "version boundary")
    table = read(SHARED / "PLANNING_PROBLEMS.md")
    for pid in cp["open_ai_problems"]:
        path, = (ROOT / "AI-problem/problem").glob(pid + "__*.md")
        normalized = hashlib.sha256(read(path).encode("utf-8")).hexdigest()
        check(normalized in table, pid)
    summary = json.loads(read(REPORTS / "WORKLOAD_STATIC.json"))
    check(len(summary["selected"]) == 9, "missing workload")
    for name, before in summary["before_explicit_SP"].items():
        after = summary["selected"][name]
        check(before["fp"] == 0 and before["soft_df_sites"] > 0 and
              after["fma"] > 0 and after["soft_df_sites"] == 0, name)
    actual = subprocess.check_output([sys.executable, "-B", str(Path(__file__).with_name("bounds.py"))])
    check(json.loads(actual) == json.loads(read(REPORTS / "BOUNDS.json")), "math probe")
    if "--local" in sys.argv:
        env = json.loads(read(ROOT / "v1/reports/environment/RUN_EVIDENCE.json"))
        base = ROOT / env["local_artifact_directory"]
        for name, expected in env["sha256_relative_to_artifact_directory"].items():
            check(digest(base / name) == expected, name)
        print("Stage 01 local hash matches:", len(env["sha256_relative_to_artifact_directory"]))
    print(f"18 deliverables, {len(markdown)} markdown files, {links} local links, {graphs} Mermaid blocks")
    print(f"{len(rows)} rules + 9 workload rows, 13 verification rows, 8 POC specifications")
    print(f"{len(cp['open_ai_problems'])} problem hashes matched, score and digit probes reproduced")
    print("PLANNING_RECORDS_OK (structural and arithmetic checks only)")


if __name__ == "__main__":
    validate()
