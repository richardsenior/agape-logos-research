#!/usr/bin/env python3
"""Human-readable state serialization for the v0.9B hysteretic runtime.

The module exists to make a strict separation:

* trajectory DNA: A/C/G/T face-change route only;
* explicit state: every continuous coefficient, descriptor, port, memory value
  and learned model matrix in ordinary JSON fields.
"""
from __future__ import annotations

from dataclasses import asdict, is_dataclass
import hashlib
import json
from pathlib import Path
from typing import Any, Mapping

import numpy as np

STATE_SCHEMA = "rnql-hysteretic-explicit-state/v0.9B"
MODEL_SCHEMA = "rnql-hysteretic-explicit-model/v0.9B"

INPUT_DESCRIPTOR_FIELDS = (
    "amplitude",
    "center",
    "period_seconds",
    "speed_rms",
    "input_rms",
    "third_harmonic_ratio",
    "asymmetry",
)
OUTPUT_DESCRIPTOR_FIELDS = (
    "loop_integral_y_du",
    "output_rms",
    "input_output_correlation",
)
PORT_LABELS = tuple(f"{source}->{target}" for source in "ACGT" for target in "ACGT" if source != target)
DWELL_LABELS = tuple(f"face_{base}_dwell_fraction" for base in "ACGT")


def _plain(value: Any) -> Any:
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, np.generic):
        return value.item()
    if is_dataclass(value):
        return {key: _plain(item) for key, item in asdict(value).items()}
    if isinstance(value, Mapping):
        return {str(key): _plain(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(item) for item in value]
    return value


def canonical_sha256(payload: Mapping[str, Any]) -> str:
    text = json.dumps(_plain(payload), sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def named_vector(fields: tuple[str, ...], values: np.ndarray) -> dict[str, float]:
    vector = np.asarray(values, dtype=float)
    if len(vector) != len(fields):
        raise ValueError(f"expected {len(fields)} values, got {len(vector)}")
    return {field: float(value) for field, value in zip(fields, vector)}


def trajectory_state_payload(record: Any) -> dict[str, Any]:
    """Create the full explicit state of a completed or predicted loop."""
    payload: dict[str, Any] = {
        "schema": STATE_SCHEMA,
        "loop": {
            "index": int(record.loop_index),
            "start_sample": int(record.start),
            "stop_sample_exclusive": int(record.stop),
            "is_partial_readback": bool(getattr(record, "is_partial_readback", False)),
        },
        "trajectory_dna": {
            "schema": "rnql-trajectory-only-quaternary-dna/v0.9B",
            "dna": str(record.short_dna),
            "sha256": str(record.dna_sha256),
            "transition_count": int(record.transition_count),
            "face_sequence": np.asarray(record.face_sequence, dtype=int).tolist(),
            "semantic_contract": "A/C/G/T encodes face changes only; no numeric state is stored in DNA",
        },
        "continuous_loop_imprint": {
            "basis": "real Fourier coefficients [dc, cos1, sin1, ...]",
            "coefficients": np.asarray(record.coefficients, dtype=float).tolist(),
        },
        "input_descriptor": named_vector(INPUT_DESCRIPTOR_FIELDS, record.input_descriptor),
        "output_descriptor": named_vector(OUTPUT_DESCRIPTOR_FIELDS, record.output_descriptor),
        "soft_ports": named_vector(PORT_LABELS, record.port_vector),
        "dwell": named_vector(DWELL_LABELS, record.dwell_fractions),
        "transition_matrix": np.asarray(record.transition_matrix, dtype=float).tolist(),
        "history_state": {
            "meaning": "explicit learned latent memory; not DNA",
            "values": np.asarray(getattr(record, "history_state", np.zeros(0)), dtype=float).tolist(),
        },
    }
    payload["state_sha256"] = canonical_sha256(payload)
    return payload


def model_state_payload(model: Any) -> dict[str, Any]:
    if not getattr(model, "fitted", False):
        raise RuntimeError("model must be fitted before exporting its explicit state")
    arrays = {
        "state_mean": model.state_mean,
        "memory_projection": model.memory_projection,
        "feature_mean": model.feature_mean,
        "feature_scale": model.feature_scale,
        "transition_weights": model.transition_weights,
        "transition_sigma": model.transition_sigma,
        "direct_mean": model.direct_mean,
        "direct_scale": model.direct_scale,
        "direct_weights": model.direct_weights,
        "direct_sigma": model.direct_sigma,
    }
    payload: dict[str, Any] = {
        "schema": MODEL_SCHEMA,
        "config": _plain(model.config),
        "arrays": {name: np.asarray(value, dtype=float).tolist() for name, value in arrays.items()},
        "scalars": {
            "output_sigma": float(model.output_sigma),
            "coefficient_count": int(model.coefficient_count),
            "memory_rank": int(model.config.memory_rank),
        },
        "contracts": {
            "trajectory_dna": "face-change route only",
            "continuous_state": "ordinary JSON arrays with semantic field names",
            "prediction": "known future input; unknown future output",
        },
    }
    payload["model_state_sha256"] = canonical_sha256(payload)
    return payload


def write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(_plain(payload), indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def validate_state_payload(payload: Mapping[str, Any]) -> None:
    if payload.get("schema") != STATE_SCHEMA:
        raise ValueError("unexpected explicit state schema")
    dna_section = payload.get("trajectory_dna", {})
    if any(key in dna_section for key in ("coefficients", "history_state", "port_vector", "payload", "binary")):
        raise ValueError("continuous state leaked into the trajectory DNA section")
    expected = payload.get("state_sha256")
    without = dict(payload)
    without.pop("state_sha256", None)
    if expected != canonical_sha256(without):
        raise ValueError("explicit state witness mismatch")
