from pathlib import Path
import argparse, json, shutil, subprocess, sys
ROOT=Path(__file__).resolve().parent
RUNS=ROOT/'runs'
RUNS.mkdir(exist_ok=True)
def run(command,cwd=None):
    result=subprocess.run(command,cwd=cwd or ROOT,check=True,capture_output=True,text=True)
    return result.stdout
def save(name,value):
    p=RUNS/name;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
    return p
def fresh_source(src,tag):
    dst=RUNS/tag
    if dst.exists(): shutil.rmtree(dst)
    shutil.copytree(src,dst,ignore=shutil.ignore_patterns('__pycache__','.pytest_cache'))
    return dst

from collections import Counter
sys.path.insert(0,str(ROOT/'source/v003/src'))
from rnql_grounded_operator_induction.report import build_report
from rnql_grounded_operator_induction.canonical import thaw
from rnql_grounded_operator_induction.gate import all_decisions
from rnql_grounded_operator_induction.book_bridge import round_trip
report=thaw(build_report())
decisions=all_decisions()
counts=Counter(str(d.status.value) for d in decisions)
bridge=thaw(round_trip('What is the difference between A and B?'))
historical=json.loads((ROOT/'source/v003/sources/user_run/full_ud_2_18_results_v0_2_1.json').read_text())
result={'scope':'Recompute the frozen semantic gate and controlled-language roundtrip. Full UD corpus is NOT rerun.',
        'promotion_counts':dict(counts),'candidate_count':len(decisions),'gate_report':report,'controlled_english':bridge}
save('quick_check.json',result)
assert len(decisions)==12
assert counts.get('PASS',0)==0 and counts.get('ROUTE',0)==7 and counts.get('BLOCK',0)==5
assert bridge['status']=='PASS' and bridge['execution']['status']=='PASS'
print(json.dumps({'candidate_count':12,'promotion_counts':dict(counts),'controlled_language_executed':True}))
