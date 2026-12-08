#!/usr/bin/env python3
from __future__ import annotations

import hashlib
from pathlib import Path

from src.core import write_json

FILES = [Path("evaluate_blind_challenge.py"), Path("src/core.py"), Path("requirements.txt")]


def main() -> None:
    h = hashlib.sha256()
    rows = []
    for path in FILES:
        data = path.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        rows.append({"file": str(path), "sha256": digest, "bytes": len(data)})
        h.update(str(path).encode("utf-8") + b"\0" + data + b"\0")
    output = {"evaluator_sha256": h.hexdigest(), "files": rows}
    write_json(Path("protocol/EVALUATOR_FREEZE.json"), output)
    print(output["evaluator_sha256"])


if __name__ == "__main__":
    main()
