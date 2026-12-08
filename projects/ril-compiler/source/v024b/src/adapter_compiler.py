from __future__ import annotations

from dataclasses import dataclass
from io import StringIO
from pathlib import Path
from typing import Any, Iterable
import json
import math
import re

import numpy as np
import pandas as pd
from jsonschema import Draft202012Validator

from .io_utils import read_json, sha256_file, stable_hash, write_json


PORTS = ("Q00", "Q01", "Q10", "Q11")
BIT_ACTIONS = ("KEEP", "FLIP_B", "FLIP_A", "FLIP_AB")
ALLOWED_EXPR_OPS = {
    "column", "const", "add", "sub", "mul", "div", "neg", "abs",
    "log", "log1p", "sin", "cos", "wrap_pi",
}


class CompilerError(RuntimeError):
    pass


@dataclass(frozen=True)
class CompileReceipt:
    adapter_id: str
    source_spec_sha256: str
    source_data_sha256: str | None
    compiled_sha256: str
    calibration_rows: int
    forbidden_columns_touched: tuple[str, ...]
    core_primitives: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "adapter_id": self.adapter_id,
            "source_spec_sha256": self.source_spec_sha256,
            "source_data_sha256": self.source_data_sha256,
            "compiled_sha256": self.compiled_sha256,
            "calibration_rows": self.calibration_rows,
            "forbidden_columns_touched": list(self.forbidden_columns_touched),
            "core_primitives": list(self.core_primitives),
        }


def parse_arff(path: Path) -> pd.DataFrame:
    lines = path.read_text(encoding="utf-8").splitlines()
    try:
        data_start = next(index for index, line in enumerate(lines) if line.strip().upper() == "@DATA") + 1
    except StopIteration as exc:
        raise CompilerError(f"ARFF without @DATA: {path}") from exc
    columns: list[str] = []
    for line in lines[:data_start]:
        match = re.match(r"@ATTRIBUTE\s+([^\s]+)", line, flags=re.IGNORECASE)
        if match:
            columns.append(match.group(1))
    rows = [line for line in lines[data_start:] if line.strip() and not line.lstrip().startswith("%")]
    frame = pd.read_csv(StringIO("\n".join(rows)), header=None, names=columns)
    for column in columns:
        frame[column] = pd.to_numeric(frame[column], errors="raise")
    return frame


def load_frame(root: Path, source: dict[str, Any]) -> pd.DataFrame:
    path = (root / source["path"]).resolve()
    try:
        path.relative_to(root.resolve())
    except ValueError as exc:
        raise CompilerError("source path escapes package root") from exc
    if not path.exists():
        raise CompilerError(f"missing source {path}")
    loader = source["loader"]
    if loader == "csv":
        return pd.read_csv(path)
    if loader == "arff":
        return parse_arff(path)
    raise CompilerError(f"unsupported loader {loader}")


def expression_columns(expr: dict[str, Any]) -> set[str]:
    op = expr.get("op")
    if op not in ALLOWED_EXPR_OPS:
        raise CompilerError(f"unsupported expression op {op}")
    if op == "column":
        return {str(expr["name"])}
    columns: set[str] = set()
    if "arg" in expr:
        columns |= expression_columns(expr["arg"])
    for arg in expr.get("args", []):
        columns |= expression_columns(arg)
    return columns


