from __future__ import annotations

from itertools import product
from pathlib import Path
import json

import numpy as np
import pytest

from src.adapter_compiler import CompilerError, compile_adapter, materialize_stream_segment
from src.bisimulation import exact_blind_bisimulation, minimize_machine
from src.formal_challenges import d4_elements, d4_mul
from src.interpreter import RILInterpreter, TypeBlockedError
from src.io_utils import read_json, sha256_file
from src.ril_types import Instruction, Primitive
from src.runtime_adapters import CHARTS, FiniteCompiledAdapter, StreamCompiledAdapter

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "spec/adapter_source.schema.json"


def compiled(name: str):
    return read_json(ROOT / "compiled" / f"{name}.compiled.json")


@pytest.mark.parametrize("a,b,c", list(product(d4_elements(), repeat=3)))
def test_d4_associativity(a, b, c):
    assert d4_mul(d4_mul(a, b), c) == d4_mul(a, d4_mul(b, c))


@pytest.mark.parametrize("element", d4_elements())
def test_d4_identity(element):
    assert d4_mul((0, 0), element) == element
    assert d4_mul(element, (0, 0)) == element


@pytest.mark.parametrize("element", d4_elements())
def test_d4_inverse_exists(element):
    assert any(d4_mul(element, candidate) == (0, 0) and d4_mul(candidate, element) == (0, 0) for candidate in d4_elements())


@pytest.mark.parametrize("name", [
    "formal_reference_d4", "formal_opaque_exact", "formal_opaque_near_miss",
    "eeg_source", "protein_target", "water_target",
])
def test_compiled_core_primitives(name):
    assert compiled(name)["core_primitives"] == ["ROUTE", "WRITE", "RECHART"]


@pytest.mark.parametrize("name", ["formal_reference_d4", "formal_opaque_exact", "formal_opaque_near_miss"])
def test_finite_machine_is_minimal_eight(name):
    assert minimize_machine(compiled(name))["minimal_class_count"] == 8


def test_exact_blind_bisimulation_passes():
    result = exact_blind_bisimulation(compiled("formal_reference_d4"), compiled("formal_opaque_exact"), True, False)
    assert result["pass"]
    assert result["relation_size"] == 8


def test_single_edge_near_miss_fails():
    result = exact_blind_bisimulation(compiled("formal_reference_d4"), compiled("formal_opaque_near_miss"), True, False)
    assert not result["pass"]
    assert result["classification"] == "NO_ROOTED_BISIMULATION"


REFERENCE = compiled("formal_reference_d4")
FINITE_ROUTE_CASES = [
    (state, action)
    for state in REFERENCE["machine"]["states"]
    for action in REFERENCE["machine"]["actions"]
]


@pytest.mark.parametrize("state,action", FINITE_ROUTE_CASES)
def test_finite_runtime_route(state, action):
    adapter = FiniteCompiledAdapter(REFERENCE)
    symbol = adapter.instruction_symbol(action, state)
    runner = RILInterpreter(adapter, adapter.state(state))
    result = runner.execute(Instruction(Primitive.ROUTE, symbol, {}))
    assert adapter.port(result) == REFERENCE["machine"]["transitions"][action][state]


@pytest.mark.parametrize("state,action", FINITE_ROUTE_CASES)
def test_finite_runtime_wrong_source_blocked(state, action):
    adapter = FiniteCompiledAdapter(REFERENCE)
    wrong = next(value for value in REFERENCE["machine"]["states"] if value != state)
    symbol = adapter.instruction_symbol(action, state)
    runner = RILInterpreter(adapter, adapter.state(wrong))
    with pytest.raises(TypeBlockedError):
        runner.execute(Instruction(Primitive.ROUTE, symbol, {}))


SKELETON_CASES = list(product(range(4), range(4)))


@pytest.mark.parametrize("left,right", SKELETON_CASES)
def test_stream_skeleton_transition_symbol(left, right):
    c = compiled("eeg_source")
    source = c["ports"][left]
    target = c["ports"][right]
    action = c["actions"][left ^ right]
    assert c["skeleton"]["transitions"][action][source] == target


@pytest.mark.parametrize("name", ["eeg_source", "protein_target", "water_target"])
def test_stream_compiler_forbidden_columns_untouched(name):
    c = compiled(name)
    assert not (set(c["coordinate_columns"]) & set(c["forbidden_columns"]))
    assert c["compile_split_receipt"]["compile_phase_reads_only_calibration_values"]


STREAM_CHART_CASES = []
for name in ["eeg_source", "protein_target", "water_target"]:
    sequences = materialize_stream_segment(ROOT, compiled(name), "holdout")
    flattened = [(sequence, index) for sequence in sequences for index in range(len(sequence["states"]))]
    sample = [flattened[int(i)] for i in np.linspace(0, len(flattened) - 1, 8, dtype=int)]
    for sequence, index in sample:
        for chart in CHARTS:
            STREAM_CHART_CASES.append((name, sequence["sequence_id"], index, sequence["normalized_coordinates"][index], chart))


