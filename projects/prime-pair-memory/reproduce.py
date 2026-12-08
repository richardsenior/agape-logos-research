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

stage=RUNS/'audit';stage.mkdir(exist_ok=True)
for name in ['audit_twin_claims.py','audit_dna_sequence.py','root_controls.py']:
    shutil.copy2(ROOT/'audit'/name,stage/name)
for name in ['root_controls.py','audit_twin_claims.py','audit_dna_sequence.py']:
    run([sys.executable,str(stage/name)],cwd=stage)
dna=json.loads((stage/'dna_sequence_results.json').read_text())
checks=json.loads((stage/'independent_results.json').read_text())
summary={'scope':'Reconstruct declared DNA rule and new controls; NOT the unavailable original historical model or an RH proof.',
         'layer5_true':dna['true_orient'][5]['twin_given_active'],
         'layer5_shuffle_mean':dna['shuffle_controls_aggregate'][5]['null_twin_fraction_mean'],
         'layer5_n':dna['true_orient'][5]['n'],'shuffle_count':len(dna['shuffle_controls']),
         'counts_million':dna['million_seam_reconstruction']['counts']}
assert summary['counts_million']==[625068,168430,168587,37915]
assert summary['layer5_n']==87 and summary['shuffle_count']==20
save('quick_check.json',summary)
print(json.dumps(summary))