def evaluate_expression(frame: pd.DataFrame, expr: dict[str, Any]) -> np.ndarray:
    op = expr.get("op")
    if op not in ALLOWED_EXPR_OPS:
        raise CompilerError(f"unsupported expression op {op}")
    if op == "column":
        name = str(expr["name"])
        if name not in frame.columns:
            raise CompilerError(f"missing column {name}")
        return frame[name].to_numpy(dtype=float)
    if op == "const":
        return np.full(len(frame), float(expr["value"]), dtype=float)
    if op in {"neg", "abs", "log", "log1p", "sin", "cos", "wrap_pi"}:
        value = evaluate_expression(frame, expr["arg"])
        if op == "neg":
            return -value
        if op == "abs":
            return np.abs(value)
        if op == "log":
            if np.any(value <= 0):
                raise CompilerError("log input must be positive")
            return np.log(value)
        if op == "log1p":
            if np.any(value <= -1):
                raise CompilerError("log1p input must exceed -1")
            return np.log1p(value)
        if op == "sin":
            return np.sin(value)
        if op == "cos":
            return np.cos(value)
        if op == "wrap_pi":
            return (value + np.pi) % (2.0 * np.pi) - np.pi
    args = [evaluate_expression(frame, item) for item in expr.get("args", [])]
    if len(args) != 2:
        raise CompilerError(f"{op} requires two args")
    left, right = args
    if op == "add":
        return left + right
    if op == "sub":
        return left - right
    if op == "mul":
        return left * right
    if op == "div":
        if np.any(right == 0):
            raise CompilerError("division by zero")
        return left / right
    raise CompilerError(f"unsupported expression op {op}")


def _select_segment(frame: pd.DataFrame, split: dict[str, Any], segment: str) -> pd.DataFrame:
    if segment not in {"calibration", "development", "holdout"}:
        raise CompilerError(f"unknown segment {segment}")
    mode = split["mode"]
    if mode == "rows":
        start, end = split[segment]
        start, end = int(start), int(end)
        if not (0 <= start <= end <= len(frame)):
            raise CompilerError(f"invalid row split {segment}: {start}:{end}")
        return frame.iloc[start:end].copy()
    if mode == "groups":
        group_column = split["group_column"]
        if group_column not in frame.columns:
            raise CompilerError(f"missing group column {group_column}")
        allowed = {str(value) for value in split[segment]}
        mask = frame[group_column].astype(str).isin(allowed)
        return frame.loc[mask].copy()
    raise CompilerError(f"unknown split mode {mode}")


def _validate_disjoint_split(frame: pd.DataFrame, split: dict[str, Any]) -> None:
    if split["mode"] == "rows":
        intervals = [tuple(map(int, split[name])) for name in ("calibration", "development", "holdout")]
        for (a, b), (c, d) in ((intervals[0], intervals[1]), (intervals[0], intervals[2]), (intervals[1], intervals[2])):
            if max(a, c) < min(b, d):
                raise CompilerError("overlapping row splits")
    elif split["mode"] == "groups":
        groups = [{str(value) for value in split[name]} for name in ("calibration", "development", "holdout")]
        if groups[0] & groups[1] or groups[0] & groups[2] or groups[1] & groups[2]:
            raise CompilerError("overlapping group splits")
        present = set(frame[split["group_column"]].astype(str).unique())
        missing = set.union(*groups) - present
        if missing:
            raise CompilerError(f"split references missing groups: {sorted(missing)}")
    else:
        raise CompilerError("unsupported split mode")


def _robust_calibration(values: np.ndarray, scale_rule: str) -> dict[str, Any]:
    if values.ndim != 2 or values.shape[1] != 2 or values.shape[0] == 0:
        raise CompilerError("stream calibration requires nonempty N×2 coordinates")
    center = np.median(values, axis=0)
    if scale_rule == "mad":
        mad = np.median(np.abs(values - center), axis=0)
        scale = 1.4826 * mad
        scale[scale == 0.0] = 1.0
    elif scale_rule == "none":
        scale = np.ones(2, dtype=float)
    else:
        raise CompilerError(f"unknown scale rule {scale_rule}")
    return {"center": center.tolist(), "scale": scale.tolist(), "rule": f"median+{scale_rule}"}


def _bit_skeleton() -> dict[str, Any]:
    transitions: dict[str, dict[str, str]] = {}
    for action_index, action in enumerate(BIT_ACTIONS):
        transitions[action] = {PORTS[state]: PORTS[state ^ action_index] for state in range(4)}
    return {
        "states": list(PORTS),
        "actions": list(BIT_ACTIONS),
        "initial_state": "Q00",
        "outputs": {port: port for port in PORTS},
        "transitions": transitions,
        "origin": "compiler_induced_quadrant_xor_skeleton",
        "evidence_boundary": "Schema identity only; not physical mechanism evidence.",
    }


