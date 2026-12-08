#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from src.core import NAME, VERSION, evaluate_world, read_json, sha256_file, write_json


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate opaque raw-stream worlds without generator access.")
    parser.add_argument("--challenge", type=Path, default=Path("public/CHALLENGE.json"))
    parser.add_argument("--output", type=Path, default=Path("results/PREDICTIONS.json"))
    args = parser.parse_args()
    challenge = read_json(args.challenge)
    root = args.challenge.parent.parent
    predictions: list[dict[str, Any]] = []
    for item in challenge["worlds"]:
        path = root / "public" / item["file"]
        if sha256_file(path) != item["sha256"]:
            raise RuntimeError(f"world hash mismatch: {item['world_id']}")
        predictions.append(evaluate_world(read_json(path)))
    output = {
        "name": NAME,
        "version": VERSION,
        "challenge_sha256": sha256_file(args.challenge),
        "world_count": len(predictions),
        "predictions": predictions,
    }
    write_json(args.output, output)
    print(f"evaluated {len(predictions)} worlds -> {args.output}")


if __name__ == "__main__":
    main()
