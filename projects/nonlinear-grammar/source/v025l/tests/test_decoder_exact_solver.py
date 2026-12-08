from __future__ import annotations

from fractions import Fraction

import pytest

from mrk_core.decoder_negotiation import (
    CalibrationEvent,
    affine_decoder_degrees_of_freedom,
    affine_rank,
    deduplicate_events,
    exact_rank,
    fit_directional_decoder,
    map_is_identity,
    map_passes_events,
)
from mrk_core.exact_geometry import AffineMap


def _event(event_id: str, point: tuple[int, int], affine: AffineMap) -> CalibrationEvent:
    return CalibrationEvent.create(
        event_id=event_id,
        physical_probe_id=f"probe-{event_id}",
        initiator="A",
        source_center="A",
        target_center="B",
        source_point=point,
        target_point=affine.apply((Fraction(point[0]), Fraction(point[1]))),
    )


def test_exact_rank_over_rationals() -> None:
    rows = [
        [Fraction(1), Fraction(2), Fraction(3)],
        [Fraction(2), Fraction(4), Fraction(6)],
        [Fraction(0), Fraction(1), Fraction(1)],
    ]
    assert exact_rank(rows) == 2


def test_affine_rank_detects_noncollinear_triplet() -> None:
    assert affine_rank([(Fraction(0), Fraction(0)), (Fraction(1), Fraction(0)), (Fraction(0), Fraction(1))]) == 3


def test_affine_rank_detects_shared_line() -> None:
    assert affine_rank([(Fraction(0), Fraction(0)), (Fraction(1), Fraction(0)), (Fraction(3), Fraction(0))]) == 2


def test_parameter_dof_curve_is_six_four_two_zero() -> None:
    assert [affine_decoder_degrees_of_freedom(rank) for rank in range(4)] == [6, 4, 2, 0]


def test_exact_solver_recovers_shear_and_translation() -> None:
    truth = AffineMap.create("A", "B", [[2, 1], [1, 1]], ["1/2", "-1/4"])
    events = [_event("e0", (0, 0), truth), _event("e1", (1, 0), truth), _event("e2", (0, 1), truth)]
    proposal = fit_directional_decoder(events, "A", "B")
    assert proposal.status == "PROVISIONAL"
    assert proposal.affine_map is not None
    assert proposal.affine_map.matrix == truth.matrix
    assert proposal.affine_map.offset == truth.offset
    assert map_passes_events(proposal.affine_map, events)


def test_solver_refuses_collinear_calibration() -> None:
    truth = AffineMap.create("A", "B", [[2, 1], [1, 1]], [0, 0])
    events = [_event(f"e{i}", (i, 0), truth) for i in range(4)]
    proposal = fit_directional_decoder(events, "A", "B")
    assert proposal.status == "UNDERDETERMINED"
    assert proposal.affine_rank == 2
    assert proposal.degrees_of_freedom == 2


def test_solver_refuses_singular_target_map() -> None:
    singular = AffineMap.create("A", "B", [[1, 0], [2, 0]], [0, 0])
    events = [_event("e0", (0, 0), singular), _event("e1", (1, 0), singular), _event("e2", (0, 1), singular)]
    proposal = fit_directional_decoder(events, "A", "B")
    assert proposal.status == "SINGULAR_DECODER"
    assert proposal.determinant == 0


def test_duplicate_identical_events_are_counted_once() -> None:
    truth = AffineMap.create("A", "B", [[1, 1], [0, 1]], [0, 0])
    events = [_event("e0", (0, 0), truth), _event("e1", (1, 0), truth), _event("e2", (0, 1), truth)]
    unique, duplicates = deduplicate_events(events + [events[0], events[1]])
    assert len(unique) == 3
    assert duplicates == ["e0", "e1"]


def test_event_id_collision_with_changed_payload_is_refused() -> None:
    truth = AffineMap.create("A", "B", [[1, 0], [0, 1]], [0, 0])
    first = _event("same", (0, 0), truth)
    second = _event("same", (1, 0), truth)
    with pytest.raises(ValueError, match="EVENT_ID_COLLISION"):
        deduplicate_events([first, second])


def test_map_and_inverse_roundtrip_exactly() -> None:
    affine = AffineMap.create("A", "B", [[2, 1], [1, 1]], ["1/2", "-1/4"])
    assert map_is_identity(affine.then(affine.inverse()))
    assert map_is_identity(affine.inverse().then(affine))
