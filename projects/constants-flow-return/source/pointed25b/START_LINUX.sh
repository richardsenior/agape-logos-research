#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python RUN_TESTS.py
python RUN_GATE.py
python BUILD_MANIFEST.py
