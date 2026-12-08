from pathlib import Path
from src.experiments import run_all
from src.io_utils import sha256_file, write_json

ROOT = Path(__file__).resolve().parent
tracked = [
    "compiled/formal_reference_d4.compiled.json",
    "compiled/formal_opaque_exact.compiled.json",
    "compiled/formal_opaque_near_miss.compiled.json",
    "compiled/eeg_source.compiled.json",
    "compiled/protein_target.compiled.json",
    "compiled/water_target.compiled.json",
    "results/compiler_receipts.json",
    "results/formal_blind_audit.json",
    "results/runtime_conformance.json",
    "results/empirical_transfer.json",
    "results/gate_matrix.csv",
    "results/control_matrix.csv",
    "results/obligation_matrix.csv",
    "results/conformance_ladder.json",
    "results/theorem_status.csv",
    "results/summary.json",
    "results/final_verdict.txt",
]
run_all(ROOT)
first = {item: sha256_file(ROOT / item) for item in tracked}
run_all(ROOT)
second = {item: sha256_file(ROOT / item) for item in tracked}
rows = [{"path": item, "first_sha256": first[item], "second_sha256": second[item], "identical": first[item] == second[item]} for item in tracked]
certificate = {"pass": all(row["identical"] for row in rows), "identical": sum(row["identical"] for row in rows), "total": len(rows), "rows": rows}
write_json(ROOT / "results/determinism_certificate.json", certificate)
print(f"determinism={certificate['identical']}/{certificate['total']}")
raise SystemExit(0 if certificate["pass"] else 1)
