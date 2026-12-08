$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
python RUN_TESTS.py
python RUN_GATE.py
python BUILD_MANIFEST.py
