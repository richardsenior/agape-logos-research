from pathlib import Path

ROOT = Path(__file__).resolve().parent
path = ROOT / "outputs" / "current_run" / "FINAL_VERDICT.txt"
if not path.exists():
    raise SystemExit("Run RUN_GATE.py first")
print(path.read_text(encoding="utf-8"), end="")
