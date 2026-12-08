#!/usr/bin/env python3
from pathlib import Path
from src.experiment_gate import run
summary = run(Path(__file__).resolve().parent, regenerate=True)
print(summary["status"])
