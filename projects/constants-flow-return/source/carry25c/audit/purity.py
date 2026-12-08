from __future__ import annotations

import ast
import math
import re
from pathlib import Path
from typing import Any


FORBIDDEN_NAMES = {
    "pi",
    "e",
    "phi",
    "golden",
    "fibonacci",
    "lucas",
    "tribonacci",
    "tetranacci",
    "multinacci",
    "metallic",
    "bbp",
    "sin",
    "cos",
    "tan",
    "exp",
    "sqrt",
}
FORBIDDEN_TEXT_WORDS = {
    "phi",
    "golden",
    "fibonacci",
    "lucas",
    "tribonacci",
    "tetranacci",
    "multinacci",
    "metallic",
    "bbp",
    "π",
    "φ",
}
REFERENCE_NUMBERS = {
    "e": math.e,
    "pi": math.pi,
    "phi": (1.0 + math.sqrt(5.0)) / 2.0,
}


def _walk_names(tree: ast.AST) -> list[tuple[int, str]]:
    found: list[tuple[int, str]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and node.id.lower() in FORBIDDEN_NAMES:
            found.append((getattr(node, "lineno", -1), node.id))
        elif isinstance(node, ast.Attribute) and node.attr.lower() in FORBIDDEN_NAMES:
            found.append((getattr(node, "lineno", -1), node.attr))
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if node.name.lower() in FORBIDDEN_NAMES:
                found.append((getattr(node, "lineno", -1), node.name))
    return found


def _walk_numbers(tree: ast.AST) -> list[tuple[int, float, str]]:
    found: list[tuple[int, float, str]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, float):
            value = float(node.value)
            for label, target in REFERENCE_NUMBERS.items():
                if abs(value - target) <= 1e-12:
                    found.append((getattr(node, "lineno", -1), value, label))
    return found


def _text_hits(text: str) -> list[str]:
    hits: list[str] = []
    lowered = text.lower()
    for word in FORBIDDEN_TEXT_WORDS:
        if word in {"π", "φ"}:
            if word in text:
                hits.append(word)
        elif re.search(rf"\b{re.escape(word)}\b", lowered):
            hits.append(word)
    return sorted(set(hits))


def audit_core_purity(core_dir: Path) -> dict[str, Any]:
    files = sorted(core_dir.glob("*.py"))
    violations: list[dict[str, Any]] = []
    for path in files:
        text = path.read_text(encoding="utf-8")
        tree = ast.parse(text, filename=str(path))
        for line, name in _walk_names(tree):
            violations.append(
                {"file": path.name, "line": line, "kind": "forbidden_identifier", "value": name}
            )
        for line, value, label in _walk_numbers(tree):
            violations.append(
                {
                    "file": path.name,
                    "line": line,
                    "kind": "named_numeric_literal",
                    "value": value,
                    "label": label,
                }
            )
        for hit in _text_hits(text):
            violations.append(
                {"file": path.name, "line": None, "kind": "forbidden_text", "value": hit}
            )
    return {
        "core_dir": str(core_dir),
        "file_count": len(files),
        "violation_count": len(violations),
        "violations": violations,
        "pass": len(violations) == 0,
    }
