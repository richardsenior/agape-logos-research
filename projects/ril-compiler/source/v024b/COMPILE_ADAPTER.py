from __future__ import annotations

from pathlib import Path
import argparse

from src.adapter_compiler import compile_adapter

ROOT = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description="Compile a declarative MRK-RIL v0.24B adapter source.")
parser.add_argument("spec", help="Path relative to package root")
parser.add_argument("--output", help="Output path relative to package root")
args = parser.parse_args()
spec = ROOT / args.spec
output = ROOT / args.output if args.output else ROOT / "compiled" / (spec.stem + ".compiled.json")
compiled, receipt = compile_adapter(ROOT, spec, ROOT / "spec/adapter_source.schema.json", output)
print(output)
print(receipt.compiled_sha256)
