"""Check collection structure and common accidental-publication hazards."""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path
from common import ROOT, project_paths, project_errors, files_under, write_json

PATTERNS = {
 'private_key': re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----'),
 'github_token': re.compile(r'\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})\b'),
 'openai_token': re.compile(r'\bsk-(?:proj-)?[A-Za-z0-9_-]{32,}\b'),
 'signed_transfer_url': re.compile(r'https?://[^\s<>"\x27]*(?:X-Amz-Signature=|[?&]sig=)[^\s<>"\x27]+',re.I),
}
TEXT={'.py','.md','.txt','.json','.jsonl','.yaml','.yml','.csv','.toml','.ini','.cfg','.sh','.ps1','.cff','.html','.xml'}

def validate(root=ROOT):
    root=Path(root).resolve()
    errors=[];warnings=[];count=0;total=0;largest=[]
    projects=project_paths(root)
    for p in projects:
        errors.extend(f'projects/{p.name}: {e}' for e in project_errors(p))
    lowered={}
    for p in files_under(root):
        rel=p.relative_to(root).as_posix();count+=1
        if rel.startswith('verification/local-runs/'): continue
        size=p.stat().st_size;total+=size;largest.append((size,rel))
        if p.is_symlink(): errors.append(f'symlink is not portable: {rel}')
        if rel.casefold() in lowered and lowered[rel.casefold()] != rel:
            errors.append(f'case collision: {rel} / {lowered[rel.casefold()]}')
        lowered[rel.casefold()]=rel
        if size>=100*1024*1024: errors.append(f'file reaches GitHub regular-file limit: {rel}')
        elif size>25*1024*1024: warnings.append(f'use Git, not browser upload, for {rel}')
        if len(rel)>205: warnings.append(f'long Windows path: {rel}')
        if re.fullmatch(r'conversations-\d+\.json',p.name) or p.name in {'corpus.sqlite','messages.jsonl','evidence_selected_full.md'}:
            errors.append(f'private conversation export included: {rel}')
        if p.name in {'.env','credentials.json','token.json'} or p.suffix in {'.p12','.pfx','.key'}:
            errors.append(f'credential-like file: {rel}')
        if p.suffix.lower() in TEXT and size<=12*1024*1024:
            text=p.read_text(encoding='utf-8',errors='replace')
            for name,pattern in PATTERNS.items():
                if pattern.search(text): errors.append(f'{name}: {rel}')
    return {'project_count':len(projects),'file_count':count,'size_bytes':total,
            'largest_files':[{'path':p,'bytes':s} for s,p in sorted(largest,reverse=True)[:12]],
            'errors':errors,'warnings':warnings,'passed':not errors,
            'scope':'Structural validation and specific accidental-publication checks. Not a proof of scientific claims or exhaustive secret detection.'}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',type=Path,default=ROOT)
    ap.add_argument('--report',type=Path)
    args=ap.parse_args();report=validate(args.root)
    if args.report: write_json(args.report,report)
    print(json.dumps(report,ensure_ascii=False,indent=2))
    raise SystemExit(0 if report['passed'] else 1)

if __name__=='__main__': main()
