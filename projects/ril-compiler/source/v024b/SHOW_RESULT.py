from pathlib import Path
from src.io_utils import read_json

ROOT = Path(__file__).resolve().parent
summary = read_json(ROOT / "results/summary.json")
empirical = read_json(ROOT / "results/empirical_transfer.json")
print(summary["verdict"])
print("common mechanism:", empirical["mechanism_verdict"])
for name, result in empirical["results"].items():
    print(f"{name}: {result['classification']} | pass={result['mechanism_transfer_pass']}")
