"""Export self-contained per-project ZIP files from the curated snapshot."""
from __future__ import annotations
import argparse
from pathlib import Path
import zipfile
from common import ROOT, project_paths, project_errors, files_under, sha256, write_json, read_json, within

def put(z,source,name):
    info=zipfile.ZipInfo(name,date_time=(2026,12,8,0,0,0))
    info.compress_type=zipfile.ZIP_DEFLATED
    info.external_attr=0o100644<<16
    z.writestr(info,Path(source).read_bytes())

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output',type=Path,default=ROOT/'dist'/'projects')
    ap.add_argument('--project')
    args=ap.parse_args()
    projects=[p for p in project_paths() if not args.project or p.name==args.project]
    if not projects:ap.error('no matching project')
    for p in projects:
        errors=project_errors(p)
        if errors:ap.exit(1,p.name+': '+'; '.join(errors)+'\n')
    args.output.mkdir(parents=True,exist_ok=True)
    receipts=[]
    if args.project and (args.output/'INDEX.json').exists():
        previous=read_json(args.output/'INDEX.json')
        for old in previous.get('projects',[]):
            if old.get('project') == args.project:
                continue
            try:
                old_path=within(args.output,old['file'])
                if old_path.is_file() and sha256(old_path)==old.get('sha256'):
                    receipts.append(old)
            except (ValueError,KeyError):
                continue
    for p in projects:
        target=args.output/f'{p.name}.zip'
        files=list(files_under(p))
        with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for f in files:put(z,f,p.name+'/'+f.relative_to(p).as_posix())
            if not (p/'.gitignore').exists():put(z,ROOT/'.gitignore',p.name+'/.gitignore')
        receipts.append({'project':p.name,'file':target.name,'size_bytes':target.stat().st_size,
                         'sha256':sha256(target),'source_files':len(files)})
    receipts.sort(key=lambda r:r['project'])
    write_json(args.output/'INDEX.json',{'projects':receipts})
    print(f'Exported {len(projects)} packages to {args.output}; index lists {len(receipts)} verified packages')

if __name__=='__main__':main()
