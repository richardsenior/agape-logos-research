from pathlib import Path
from src.io_utils import read_json

ROOT = Path(__file__).resolve().parent
summary = read_json(ROOT / "results/gate_summary.json")
print(summary["verdict"])
print(f"{summary['passed']}/{summary['total']} PASS")
raise SystemExit(0 if summary["pass"] else 1)