@pytest.mark.parametrize("name,sequence_id,index,coords,chart", STREAM_CHART_CASES)
def test_stream_rechart_roundtrip(name, sequence_id, index, coords, chart):
    adapter = StreamCompiledAdapter(compiled(name))
    state = adapter.state_from_normalized(coords, sequence_id, index)
    runner = RILInterpreter(adapter, state)
    result = runner.execute(Instruction(Primitive.RECHART, chart, {}))
    assert adapter.port(result) == adapter.port(state)
    assert np.allclose(adapter.canonical(result), adapter.canonical(state), atol=1e-12, rtol=0.0)


@pytest.mark.parametrize("name", ["eeg_source", "protein_target", "water_target"])
def test_stream_order_is_typed(name):
    c = compiled(name)
    adapter = StreamCompiledAdapter(c)
    sequence = materialize_stream_segment(ROOT, c, "holdout")[0]
    left = adapter.state_from_normalized(sequence["normalized_coordinates"][0], sequence["sequence_id"], 0)
    right = adapter.state_from_normalized(sequence["normalized_coordinates"][1], sequence["sequence_id"], 1)
    reverse = RILInterpreter(adapter, right)
    with pytest.raises(TypeBlockedError):
        reverse.execute(Instruction(Primitive.ROUTE, adapter.instruction_symbol(right, left), {"next_state": left}))


@pytest.mark.parametrize("trap,substring", [
    ("leakage_trap.json", "forbidden"),
    ("primitive_trap.json", "primitive"),
    ("type_error_trap.json", "unknown"),
])
def test_static_compiler_traps(trap, substring):
    with pytest.raises(CompilerError, match=substring):
        compile_adapter(ROOT, ROOT / "adapters" / trap, SCHEMA)


@pytest.mark.parametrize("row", read_json(ROOT / "results/gate_matrix.csv") if False else read_json(ROOT / "results/gate_summary.json").items())
def test_gate_summary_fields(row):
    key, value = row
    assert value is not None


GATE_ROWS = []
with (ROOT / "results/gate_matrix.csv").open(encoding="utf-8") as handle:
    import csv
    GATE_ROWS = list(csv.DictReader(handle))


@pytest.mark.parametrize("row", GATE_ROWS, ids=lambda row: row["id"])
def test_every_gate_row_passes(row):
    assert row["pass"] == "True"
    assert row["observed"] == "PASS"


CONTROL_ROWS = []
with (ROOT / "results/control_matrix.csv").open(encoding="utf-8") as handle:
    import csv
    CONTROL_ROWS = list(csv.DictReader(handle))


@pytest.mark.parametrize("row", CONTROL_ROWS, ids=lambda row: row["control"])
def test_every_control_passes(row):
    assert row["pass"] == "True"


OBLIGATION_ROWS = []
with (ROOT / "results/obligation_matrix.csv").open(encoding="utf-8") as handle:
    import csv
    OBLIGATION_ROWS = list(csv.DictReader(handle))


@pytest.mark.parametrize("row", OBLIGATION_ROWS, ids=lambda row: f"{row['adapter']}:{row['obligation']}")
def test_every_obligation_passes(row):
    assert row["pass"] == "True"


SEALED = read_json(ROOT / "config/protocol_seal.json")


@pytest.mark.parametrize("relative,expected", sorted(SEALED["items"].items()))
def test_protocol_sealed_file(relative, expected):
    assert sha256_file(ROOT / relative) == expected


def test_upstream_spec_unchanged():
    value = read_json(ROOT / "config/upstream_v0_24A.json")
    assert value["spec_unchanged"]
    assert value["mrk_ril_spec_sha256_upstream"] == value["mrk_ril_spec_sha256_local"]


EMPIRICAL = read_json(ROOT / "results/empirical_transfer.json")


@pytest.mark.parametrize("name", sorted(EMPIRICAL["source_operator_fingerprint_by_test"]))
def test_frozen_source_operator_hash_is_same(name):
    hashes = EMPIRICAL["source_operator_fingerprint_by_test"]
    assert hashes[name] == next(iter(hashes.values()))


def test_empirical_positive_control_passes():
    assert EMPIRICAL["results"]["eeg_development_positive_control"]["mechanism_transfer_pass"]


@pytest.mark.parametrize("name", ["eeg_chronological_holdout", "protein_group_holdout", "water_R_OO_extrapolation_holdout"])
def test_cross_pillar_mechanism_not_certified(name):
    assert not EMPIRICAL["results"][name]["mechanism_transfer_pass"]


def test_protein_is_stable_mismatch():
    result = EMPIRICAL["results"]["protein_group_holdout"]
    assert result["classification"] == "STABLE_TARGET_OPERATOR_MISMATCH"
    assert result["target"]["internal_calibration_to_holdout_distance"]["mean_row_js"] < result["target"]["source_to_holdout_distance"]["mean_row_js"]


def test_water_persistence_null_wins():
    result = EMPIRICAL["results"]["water_R_OO_extrapolation_holdout"]
    assert result["losses"]["source_gain_over_persistence_bits"] < 0
    assert result["losses"]["gain_bootstrap_ci"]["upper"] < 0


def test_final_verdict_preserves_negative_mechanism_result():
    summary = read_json(ROOT / "results/summary.json")
    assert summary["gate_pass"]
    assert not summary["common_mechanism_certified"]
    assert summary["mechanism_verdict"] == "COMMON_MECHANISM_NOT_CERTIFIED"
