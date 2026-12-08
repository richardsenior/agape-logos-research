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

p=argparse.ArgumentParser();p.add_argument('--version',choices=['0.8','0.9'],default='0.9');p.add_argument('--full',action='store_true');args=p.parse_args()
if not args.full:
    sys.path.insert(0,str(ROOT/'source/v008/src'))
    sys.path.insert(0,str(ROOT/'source/v009/src'))
    from rnql_developmental_motor_trace_learner.group import verify_hidden_witness
    from rnql_developmental_local_zero_fiber_learner.contextual import _delta_order
    witness=verify_hidden_witness()
    periods=[_delta_order(d,(3,4,5)) for d in [(1,0,0),(1,1,0)]]
    assert witness['normal_form_count']==625
    assert periods==[3,12]
    result={'scope':'Fast import/algebra smoke check. Does not rerun full state/action inference.',
            'group_witness':witness,'contextual_delta_periods':periods,'all_checks':True}
    save('quick_check.json',result)
    print(json.dumps({'all_checks':True,'normal_form_count':625,'delta_periods':periods}))
    raise SystemExit(0)
ver='v008' if args.version=='0.8' else 'v009'
source=ROOT/'source'/ver
sys.path.insert(0,str(source/'src'))
if args.version=='0.9':
    from rnql_developmental_local_zero_fiber_learner.report import build_report
    from rnql_developmental_local_zero_fiber_learner.serialization import plain
    result=plain(build_report(source))
else:
    from rnql_developmental_motor_trace_learner.report import build_report
    from rnql_developmental_motor_trace_learner.serialization import plain
    result=plain(build_report())
save('witness_'+ver+'.json',result)
status=result.get('status')
assert status=='PASS',status
print(json.dumps({'version':args.version,'synthetic_status':status,'real_signal_status':result.get('real_signal_status'),'scope':'Frozen synthetic witness; no measured signal claim.'}))
