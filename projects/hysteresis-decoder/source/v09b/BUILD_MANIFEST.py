#!/usr/bin/env python3
from __future__ import annotations
import hashlib
from pathlib import Path
root = Path(__file__).resolve().parent
lines=[]
for path in sorted(root.rglob('*')):
    if not path.is_file() or path.name == 'MANIFEST_SHA256.txt':
        continue
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    lines.append(f"{digest}  {path.relative_to(root)}")
(root/'MANIFEST_SHA256.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(f"Wrote {len(lines)} manifest entries")
