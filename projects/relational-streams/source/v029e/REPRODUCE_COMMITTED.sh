#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
PYTHONPATH=. python evaluate_blind_challenge.py --challenge public/CHALLENGE.json --output protocol/PREDICTIONS_RERUN.json
cmp results/PREDICTIONS.json protocol/PREDICTIONS_RERUN.json
(cd tests && PYTHONPATH=.. python run_tests.py)
PYTHONPATH=. python unblind_and_score.py
MPLBACKEND=Agg PYTHONPATH=. python compile_results.py
python VERIFY_PACKAGE.py
