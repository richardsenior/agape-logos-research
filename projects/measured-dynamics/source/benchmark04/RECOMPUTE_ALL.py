from __future__ import annotations
import subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
steps=[
 ['src/benchmark_data.py'],
 ['RUN_ONE_DEVELOPMENT.py','silverbox'],
 ['RUN_ONE_DEVELOPMENT.py','cascaded_tanks'],
 ['RUN_ONE_DEVELOPMENT.py','bouc_wen_control'],
 ['COMBINE_DEVELOPMENT.py'],
 ['RUN_SEALED_TEST.py'],
 ['RUN_POSTHOC_AUDIT.py'],
 ['CREATE_REPORT_ASSETS.py'],
 ['CHECK_DETERMINISM.py'],
 ['RUN_GATE.py'],
]
logdir=ROOT/'logs'; logdir.mkdir(exist_ok=True)
with (logdir/'recompute_all.log').open('w',encoding='utf-8') as log:
 for args in steps:
  cmd=[sys.executable,*args]
  t=time.time(); print('===',' '.join(args),'===',flush=True); log.write(f"=== {' '.join(args)} ===\n")
  p=subprocess.run(cmd,cwd=ROOT,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
  log.write(p.stdout); log.write(f"\nexit={p.returncode} elapsed={time.time()-t:.3f}s\n")
  print(p.stdout[-2000:],flush=True)
  if p.returncode:
   raise SystemExit(p.returncode)
print('RECOMPUTE_ALL PASS')
