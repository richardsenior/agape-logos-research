from __future__ import annotations
import csv,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent; OUT=ROOT/'manifests'/'package_sha256.csv'
def main():
    rows=[]
    for p in sorted(ROOT.rglob('*')):
        if not p.is_file() or p==OUT or '__pycache__' in p.parts or '.pytest_cache' in p.parts:
            continue
        rows.append((str(p.relative_to(ROOT)),hashlib.sha256(p.read_bytes()).hexdigest(),p.stat().st_size))
    OUT.parent.mkdir(parents=True,exist_ok=True)
    with OUT.open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(['path','sha256','bytes']);w.writerows(rows)
    print(f'{len(rows)} files')
if __name__=='__main__':main()
