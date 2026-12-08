from __future__ import annotations
import subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
STEPS=[
 'PREPARE_DATA.py','RUN_FORMAL_CERTIFICATES.py','RUN_MEASURED_AUDIT.py',
 'RUN_CONTROLS.py','CHECK_DETERMINISM.py','RUN_GATE.py','CREATE_REPORT_ASSETS.py',
]
for step in STEPS:
    print(f'== {step} ==',flush=True)
    subprocess.run([sys.executable,str(ROOT/step)],cwd=ROOT,check=True)
subprocess.run([sys.executable,'-m','pytest','-q'],cwd=ROOT,check=True)
subprocess.run([sys.executable,str(ROOT/'BUILD_MANIFEST.py')],cwd=ROOT,check=True)
