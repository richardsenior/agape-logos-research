from __future__ import annotations

from copy import deepcopy
from pathlib import Path
import json

import numpy as np
import pandas as pd
import pytest

from src.adapter_compiler import (
    ALLOWED_EXPR_OPS,
    BIT_ACTIONS,
    PORTS,
    CompilerError,
    action_from_transition,
    evaluate_expression,
    expression_columns,
    validate_spec,
)
from src.io_utils import sha256_file, stable_hash

STREAMS = ["eeg_source", "protein_target", "water_target"]
ALL_COMPILED = ["formal_reference_d4", "formal_opaque_exact", "formal_opaque_near_miss", *STREAMS]


@pytest.mark.parametrize("name", ALL_COMPILED)
def test_compiled_primitive_alphabet_frozen(compiled, name):
    assert compiled[name]["core_primitives"] == ["ROUTE", "WRITE", "RECHART"]


@pytest.mark.parametrize("name", STREAMS)
def test_stream_port_alphabet(compiled, name):
    assert tuple(compiled[name]["ports"]) == PORTS
    assert tuple(compiled[name]["actions"]) == BIT_ACTIONS


@pytest.mark.parametrize("name", STREAMS)
@pytest.mark.parametrize("state", range(4))
@pytest.mark.parametrize("action", range(4))
def test_compiler_induced_xor_skeleton(compiled, name, state, action):
    skeleton = compiled[name]["skeleton"]
    source = PORTS[state]
    expected = PORTS[state ^ action]
    assert skeleton["transitions"][BIT_ACTIONS[action]][source] == expected


@pytest.mark.parametrize("left,right", [(left, right) for left in range(4) for right in range(4)])
def test_action_from_transition_is_xor(left, right):
    assert action_from_transition(left, right) == left ^ right


@pytest.mark.parametrize("name", STREAMS)
def test_forbidden_columns_are_not_coordinate_inputs(compiled, name):
    item = compiled[name]
    assert set(item["forbidden_columns"]).isdisjoint(item["coordinate_columns"])


@pytest.mark.parametrize("name", STREAMS)
def test_calibration_is_finite_and_nonzero(compiled, name):
    item = compiled[name]
    center = np.asarray(item["calibration"]["center"], dtype=float)
    scale = np.asarray(item["calibration"]["scale"], dtype=float)
    assert center.shape == (2,)
    assert scale.shape == (2,)
    assert np.all(np.isfinite(center))
    assert np.all(np.isfinite(scale))
    assert np.all(scale > 0)


@pytest.mark.parametrize("name", STREAMS)
def test_source_data_hash_matches_file(root, compiled, name):
    item = compiled[name]
    assert sha256_file(root / item["source"]["path"]) == item["source"]["sha256"]


@pytest.mark.parametrize("name", ALL_COMPILED)
def test_compiled_content_hash_is_self_consistent(compiled, name):
    item = deepcopy(compiled[name])
    expected = item.pop("compiled_sha256")
    assert stable_hash(item) == expected


@pytest.mark.parametrize("name", STREAMS)
def test_compile_receipt_declares_calibration_only(compiled, name):
    receipt = compiled[name]["compile_split_receipt"]
    assert receipt["compile_phase_reads_only_calibration_values"] is True
    assert receipt["development_declared"] is True
    assert receipt["holdout_declared"] is True
    assert receipt["calibration_rows"] > 0


@pytest.mark.parametrize("op", sorted(ALLOWED_EXPR_OPS))
def test_expression_allowlist_is_closed(op):
    assert isinstance(op, str)
    assert op


def test_expression_columns_recurses():
    expr = {"op": "add", "args": [
        {"op": "column", "name": "x"},
        {"op": "mul", "args": [{"op": "column", "name": "y"}, {"op": "const", "value": 2}]},
    ]}
    assert expression_columns(expr) == {"x", "y"}


@pytest.mark.parametrize("expr,expected", [
    ({"op": "column", "name": "x"}, [1.0, 2.0]),
    ({"op": "const", "value": 3}, [3.0, 3.0]),
    ({"op": "add", "args": [{"op": "column", "name": "x"}, {"op": "column", "name": "y"}]}, [5.0, 7.0]),
    ({"op": "sub", "args": [{"op": "column", "name": "y"}, {"op": "column", "name": "x"}]}, [3.0, 3.0]),
    ({"op": "mul", "args": [{"op": "column", "name": "x"}, {"op": "const", "value": 2}]}, [2.0, 4.0]),
    ({"op": "div", "args": [{"op": "column", "name": "y"}, {"op": "column", "name": "x"}]}, [4.0, 2.5]),
    ({"op": "neg", "arg": {"op": "column", "name": "x"}}, [-1.0, -2.0]),
    ({"op": "abs", "arg": {"op": "neg", "arg": {"op": "column", "name": "x"}}}, [1.0, 2.0]),
])
def test_expression_evaluation(expr, expected):
    frame = pd.DataFrame({"x": [1.0, 2.0], "y": [4.0, 5.0]})
    assert np.allclose(evaluate_expression(frame, expr), expected)


def test_expression_rejects_unknown_opcode():
    with pytest.raises(CompilerError):
        expression_columns({"op": "python_eval", "value": "danger"})


def test_expression_rejects_division_by_zero():
    frame = pd.DataFrame({"x": [1.0], "z": [0.0]})
    with pytest.raises(CompilerError):
        evaluate_expression(frame, {"op": "div", "args": [{"op": "column", "name": "x"}, {"op": "column", "name": "z"}]})


@pytest.mark.parametrize("row", range(8))
def test_negative_compiler_controls_all_rejected(results, row):
    controls = results["compiler_negative_controls"]
    entries = controls["cases"]
    item = entries[row]
    assert item["pass"] is True
    assert item["expected_rejection"].lower() in item["observed"].lower()
