from __future__ import annotations

from itertools import product

import numpy as np
import pytest

from src.interpreter import ExtendLockedError, RILInterpreter, TypeBlockedError
from src.ril_types import EvidenceLevel, ExtensionCertificate, Instruction, Primitive
from src.runtime_adapters import CHARTS, FiniteCompiledAdapter, StreamCompiledAdapter

STREAMS = ["eeg_source", "protein_target", "water_target"]
SAMPLE_COORDINATES = [(-2.0, -1.0), (-2.0, 1.0), (2.0, -1.0), (2.0, 1.0)]


@pytest.mark.parametrize("state_index,action_index", list(product(range(8), range(2))))
def test_finite_runtime_routes_match_compiled_machine(compiled, state_index, action_index):
    item = compiled["formal_reference_d4"]
    adapter = FiniteCompiledAdapter(item)
    machine = item["machine"]
    state_name = machine["states"][state_index]
    action = machine["actions"][action_index]
    interpreter = RILInterpreter(adapter, adapter.state(state_name))
    symbol = adapter.instruction_symbol(action, state_name)
    after = interpreter.execute(Instruction(Primitive.ROUTE, symbol))
    assert after["semantic_state"] == machine["transitions"][action][state_name]


@pytest.mark.parametrize("state_index,action_index", list(product(range(8), range(2))))
def test_finite_runtime_blocks_wrong_source(compiled, state_index, action_index):
    item = compiled["formal_reference_d4"]
    adapter = FiniteCompiledAdapter(item)
    machine = item["machine"]
    current = machine["states"][state_index]
    wrong = machine["states"][(state_index + 1) % len(machine["states"])]
    action = machine["actions"][action_index]
    symbol = adapter.instruction_symbol(action, wrong)
    interpreter = RILInterpreter(adapter, adapter.state(current))
    with pytest.raises(TypeBlockedError):
        interpreter.execute(Instruction(Primitive.ROUTE, symbol))


@pytest.mark.parametrize("name", STREAMS)
@pytest.mark.parametrize("coordinates", SAMPLE_COORDINATES)
@pytest.mark.parametrize("chart_id", list(CHARTS))
def test_stream_rechart_preserves_semantic_coordinates_and_port(compiled, name, coordinates, chart_id):
    adapter = StreamCompiledAdapter(compiled[name])
    state = adapter.state_from_normalized(coordinates, "seq", 1, "IDENTITY")
    expected_port = adapter.port(state)
    interpreter = RILInterpreter(adapter, state)
    after = interpreter.execute(Instruction(Primitive.RECHART, chart_id))
    assert adapter.port(after) == expected_port
    assert np.allclose(adapter.canonical(after), coordinates, atol=1e-12)


@pytest.mark.parametrize("name", STREAMS)
@pytest.mark.parametrize("coordinates", SAMPLE_COORDINATES)
@pytest.mark.parametrize("chart_id", list(CHARTS))
def test_stream_roundtrip_preserves_state(compiled, name, coordinates, chart_id):
    adapter = StreamCompiledAdapter(compiled[name])
    state = adapter.state_from_normalized(coordinates, "seq", 7, chart_id)
    decoded = adapter.decode(adapter.encode(state))
    assert adapter.semantic_key(decoded) == adapter.semantic_key(state)
    assert adapter.port(decoded) == adapter.port(state)


@pytest.mark.parametrize("name", STREAMS)
@pytest.mark.parametrize("coordinates", SAMPLE_COORDINATES)
@pytest.mark.parametrize("write_symbol,axis", [("PULSE_0", 0), ("PULSE_1", 1)])
def test_write_changes_exactly_declared_coordinate(compiled, name, coordinates, write_symbol, axis):
    adapter = StreamCompiledAdapter(compiled[name])
    state = adapter.state_from_normalized(coordinates, "seq", 2, "AFFINE_SWAP")
    before = adapter.canonical(state)
    interpreter = RILInterpreter(adapter, state)
    after = interpreter.execute(Instruction(Primitive.WRITE, write_symbol, {"delta": 0.75}))
    delta = adapter.canonical(after) - before
    expected = np.zeros(2)
    expected[axis] = 0.75
    assert np.allclose(delta, expected, atol=1e-12)


@pytest.mark.parametrize("name", STREAMS)
def test_route_requires_increasing_position(compiled, name):
    adapter = StreamCompiledAdapter(compiled[name])
    left = adapter.state_from_normalized((-1.0, -1.0), "seq", 5)
    right = adapter.state_from_normalized((1.0, 1.0), "seq", 4)
    symbol = adapter.instruction_symbol(left, right)
    with pytest.raises(TypeBlockedError):
        RILInterpreter(adapter, left).execute(Instruction(Primitive.ROUTE, symbol, {"next_state": right}))


@pytest.mark.parametrize("name", STREAMS)
def test_route_cannot_cross_sequence_boundary(compiled, name):
    adapter = StreamCompiledAdapter(compiled[name])
    left = adapter.state_from_normalized((-1.0, -1.0), "seq-A", 1)
    right = adapter.state_from_normalized((1.0, 1.0), "seq-B", 2)
    symbol = adapter.instruction_symbol(left, right)
    with pytest.raises(TypeBlockedError):
        RILInterpreter(adapter, left).execute(Instruction(Primitive.ROUTE, symbol, {"next_state": right}))


def test_extend_is_locked_without_certificate(compiled):
    adapter = FiniteCompiledAdapter(compiled["formal_reference_d4"])
    interpreter = RILInterpreter(adapter, adapter.state())
    with pytest.raises(ExtendLockedError):
        interpreter.execute(Instruction(Primitive.EXTEND, "TEST"))


def test_extend_requires_all_three_conditions(compiled):
    adapter = FiniteCompiledAdapter(compiled["formal_reference_d4"])
    certificates = [
        ExtensionCertificate(False, True, True, EvidenceLevel.FORMAL, "x"),
        ExtensionCertificate(True, False, True, EvidenceLevel.FORMAL, "x"),
        ExtensionCertificate(True, True, False, EvidenceLevel.FORMAL, "x"),
    ]
    for certificate in certificates:
        with pytest.raises(ExtendLockedError):
            RILInterpreter(adapter, adapter.state()).execute(Instruction(Primitive.EXTEND, "TEST"), certificate)


def test_authorized_extend_is_semantically_identity(compiled):
    adapter = FiniteCompiledAdapter(compiled["formal_reference_d4"])
    before = adapter.state("R2F")
    certificate = ExtensionCertificate(True, True, True, EvidenceLevel.FORMAL, "closed witness")
    after = RILInterpreter(adapter, before).execute(Instruction(Primitive.EXTEND, "TEST"), certificate)
    assert after == before
