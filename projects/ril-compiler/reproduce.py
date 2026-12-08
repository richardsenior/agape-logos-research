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

p=argparse.ArgumentParser();p.add_argument('--full',action='store_true');args=p.parse_args()
print(run([sys.executable,str(ROOT/'audit/checks.py')]).strip())
if args.full:
    dest=fresh_source(ROOT/'source/v024b','full_v024b')
    print(run([sys.executable,'RECOMPUTE_ALL.py'],cwd=dest))
