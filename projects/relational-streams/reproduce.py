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

import hashlib
p=argparse.ArgumentParser();p.add_argument('--full',action='store_true');args=p.parse_args()
source=ROOT/'source/v029e'
run([sys.executable,str(ROOT/'audit/audit_controls.py'),'--source',str(source),'--output',str(RUNS/'quick_check.json')])
check=json.loads((RUNS/'quick_check.json').read_text())
assert all(check['checks'].values())
print(json.dumps({'all_checks':True,'interventions':len(check['results'])}))
if args.full:
    dest=fresh_source(source,'full_v029e')
    target=dest/'protocol/PREDICTIONS_RERUN.json'
    print(run([sys.executable,'evaluate_blind_challenge.py','--challenge','public/CHALLENGE.json','--output',str(target)],cwd=dest).strip())
    expected=(dest/'results/PREDICTIONS.json').read_bytes()
    actual=target.read_bytes()
    result={'byte_identical_to_archived':actual==expected,'world_count':24,'sha256':hashlib.sha256(actual).hexdigest()}
    save('full_check.json',result)
    assert result['byte_identical_to_archived']
    print(json.dumps(result))