def validate_spec(spec: dict[str, Any], schema: dict[str, Any]) -> None:
    validator = Draft202012Validator(schema)
    errors = sorted(validator.iter_errors(spec), key=lambda item: list(item.absolute_path))
    if errors:
        lines = [f"{'.'.join(map(str, error.absolute_path)) or '<root>'}: {error.message}" for error in errors]
        raise CompilerError("schema validation failed: " + " | ".join(lines))
    if tuple(spec["core_primitives"]) != ("ROUTE", "WRITE", "RECHART"):
        raise CompilerError("adapter attempts to alter the frozen primitive alphabet")
    if spec.get("requests_extend", False):
        raise CompilerError("EXTEND is locked in v0.24B")


def compile_adapter(root: Path, spec_path: Path, schema_path: Path, output_path: Path | None = None) -> tuple[dict[str, Any], CompileReceipt]:
    spec = read_json(spec_path)
    schema = read_json(schema_path)
    validate_spec(spec, schema)
    source_spec_sha = sha256_file(spec_path)

    if spec["kind"] == "finite_machine":
        machine = spec["machine"]
        states = list(machine["states"])
        actions = list(machine["actions"])
        if len(set(states)) != len(states) or len(set(actions)) != len(actions):
            raise CompilerError("duplicate finite-machine states/actions")
        if machine["initial_state"] not in states:
            raise CompilerError("initial state not declared")
        if set(machine["outputs"]) != set(states):
            raise CompilerError("outputs must cover states exactly")
        if set(machine["transitions"]) != set(actions):
            raise CompilerError("transition table must cover actions exactly")
        for action in actions:
            table = machine["transitions"][action]
            if set(table) != set(states):
                raise CompilerError(f"action {action} is not total")
            invalid = set(table.values()) - set(states)
            if invalid:
                raise CompilerError(f"action {action} targets unknown states {sorted(invalid)}")
        compiled = {
            "schema_version": "MRK-RIL-ADAPTER-COMPILED-1.0",
            "adapter_id": spec["adapter_id"],
            "pillar": spec["pillar"],
            "kind": "finite_machine",
            "evidence_level": spec["evidence_level"],
            "claims_boundary": spec["claims_boundary"],
            "core_primitives": list(spec["core_primitives"]),
            "machine": machine,
            "allow_action_permutation": bool(spec.get("allow_action_permutation", False)),
            "source_spec_sha256": source_spec_sha,
        }
        source_data_sha = None
        calibration_rows = 0
        forbidden_touched: tuple[str, ...] = ()
    elif spec["kind"] == "relational_stream":
        frame = load_frame(root, spec["source"])
        _validate_disjoint_split(frame, spec["split"])
        coordinate_columns = set().union(*(expression_columns(expr) for expr in spec["coordinates"]))
        forbidden = set(map(str, spec.get("forbidden_columns", [])))
        touched = tuple(sorted(coordinate_columns & forbidden))
        if touched:
            raise CompilerError(f"forbidden target/leakage columns used by coordinate program: {touched}")
        calibration_frame = _select_segment(frame, spec["split"], "calibration")
        coordinates = np.column_stack([evaluate_expression(calibration_frame, expr) for expr in spec["coordinates"]])
        if not np.all(np.isfinite(coordinates)):
            raise CompilerError("non-finite calibration coordinates")
        calibration = _robust_calibration(coordinates, spec["calibration"]["scale"])
        source_path = root / spec["source"]["path"]
        source_data_sha = sha256_file(source_path)
        split_receipt = {
            "mode": spec["split"]["mode"],
            "calibration_rows": len(calibration_frame),
            "calibration_index_sha256": stable_hash(calibration_frame.index.astype(int).tolist()),
            "development_declared": True,
            "holdout_declared": True,
            "compile_phase_reads_only_calibration_values": True,
        }
        compiled = {
            "schema_version": "MRK-RIL-ADAPTER-COMPILED-1.0",
            "adapter_id": spec["adapter_id"],
            "pillar": spec["pillar"],
            "kind": "relational_stream",
            "evidence_level": spec["evidence_level"],
            "claims_boundary": spec["claims_boundary"],
            "core_primitives": list(spec["core_primitives"]),
            "source": {**spec["source"], "sha256": source_data_sha},
            "coordinates": spec["coordinates"],
            "coordinate_names": spec["coordinate_names"],
            "calibration": calibration,
            "split": spec["split"],
            "sequence": spec["sequence"],
            "ports": list(PORTS),
            "actions": list(BIT_ACTIONS),
            "skeleton": _bit_skeleton(),
            "forbidden_columns": sorted(forbidden),
            "coordinate_columns": sorted(coordinate_columns),
            "compile_split_receipt": split_receipt,
            "source_spec_sha256": source_spec_sha,
        }
        calibration_rows = len(calibration_frame)
        forbidden_touched = touched
    else:
        raise CompilerError(f"unsupported kind {spec['kind']}")

    compiled_sha = stable_hash(compiled)
    compiled["compiled_sha256"] = compiled_sha
    receipt = CompileReceipt(
        adapter_id=spec["adapter_id"],
        source_spec_sha256=source_spec_sha,
        source_data_sha256=source_data_sha,
        compiled_sha256=compiled_sha,
        calibration_rows=calibration_rows,
        forbidden_columns_touched=forbidden_touched,
        core_primitives=tuple(spec["core_primitives"]),
    )
    if output_path is not None:
        write_json(output_path, compiled)
    return compiled, receipt


