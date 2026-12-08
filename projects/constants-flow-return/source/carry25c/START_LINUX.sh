#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python VERIFY_PROTOCOL.py
python RUN_TESTS.py
python RUN_GATE.py
python RUN_CONTROLS.py
python BUILD_MANIFEST.py
python VERIFY_MANIFEST.py
