"""Przenośna warstwa uruchomienia; nie zmienia oryginalnych modeli."""
from pathlib import Path
import os, sys, json, shutil, subprocess, tempfile, traceback, platform
from datetime import datetime, timezone
from importlib.metadata import version, PackageNotFoundError
sys.dont_write_bytecode=True
for name in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ.setdefault(name,'1')
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'verification'
OUT.mkdir(exist_ok=True)

def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))

def save(path,value):
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    Path(path).write_text(json.dumps(value,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')

def command(args,name,cwd=ROOT,timeout=150):
    env=os.environ.copy();env['PYTHONDONTWRITEBYTECODE']='1'
    p=subprocess.run([sys.executable,*map(str,args)],cwd=cwd,env=env,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=timeout)
    (OUT/f'{name}_stdout.txt').write_text(p.stdout,encoding='utf-8')
    (OUT/f'{name}_stderr.txt').write_text(p.stderr,encoding='utf-8')
    if p.returncode:
        raise RuntimeError(f'{name}: exit {p.returncode}; zobacz verification/{name}_stderr.txt')
    return {'command':['python',*map(str,args)],'exit_code':p.returncode}

def native(version,args,name,outputs=(),timeout=150):
    # Historyczne wyniki w source pozostają niezmienione.
    with tempfile.TemporaryDirectory(prefix='science_check_') as temp:
        copy=Path(temp)/'source'
        shutil.copytree(ROOT/'source'/version,copy,ignore=shutil.ignore_patterns('__pycache__','.pytest_cache','run_output'))
        result=command(args,name,cwd=copy,timeout=timeout)
        result['outputs']={path:read(copy/path) for path in outputs}
        return result

def finish(check):
    report={'date':datetime.now(timezone.utc).isoformat(),'python':platform.python_version(),'status':'passed','scope':'Ukierunkowane odtworzenie z tej paczki. Status nie oznacza prawdziwości wszystkich hipotez źródłowych.'}
    deps={}
    for name in ('numpy','scipy','sympy','pandas','scikit-learn','matplotlib','mpmath'):
        try:deps[name]=version(name)
        except PackageNotFoundError:pass
    report['environment']=deps
    try:report['checks']=check()
    except Exception:
        report['status']='failed';report['error']=traceback.format_exc()
    save(OUT/'latest.json',report)
    print(json.dumps(report,ensure_ascii=False,indent=2))
    raise SystemExit(0 if report['status']=='passed' else 1)
