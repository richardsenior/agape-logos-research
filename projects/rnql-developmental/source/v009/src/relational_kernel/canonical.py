"""Deterministic exact serialization used by the frozen relational kernel.

The kernel intentionally refuses floating-point and Decimal values. Domain
adapters must convert measurements to exact integers, rationals, or strings
before crossing the boundary.
"""
from __future__ import annotations

from dataclasses import fields, is_dataclass
from enum import Enum
from fractions import Fraction
import hashlib
import json
from types import MappingProxyType
from typing import Any, Mapping


class NonCanonicalValue(TypeError):
    """Raised when a value cannot enter the exact kernel boundary."""


def canonical_data(value: Any) -> Any:
    """Return a JSON-compatible, deterministic representation of *value*.

    Supported scalar values are ``None``, ``bool``, ``int`` and ``str``.
    Fractions are represented explicitly. Lists and tuples retain order;
    mappings are sorted by key. Floats, Decimal instances, callables and
    opaque objects are rejected rather than rounded silently.
    """
    if value is None or isinstance(value, (bool, int, str)):
        return value
    if isinstance(value, float):
        raise NonCanonicalValue("float is forbidden in relational_kernel")
    if isinstance(value, Fraction):
        return {"__fraction__": [value.numerator, value.denominator]}
    if isinstance(value, Enum):
        return canonical_data(value.value)
    if is_dataclass(value) and not isinstance(value, type):
        return {
            "__type__": f"{type(value).__module__}.{type(value).__qualname__}",
            "fields": {
                field.name: canonical_data(getattr(value, field.name))
                for field in fields(value)
            },
        }
    if isinstance(value, Mapping):
        if not all(isinstance(key, str) for key in value):
            raise NonCanonicalValue("mapping keys must be strings")
        return {
            key: canonical_data(value[key])
            for key in sorted(value)
        }
    if isinstance(value, (tuple, list)):
        return [canonical_data(item) for item in value]
    if isinstance(value, (set, frozenset)):
        normalized = [canonical_data(item) for item in value]
        return sorted(normalized, key=canonical_json)
    if callable(value):
        raise NonCanonicalValue("callables cannot cross the kernel boundary")
    raise NonCanonicalValue(
        f"unsupported value type: {type(value).__module__}.{type(value).__qualname__}"
    )


def deep_freeze(value: Any) -> Any:
    """Recursively remove mutable containers after canonical validation."""
    canonical_data(value)
    if isinstance(value, Mapping):
        return MappingProxyType({key: deep_freeze(item) for key, item in value.items()})
    if isinstance(value, (tuple, list)):
        return tuple(deep_freeze(item) for item in value)
    if isinstance(value, (set, frozenset)):
        return frozenset(deep_freeze(item) for item in value)
    return value


def canonical_json(value: Any) -> str:
    """Serialize a supported value with a unique compact JSON spelling."""
    return json.dumps(
        canonical_data(value),
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )


def fingerprint(value: Any) -> str:
    """SHA-256 fingerprint of the canonical representation."""
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()
