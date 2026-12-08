from __future__ import annotations
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "GATE_MANIFEST.json"

def sha(path: Path) -> str:
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024), b''):
            h.update(chunk)
    return h.hexdigest()

def main():
    data=json.loads(MANIFEST.read_text(encoding='utf-8'))
    errors=[]
    for item in data['files']:
        p=ROOT/item['path']
        if not p.exists():
            errors.append(f"MISSING {item['path']}")
            continue
        actual=sha(p)
        if actual != item['sha256']:
            errors.append(f"HASH {item['path']} expected={item['sha256']} actual={actual}")
        if p.stat().st_size != item['bytes']:
            errors.append(f"SIZE {item['path']}")
    if errors:
        print('\n'.join(errors))
        raise SystemExit(1)
    print(f"PASS: {len(data['files'])} files match manifest")

if __name__=='__main__':
    main()
