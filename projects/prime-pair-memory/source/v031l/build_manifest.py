#!/usr/bin/env python3
from pathlib import Path
import csv,hashlib
ROOT=Path(__file__).resolve().parent
EXCLUDE={'MANIFEST_SHA256.csv','WERYFIKACJA_PAKIETU.txt'}
rows=[]
for p in sorted(ROOT.rglob('*')):
    if p.is_file() and p.name not in EXCLUDE and '__pycache__' not in p.parts and '.pytest_cache' not in p.parts:
        rows.append((p.relative_to(ROOT).as_posix(),p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest()))
with (ROOT/'MANIFEST_SHA256.csv').open('w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['path','size','sha256']); w.writerows(rows)
print('manifest files:',len(rows))