def _sequence_frames(frame: pd.DataFrame, compiled: dict[str, Any], segment: str) -> list[pd.DataFrame]:
    subset = _select_segment(frame, compiled["split"], segment)
    sequence = compiled["sequence"]
    group_column = sequence.get("group_column")
    order_column = sequence.get("order_column")
    if group_column is None:
        ordered = subset.sort_index() if order_column is None else subset.sort_values(order_column, kind="mergesort")
        return [ordered]
    if group_column not in subset.columns:
        raise CompilerError(f"missing sequence group column {group_column}")
    groups: list[pd.DataFrame] = []
    for _key, group in subset.groupby(group_column, sort=True):
        ordered = group.sort_index() if order_column is None else group.sort_values(order_column, kind="mergesort")
        if len(ordered) >= 2:
            groups.append(ordered)
    return groups


def materialize_stream_segment(root: Path, compiled: dict[str, Any], segment: str) -> list[dict[str, Any]]:
    if compiled["kind"] != "relational_stream":
        raise CompilerError("not a relational stream adapter")
    frame = load_frame(root, compiled["source"])
    center = np.asarray(compiled["calibration"]["center"], dtype=float)
    scale = np.asarray(compiled["calibration"]["scale"], dtype=float)
    sequences: list[dict[str, Any]] = []
    for group in _sequence_frames(frame, compiled, segment):
        coordinates = np.column_stack([evaluate_expression(group, expr) for expr in compiled["coordinates"]])
        normalized = (coordinates - center) / scale
        states = (normalized[:, 0] >= 0.0).astype(int) * 2 + (normalized[:, 1] >= 0.0).astype(int)
        sequence_id = str(group[compiled["sequence"]["group_column"]].iloc[0]) if compiled["sequence"].get("group_column") else segment
        sequences.append({
            "sequence_id": sequence_id,
            "states": states.astype(int).tolist(),
            "normalized_coordinates": normalized.astype(float).tolist(),
            "row_count": int(len(group)),
        })
    return sequences


def action_from_transition(left: int, right: int) -> int:
    if left not in range(4) or right not in range(4):
        raise ValueError("state outside quadrant skeleton")
    return left ^ right
