"""Register a complete candidate. Validation is not scientific peer review."""
from __future__ import annotations
import argparse
import shutil
import subprocess
import sys
from common import ROOT, valid_slug, project_errors

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('id');args=ap.parse_args()
    if not valid_slug(args.id):ap.error('invalid id')
    source=ROOT/'incoming'/args.id;destination=ROOT/'projects'/args.id
    if not source.is_dir():ap.error('candidate folder does not exist')
    if destination.exists():ap.error('destination already exists; nothing overwritten')
    errors=project_errors(source)
    if errors:ap.exit(1,'Incomplete candidate:\n- '+'\n- '.join(errors)+'\n')
    shutil.move(str(source),str(destination))
    result=subprocess.run([sys.executable,str(ROOT/'tools'/'catalog.py')])
    if result.returncode:
        shutil.move(str(destination),str(source))
        ap.exit(result.returncode,'Registration rolled back; fix collection metadata.\n')
    print('Registered:',args.id)
    print('The metadata checks do not certify novelty, correctness of every claim, or external validation.')

if __name__=='__main__':main()
