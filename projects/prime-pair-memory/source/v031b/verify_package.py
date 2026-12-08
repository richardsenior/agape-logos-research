#!/usr/bin/env python3
from __future__ import annotations

import csv
import hashlib
import json
import py_compile
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent

REQUIRED = [
    "README_PL.md",
    "REPORT_PL.md",
    "RESULTS_AT_A_GLANCE_PL.md",
    "REFERENCES.md",
    "VERSION.txt",
    "requirements.txt",
    "GATE_MANIFEST.json",
    "MANIFEST_SHA256.csv",
    "run_gate.py",
    "tests/test_gate.py",
    "results/FINAL_STATUS.json",
    "results/BRUN_LAYER_SUMMARY.json",
    "results/BRUN_LOG_BED_DERIVATIVE_ENERGY.csv",
    "results/FIXED_GAP_RECIPROCAL_LAYERS.csv",
    "results/INTERGATE_HANDLE_SUMMARY.json",
    "results/NAIVE_INTERGATE_PASSIVITY.json",
    "results/TRACE_CLASS_SANDWICH.json",
    "results/XI_TWIN_PORT_IDENTITY.json",
    "results/XI_INNER_GRID_SUMMARY.csv",
    "results/HERMITE_BIEHLER_CONTROLS.json",
    "figures/01_BRUN_BED_VS_DERIVATIVE.svg",
    "figures/02_DERIVATIVE_ENERGY_BY_SIGMA.svg",
    "figures/03_XI_INNER_REFLECTION_GRID.svg",
    "figures/04_INTERGATE_ECHO_AND_GAIN.svg",
    "figures/05_FIXED_GAP_COMPACT_LAYERS.svg",
    "figures/06_NAIVE_PASSIVITY_NO_GO.svg",
]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


checks: list[tuple[str, bool]] = []
for rel in REQUIRED:
    checks.append((f"plik istnieje: {rel}", (ROOT / rel).is_file()))

for rel in ("run_gate.py", "tests/test_gate.py", "verify_package.py"):
    py_compile.compile(str(ROOT / rel), doraise=True)
    checks.append((f"składnia Python: {rel}", True))

for rel in (
    "GATE_MANIFEST.json",
    "results/FINAL_STATUS.json",
    "results/BRUN_LAYER_SUMMARY.json",
    "results/INTERGATE_HANDLE_SUMMARY.json",
    "results/NAIVE_INTERGATE_PASSIVITY.json",
    "results/TRACE_CLASS_SANDWICH.json",
    "results/XI_TWIN_PORT_IDENTITY.json",
    "results/HERMITE_BIEHLER_CONTROLS.json",
):
    json.loads((ROOT / rel).read_text(encoding="utf-8"))
    checks.append((f"JSON poprawny: {rel}", True))

for rel in (
    "figures/01_BRUN_BED_VS_DERIVATIVE.svg",
    "figures/02_DERIVATIVE_ENERGY_BY_SIGMA.svg",
    "figures/03_XI_INNER_REFLECTION_GRID.svg",
    "figures/04_INTERGATE_ECHO_AND_GAIN.svg",
    "figures/05_FIXED_GAP_COMPACT_LAYERS.svg",
    "figures/06_NAIVE_PASSIVITY_NO_GO.svg",
):
    ET.parse(ROOT / rel)
    checks.append((f"SVG poprawny: {rel}", True))

for rel in ("REPORT_PL.md", "README_PL.md", "RESULTS_AT_A_GLANCE_PL.md"):
    text = (ROOT / rel).read_text(encoding="utf-8")
    checks.append((f"brak znaków TAB w {rel}", "\t" not in text))
    checks.append((f"uczciwy status w {rel}", "RH_PROVED = false" in text))

final = json.loads((ROOT / "results/FINAL_STATUS.json").read_text(encoding="utf-8"))
checks.append(("uczciwy status RH_PROVED=false", final["RH_PROVED"] is False))
checks.append(("dokładny port xi±xi'", "PASS_EXACT_XI_PLUS_MINUS_DERIVATIVE_TWO_PORT" in final["verdicts"]))
checks.append(("no-go zwartości", "NO_GO_COMPACTNESS_AND_REFLECTION_SYMMETRY_ALONE_IMPLY_RH" in final["verdicts"]))
checks.append(("otwarta minimalna koligacja", "OPEN_MINIMAL_PASSIVE_COLLIGATION_WITH_NO_DARK_SECTOR" in final["verdicts"]))

with (ROOT / "MANIFEST_SHA256.csv").open(encoding="utf-8", newline="") as fh:
    manifest_rows = list(csv.DictReader(fh))
manifest_ok = True
for row in manifest_rows:
    path = ROOT / row["path"]
    if not path.is_file() or sha256(path) != row["sha256"]:
        manifest_ok = False
        break
checks.append(("manifest SHA-256 zgodny", manifest_ok))

proc = subprocess.run(
    [sys.executable, "-m", "pytest", "-q"],
    cwd=ROOT,
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    text=True,
)
checks.append(("pytest", proc.returncode == 0))
(ROOT / "results" / "PYTEST_OUTPUT.txt").write_text(proc.stdout, encoding="utf-8")

passed = sum(ok for _, ok in checks)
lines = ["WERYFIKACJA PAKIETU v0.31B", ""]
for label, ok in checks:
    lines.append(f"[{'PASS' if ok else 'FAIL'}] {label}")
lines += ["", f"WYNIK: {passed}/{len(checks)} PASS"]
(ROOT / "WERYFIKACJA_PAKIETU.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
print(lines[-1])
if passed != len(checks):
    print(proc.stdout)
    raise SystemExit(1)
