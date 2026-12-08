"""Exact helpers.  The normative layer uses integers and Fractions only."""
from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path
from typing import Any, Mapping


def fraction_json(value: Fraction) -> dict[str, int]:
    return {"numerator": value.numerator, "denominator": value.denominator}


def canonical_json_bytes(value: Any) -> bytes:
    return json.dumps(
        value,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
    ).encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def normalized_distribution(counts: Mapping[str, int]) -> dict[str, Fraction]:
    total = sum(counts.values())
    if total <= 0:
        return {}
    return {key: Fraction(value, total) for key, value in counts.items() if value > 0}


def fraction_to_decimal(value: Fraction, places: int = 6) -> str:
    """Render deterministically without using binary float."""
    sign = "-" if value < 0 else ""
    value = abs(value)
    whole = value.numerator // value.denominator
    remainder = value.numerator % value.denominator
    digits: list[str] = []
    for _ in range(places):
        remainder *= 10
        digits.append(str(remainder // value.denominator))
        remainder %= value.denominator
    return f"{sign}{whole}." + "".join(digits)
