from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent
verdict = ROOT / "outputs" / "current_run" / "FINAL_VERDICT.txt"
report = ROOT / "REPORT_PL.md"
if verdict.exists():
    print(verdict.read_text(encoding="utf-8"), end="")
else:
    print("Brak wyniku. Uruchom RUN_GATE.py")
print(f"REPORT={report}")
