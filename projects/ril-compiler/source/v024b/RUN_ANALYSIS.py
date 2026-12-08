from pathlib import Path
from src.experiments import run_all

ROOT = Path(__file__).resolve().parent
bundle = run_all(ROOT)
print(bundle["summary"]["verdict"])
print(f"gate={bundle['gate_summary']['passed']}/{bundle['gate_summary']['total']}")
print(f"controls={bundle['control_summary']['passed']}/{bundle['control_summary']['total']}")
print(f"obligations={bundle['obligation_summary']['passed']}/{bundle['obligation_summary']['total']}")
