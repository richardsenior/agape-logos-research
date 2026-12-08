"""Run one declared entrypoint; never uses a shell or installs by default."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import json
import subprocess
import sys
import time
from common import ROOT, valid_slug, read_json, within, write_json

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('project')
    ap.add_argument('--mode',choices=['auto','smoke','reproduce','audit','demo'],default='auto',
                    help='auto chooses the first smoke entry, or the first declared entry if no smoke exists')
    ap.add_argument('--entrypoint')
    ap.add_argument('--list',action='store_true')
    ap.add_argument('--install',action='store_true',help='Install only this project requirements in the current environment')
    args=ap.parse_args()
    if not valid_slug(args.project): ap.error('invalid project slug')
    base=within(ROOT/'projects',args.project)
    data=read_json(base/'PROJECT.json')
    entries=data['entrypoints']
    if args.list:
        print(json.dumps(entries,ensure_ascii=False,indent=2));return
    if args.entrypoint:
        selected=[e for e in entries if e.get('name')==args.entrypoint]
    elif args.mode=='auto':
        selected=[e for e in entries if e.get('kind')=='smoke'] or entries[:1]
    else:
        selected=[e for e in entries if e.get('kind')==args.mode]
    if not selected: ap.error('no matching entrypoint; use --list')
    if len(selected)>1 and not args.entrypoint:
        selected=selected[:1]
        print('Multiple entries; running the first. Use --entrypoint to choose another.',flush=True)
    if args.install:
        req=within(base,data['requirements'])
        subprocess.run([sys.executable,'-m','pip','install','-r',str(req)],check=True)
    e=selected[0]
    cwd=within(base,e.get('cwd','.'))
    cmd=list(e['command'])
    if cmd[0] in {'python','python3'}:cmd[0]=sys.executable
    timeout=int(e.get('timeout_seconds',300))
    if timeout<1:ap.error('invalid timeout')
    start=time.monotonic()
    print('Running:', ' '.join(cmd),flush=True)
    try:
        result=subprocess.run(cmd,cwd=cwd,timeout=timeout)
        code=result.returncode
    except subprocess.TimeoutExpired:
        code=124
    declared_blocked = e.get('blocked_exit_codes', [])
    if not isinstance(declared_blocked, list):
        declared_blocked = []
    is_external_block = code == 2 and 2 in declared_blocked
    status = 'blocked_external_data' if is_external_block else ('passed' if code == 0 else 'failed')
    report={'project':args.project,'entrypoint':e.get('name'),'command':e['command'],
      'date_utc':datetime.now(timezone.utc).isoformat(),'elapsed_seconds':round(time.monotonic()-start,3),
      'exit_code':code,'status':status,'scope':e.get('kind'),
      'note':'Exit status of this declared command; not an automatic scientific endorsement.'}
    write_json(ROOT/'verification'/'local-runs'/f'{args.project}.json',report)
    raise SystemExit(code)

if __name__=='__main__': main()
