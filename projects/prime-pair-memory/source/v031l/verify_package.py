#!/usr/bin/env python3
from pathlib import Path
import csv,hashlib,json,sys
ROOT=Path(__file__).resolve().parent
checks=[]
def ck(name,ok): checks.append((name,bool(ok)))
required=['README_PL.md','REPORT_PL.md','RESULTS_AT_A_GLANCE_PL.md','CLAIM_BOUNDARY_PL.md','REFERENCES.md','VERSION.txt','GATE_MANIFEST.json','run_gate.py','tests/test_gate.py','results/FINAL_STATUS.json','results/METRICS.json','results/PROOF_LEDGER.csv','results/TOPOLOGICAL_FILLING_SUMMARY.json','figures/MONTAGE.png','data/SCREW_BOUNDARY_FILLING_DATA.npz','MANIFEST_SHA256.csv']
for rel in required:
    p=ROOT/rel; ck('required:'+rel,p.exists() and p.stat().st_size>0)
status=json.loads((ROOT/'results/FINAL_STATUS.json').read_text(encoding='utf-8'))
ck('honest_RH_status',status.get('RH_PROVED') is False)
ck('version',status.get('version')=='v0.31L')
ck('next_gate',str(status.get('next_gate','')).endswith('v0.31M'))
pt=(ROOT/'results/PYTEST_OUTPUT.txt').read_text(encoding='utf-8') if (ROOT/'results/PYTEST_OUTPUT.txt').exists() else ''
ck('pytest_passed','30 passed' in pt and '\nFAILED ' not in pt)
with (ROOT/'MANIFEST_SHA256.csv').open(encoding='utf-8') as f:
    rows=list(csv.DictReader(f))
for r in rows:
    p=ROOT/r['path']; ck('exists:'+r['path'],p.exists())
    if p.exists():
        ck('size:'+r['path'],p.stat().st_size==int(r['size']))
        ck('hash:'+r['path'],hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256'])
passed=sum(ok for _,ok in checks); failed=len(checks)-passed
lines=['# Weryfikacja pakietu V0.31L','',f'PASS: {passed}',f'FAIL: {failed}','']
lines += [f"[{'PASS' if ok else 'FAIL'}] {name}" for name,ok in checks]
lines += ['','Granica roszczenia:','RH_PROVED = false']
(ROOT/'WERYFIKACJA_PAKIETU.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print('\n'.join(lines[:12])); sys.exit(1 if failed else 0)
