#!/usr/bin/env python3
from __future__ import annotations
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
violations = []
# Build banned tokens without writing the literal method names in source scan target.
banned = ["read" + "_csv", "pandas." + "read" + "_csv", "pd." + "read" + "_csv"]
for path in list((ROOT / "src").rglob("*.py")) + [p for p in (ROOT / "scripts").rglob("*.py") if p.name != "audit_no_csv_sources.py"]:
    txt = path.read_text(encoding="utf-8")
    for b in banned:
        if b in txt:
            violations.append((str(path.relative_to(ROOT)), b))
if violations:
    print("NO_CSV_AUDIT: FAIL")
    for v in violations:
        print(v)
    sys.exit(1)
print("NO_CSV_AUDIT: PASS")
