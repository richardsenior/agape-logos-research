from pathlib import Path
import json
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
completed = subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=ROOT, text=True, capture_output=True)
print(completed.stdout, end="")
if completed.stderr:
    print(completed.stderr, end="", file=sys.stderr)
match = re.search(r"(?P<passed>\d+) passed(?:, (?P<failed>\d+) failed)?", completed.stdout)
summary = {
    "returncode": completed.returncode,
    "stdout_tail": completed.stdout.strip().splitlines()[-5:],
    "passed": int(match.group("passed")) if match else None,
    "failed": int(match.group("failed") or 0) if match else None,
    "pass": completed.returncode == 0,
}
(ROOT / "results/test_summary.json").write_text(json.dumps(summary, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
(ROOT / "logs/RUN_TESTS.log").write_text(completed.stdout + completed.stderr, encoding="utf-8")
raise SystemExit(completed.returncode)
