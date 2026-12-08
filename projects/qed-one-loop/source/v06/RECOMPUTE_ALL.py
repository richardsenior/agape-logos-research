from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-evaluation", action="store_true")
    parser.add_argument("--keep-workspace", action="store_true")
    args = parser.parse_args()

    temporary = tempfile.mkdtemp(prefix="relational_qed_v06_recompute_")
    workspace = Path(temporary) / ROOT.name
    shutil.copytree(
        ROOT,
        workspace,
        ignore=shutil.ignore_patterns("results", "evaluation", "holdout", "MANIFEST_SHA256.txt", "VALIDATION_LOG.txt", "__pycache__", ".pytest_cache"),
    )
    (workspace / "results").mkdir()
    (workspace / "evaluation" / "targets").mkdir(parents=True)
    (workspace / "holdout" / "training").mkdir(parents=True)
    (workspace / "holdout" / "inputs").mkdir(parents=True)
    (workspace / "holdout" / "predictions").mkdir(parents=True)

    command = [sys.executable, "-m", "src.relational_qed_v06_gate", "--root", str(workspace)]
    if args.no_evaluation:
        command.append("--no-evaluation")
    subprocess.run(command, cwd=workspace, check=True)

    if args.no_evaluation:
        result = json.loads((workspace / "results" / "runtime_only_summary.json").read_text())
        print(json.dumps(result, indent=2, ensure_ascii=False))
        print("PASS_RECOMPUTE_RUNTIME_ONLY")
    else:
        original = json.loads((ROOT / "results" / "summary.json").read_text())
        rebuilt = json.loads((workspace / "results" / "summary.json").read_text())
        keys = ["status", "runtime_gates", "scientific_hypotheses", "primary", "external_zeta_holdout"]
        if {key: original[key] for key in keys} != {key: rebuilt[key] for key in keys}:
            print("RECOMPUTE_MISMATCH")
            return 1
        print("PASS_RECOMPUTE_MATCH")

    if args.keep_workspace:
        print(f"workspace: {workspace}")
    else:
        shutil.rmtree(Path(temporary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
