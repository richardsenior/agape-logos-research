from __future__ import annotations

from fractions import Fraction

from mrk_core.exact import identity, matmul
from mrk_core.network import LinearReturnNetwork
from mrk_core.primitives import p_shear, q_shear


def test_local_shears_remain_exact() -> None:
    state = (Fraction(1), Fraction(2))
    assert q_shear(state, 1, Fraction(-1)) == (Fraction(-1), Fraction(2))
    assert p_shear(state, 1, Fraction(1)) == (Fraction(1), Fraction(3))


def test_uncoupled_orientation_has_fourth_power_identity() -> None:
    network = LinearReturnNetwork.from_dict(
        {
            "name": "bare",
            "ring_count": 1,
            "edges": [],
            "ports": [{"name": "q", "terms": [{"kind": "q_difference", "left": 0, "right": 0, "coefficient": "1"}]}],
        }
    )
    orientation = network.orientation()
    assert matmul(matmul(orientation, orientation), matmul(orientation, orientation)) == identity(2)


def test_v025e_anchor_still_passes_exact_audit(protocol_result: dict[str, object], config: dict[str, object]) -> None:
    from audit.exact_birth_protocol import audit_protocol

    result = audit_protocol(protocol_result["exact_birth_layer"], config)
    assert result["structural_pass"], result["failed_checks"]


def test_v025e_anchor_still_passes_controls(protocol_result: dict[str, object]) -> None:
    from audit.exact_birth_controls import run_controls

    assert run_controls(protocol_result["exact_birth_layer"])["pass"]


def test_v025e_local_lift_named_audit_is_unchanged(protocol_result: dict[str, object]) -> None:
    from audit.exact_birth_named import audit_named_invariants

    assert audit_named_invariants(protocol_result["exact_birth_layer"])["pass"]
