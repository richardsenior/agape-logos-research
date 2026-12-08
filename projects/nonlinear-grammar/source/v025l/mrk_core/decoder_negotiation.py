from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations
from collections import deque
from typing import Iterable, Mapping, Sequence

from .exact_geometry import (
    AffineMap,
    Matrix2,
    Point,
    Q,
    det2,
    digest,
    fraction_text,
    identity2,
    mat_mul,
    mat_vec,
    point_add,
    point_sub,
    q,
)


def _point(values: Sequence[object]) -> Point:
    if len(values) != 2:
        raise ValueError("expected 2D point")
    return (q(values[0]), q(values[1]))


def _matrix_from_columns(left: Point, right: Point) -> Matrix2:
    return ((left[0], right[0]), (left[1], right[1]))


def _matrix_substitute_column(matrix: Matrix2, column: Point, index: int) -> Matrix2:
    if index == 0:
        return ((column[0], matrix[0][1]), (column[1], matrix[1][1]))
    if index == 1:
        return ((matrix[0][0], column[0]), (matrix[1][0], column[1]))
    raise IndexError(index)


def exact_rank(rows: Sequence[Sequence[Q]]) -> int:
    """Exact Gaussian rank over Q."""
    if not rows:
        return 0
    width = len(rows[0])
    work = [list(row) for row in rows]
    if any(len(row) != width for row in work):
        raise ValueError("ragged matrix")
    rank = 0
    col = 0
    while rank < len(work) and col < width:
        pivot = next((idx for idx in range(rank, len(work)) if work[idx][col] != 0), None)
        if pivot is None:
            col += 1
            continue
        work[rank], work[pivot] = work[pivot], work[rank]
        pivot_value = work[rank][col]
        work[rank] = [value / pivot_value for value in work[rank]]
        for idx in range(len(work)):
            if idx == rank:
                continue
            factor = work[idx][col]
            if factor == 0:
                continue
            work[idx] = [value - factor * pivot_row for value, pivot_row in zip(work[idx], work[rank])]
        rank += 1
        col += 1
    return rank


def affine_rank(points: Sequence[Point]) -> int:
    return exact_rank([[point[0], point[1], Fraction(1)] for point in points])


def affine_decoder_degrees_of_freedom(rank: int) -> int:
    if rank < 0 or rank > 3:
        raise ValueError(rank)
    return 2 * (3 - rank)


def triangle_double_area(a: Point, b: Point, c: Point) -> Q:
    return abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]))


def _spread_score(points: Sequence[Point]) -> Q:
    if len(points) < 2:
        return Fraction(0)
    best = Fraction(0)
    for a, b in combinations(points, 2):
        dx = a[0] - b[0]
        dy = a[1] - b[1]
        best = max(best, dx * dx + dy * dy)
    return best


def _simplex_score(points: Sequence[Point]) -> Q:
    if len(points) >= 3:
        return max((triangle_double_area(*triple) for triple in combinations(points, 3)), default=Fraction(0))
    return _spread_score(points)


@dataclass(frozen=True)
class CalibrationEvent:
    event_id: str
    physical_probe_id: str
    initiator: str
    source_center: str
    target_center: str
    source_point: Point
    target_point: Point
    physical_cost: Q
    epoch: int
    root_digest: str

    @staticmethod
    def create(
        *,
        event_id: str,
        physical_probe_id: str,
        initiator: str,
        source_center: str,
        target_center: str,
        source_point: Sequence[object] | Point,
        target_point: Sequence[object] | Point,
        physical_cost: object = 1,
        epoch: int = 0,
    ) -> "CalibrationEvent":
        source = _point(source_point)
        target = _point(target_point)
        payload = {
            "event_id": event_id,
            "physical_probe_id": physical_probe_id,
            "initiator": initiator,
            "source_center": source_center,
            "target_center": target_center,
            "source_point": [fraction_text(v) for v in source],
            "target_point": [fraction_text(v) for v in target],
            "physical_cost": fraction_text(q(physical_cost)),
            "epoch": int(epoch),
        }
        return CalibrationEvent(
            event_id=event_id,
            physical_probe_id=physical_probe_id,
            initiator=initiator,
            source_center=source_center,
            target_center=target_center,
            source_point=source,
            target_point=target,
            physical_cost=q(physical_cost),
            epoch=int(epoch),
            root_digest=digest(payload),
        )

    def rechart(self, source_gauge: AffineMap, target_gauge: AffineMap) -> "CalibrationEvent":
        if source_gauge.source != self.source_center or source_gauge.target != self.source_center:
            raise ValueError("source gauge chart mismatch")
        if target_gauge.source != self.target_center or target_gauge.target != self.target_center:
            raise ValueError("target gauge chart mismatch")
        return CalibrationEvent.create(
            event_id=self.event_id,
            physical_probe_id=self.physical_probe_id,
            initiator=self.initiator,
            source_center=self.source_center,
            target_center=self.target_center,
            source_point=source_gauge.apply(self.source_point),
            target_point=target_gauge.apply(self.target_point),
            physical_cost=self.physical_cost,
            epoch=self.epoch,
        )

    def to_dict(self) -> dict[str, object]:
        return {
            "event_id": self.event_id,
            "physical_probe_id": self.physical_probe_id,
            "initiator": self.initiator,
            "source_center": self.source_center,
            "target_center": self.target_center,
            "source_point": [fraction_text(v) for v in self.source_point],
            "target_point": [fraction_text(v) for v in self.target_point],
            "physical_cost": fraction_text(self.physical_cost),
            "epoch": self.epoch,
            "root_digest": self.root_digest,
        }


def deduplicate_events(events: Iterable[CalibrationEvent]) -> tuple[list[CalibrationEvent], list[str]]:
    unique: list[CalibrationEvent] = []
    duplicates: list[str] = []
    seen: dict[str, str] = {}
    for event in events:
        prior = seen.get(event.event_id)
        if prior is None:
            seen[event.event_id] = event.root_digest
            unique.append(event)
        elif prior == event.root_digest:
            duplicates.append(event.event_id)
        else:
            raise ValueError(f"EVENT_ID_COLLISION_WITH_DIFFERENT_PAYLOAD:{event.event_id}")
    return unique, duplicates


def select_calibration_basis(events: Sequence[CalibrationEvent], target_rank: int = 3) -> dict[str, object]:
    unique, duplicates = deduplicate_events(events)
    selected: list[CalibrationEvent] = []
    remaining = list(sorted(unique, key=lambda event: event.event_id))
    trajectory: list[dict[str, object]] = []
    while remaining and affine_rank([event.source_point for event in selected]) < target_rank:
        scored: list[tuple[tuple[Q, Q, Q], CalibrationEvent]] = []
        for event in remaining:
            trial_points = [row.source_point for row in selected] + [event.source_point]
            trial_rank = affine_rank(trial_points)
            score = (Fraction(trial_rank), _simplex_score(trial_points), -event.physical_cost)
            scored.append((score, event))
        best_score = max(score for score, _ in scored)
        chosen = next(event for score, event in scored if score == best_score)
        before = affine_rank([event.source_point for event in selected])
        selected.append(chosen)
        remaining = [event for event in remaining if event.event_id != chosen.event_id]
        after = affine_rank([event.source_point for event in selected])
        trajectory.append(
            {
                "step": len(selected),
                "event_id": chosen.event_id,
                "rank_before": before,
                "rank_after": after,
                "degrees_of_freedom_after": affine_decoder_degrees_of_freedom(after),
                "simplex_score": fraction_text(_simplex_score([event.source_point for event in selected])),
                "physical_cost": fraction_text(chosen.physical_cost),
            }
        )
    return {
        "selected": selected,
        "selected_event_ids": [event.event_id for event in selected],
        "duplicate_event_ids": duplicates,
        "final_rank": affine_rank([event.source_point for event in selected]),
        "degrees_of_freedom": affine_decoder_degrees_of_freedom(
            affine_rank([event.source_point for event in selected])
        ),
        "trajectory": trajectory,
    }


def _derive_affine_from_triplet(
    source_center: str,
    target_center: str,
    events: Sequence[CalibrationEvent],
) -> AffineMap:
    if len(events) != 3:
        raise ValueError("exact triplet required")
    p0, p1, p2 = (event.source_point for event in events)
    q0, q1, q2 = (event.target_point for event in events)
    x_basis = _matrix_from_columns(point_sub(p1, p0), point_sub(p2, p0))
    determinant = det2(x_basis)
    if determinant == 0:
        raise ValueError("affine basis is collinear")
    y_basis = _matrix_from_columns(point_sub(q1, q0), point_sub(q2, q0))
    # Exact 2x2 right multiplication by inverse through Cramer's formula.
    x_inverse = (
        (x_basis[1][1] / determinant, -x_basis[0][1] / determinant),
        (-x_basis[1][0] / determinant, x_basis[0][0] / determinant),
    )
    matrix = mat_mul(y_basis, x_inverse)
    offset_raw = point_sub(q0, mat_vec(matrix, p0))
    return AffineMap.create(source_center, target_center, matrix, offset_raw)


def map_is_identity(affine: AffineMap) -> bool:
    return affine.matrix == identity2() and affine.offset == (Fraction(0), Fraction(0))


def maps_equal(left: AffineMap, right: AffineMap) -> bool:
    return (
        left.source == right.source
        and left.target == right.target
        and left.matrix == right.matrix
        and left.offset == right.offset
    )


def map_passes_events(affine: AffineMap, events: Sequence[CalibrationEvent]) -> bool:
    return all(
        event.source_center == affine.source
        and event.target_center == affine.target
        and affine.apply(event.source_point) == event.target_point
        for event in events
    )


@dataclass(frozen=True)
class DirectionalDecoderProposal:
    source_center: str
    target_center: str
    status: str
    affine_rank: int
    degrees_of_freedom: int
    determinant: Q | None
    orientation_parity: int | None
    affine_map: AffineMap | None
    selected_event_ids: tuple[str, ...]
    all_training_event_ids: tuple[str, ...]
    duplicate_event_ids: tuple[str, ...]
    schedule: tuple[Mapping[str, object], ...]
    training_fit_exact: bool
    refusal_reason: str | None
    proposal_id: str

    def to_dict(self) -> dict[str, object]:
        return {
            "source_center": self.source_center,
            "target_center": self.target_center,
            "status": self.status,
            "affine_rank": self.affine_rank,
            "degrees_of_freedom": self.degrees_of_freedom,
            "determinant": None if self.determinant is None else fraction_text(self.determinant),
            "orientation_parity": self.orientation_parity,
            "affine_map": None if self.affine_map is None else self.affine_map.to_dict(),
            "selected_event_ids": list(self.selected_event_ids),
            "all_training_event_ids": list(self.all_training_event_ids),
            "duplicate_event_ids": list(self.duplicate_event_ids),
            "schedule": [dict(row) for row in self.schedule],
            "training_fit_exact": self.training_fit_exact,
            "refusal_reason": self.refusal_reason,
            "proposal_id": self.proposal_id,
        }


def fit_directional_decoder(
    events: Sequence[CalibrationEvent], source_center: str, target_center: str
) -> DirectionalDecoderProposal:
    unique, duplicates = deduplicate_events(events)
    if any(event.source_center != source_center or event.target_center != target_center for event in unique):
        raise ValueError("directional event chart mismatch")
    selection = select_calibration_basis(unique)
    rank = int(selection["final_rank"])
    dof = int(selection["degrees_of_freedom"])
    selected = list(selection["selected"])
    base_payload = {
        "source": source_center,
        "target": target_center,
        "selected": selection["selected_event_ids"],
        "all": [event.event_id for event in unique],
    }
    if rank < 3:
        return DirectionalDecoderProposal(
            source_center,
            target_center,
            "UNDERDETERMINED",
            rank,
            dof,
            None,
            None,
            None,
            tuple(selection["selected_event_ids"]),
            tuple(event.event_id for event in unique),
            tuple(duplicates),
            tuple(selection["trajectory"]),
            False,
            "AFFINE_RANK_BELOW_THREE",
            f"proposal-{digest(base_payload)[:20]}",
        )
    try:
        affine = _derive_affine_from_triplet(source_center, target_center, selected[:3])
    except ValueError as exc:
        return DirectionalDecoderProposal(
            source_center,
            target_center,
            "REFUSED",
            rank,
            dof,
            None,
            None,
            None,
            tuple(selection["selected_event_ids"]),
            tuple(event.event_id for event in unique),
            tuple(duplicates),
            tuple(selection["trajectory"]),
            False,
            str(exc),
            f"proposal-{digest(base_payload)[:20]}",
        )
    training_fit = map_passes_events(affine, unique)
    determinant = det2(affine.matrix)
    if not training_fit:
        status = "TRAINING_INCONSISTENT"
        refusal = "NO_SINGLE_AFFINE_DECODER_FITS_ALL_TRAINING_RETURNS"
    elif determinant == 0:
        status = "SINGULAR_DECODER"
        refusal = "DECODER_HAS_NO_RECIPROCAL_INVERSE"
    else:
        status = "PROVISIONAL"
        refusal = None
    parity = None if determinant == 0 else (1 if determinant > 0 else -1)
    payload = {**base_payload, "map": affine.to_dict(), "status": status}
    return DirectionalDecoderProposal(
        source_center,
        target_center,
        status,
        rank,
        dof,
        determinant,
        parity,
        affine,
        tuple(selection["selected_event_ids"]),
        tuple(event.event_id for event in unique),
        tuple(duplicates),
        tuple(selection["trajectory"]),
        training_fit,
        refusal,
        f"proposal-{digest(payload)[:20]}",
    )


@dataclass(frozen=True)
class ReciprocalNegotiation:
    left: str
    right: str
    forward: DirectionalDecoderProposal
    reverse: DirectionalDecoderProposal
    status: str
    reciprocal_roundtrip_exact: bool
    independent_directional_roots: bool
    forward_holdout_exact: bool
    reverse_holdout_exact: bool
    certified_link_id: str | None
    refusal_reason: str | None

    @property
    def certified(self) -> bool:
        return self.status == "CERTIFIED"

    def to_dict(self) -> dict[str, object]:
        return {
            "left": self.left,
            "right": self.right,
            "forward": self.forward.to_dict(),
            "reverse": self.reverse.to_dict(),
            "status": self.status,
            "reciprocal_roundtrip_exact": self.reciprocal_roundtrip_exact,
            "independent_directional_roots": self.independent_directional_roots,
            "forward_holdout_exact": self.forward_holdout_exact,
            "reverse_holdout_exact": self.reverse_holdout_exact,
            "certified_link_id": self.certified_link_id,
            "refusal_reason": self.refusal_reason,
        }


def negotiate_reciprocal_link(
    *,
    left: str,
    right: str,
    forward_training: Sequence[CalibrationEvent],
    reverse_training: Sequence[CalibrationEvent],
    forward_holdout: Sequence[CalibrationEvent],
    reverse_holdout: Sequence[CalibrationEvent],
) -> ReciprocalNegotiation:
    forward = fit_directional_decoder(forward_training, left, right)
    reverse = fit_directional_decoder(reverse_training, right, left)
    forward_roots = {event.root_digest for event in forward_training}
    reverse_roots = {event.root_digest for event in reverse_training}
    independent = bool(forward_roots and reverse_roots and forward_roots.isdisjoint(reverse_roots))
    reciprocal = False
    forward_holdout_exact = False
    reverse_holdout_exact = False
    reason: str | None = None
    if forward.status != "PROVISIONAL":
        reason = f"FORWARD_{forward.status}"
    elif reverse.status != "PROVISIONAL":
        reason = f"REVERSE_{reverse.status}"
    elif not independent:
        reason = "DIRECTIONAL_PROPOSALS_SHARE_ROOT_EVIDENCE"
    else:
        assert forward.affine_map is not None and reverse.affine_map is not None
        reciprocal = map_is_identity(forward.affine_map.then(reverse.affine_map)) and map_is_identity(
            reverse.affine_map.then(forward.affine_map)
        )
        forward_holdout_exact = map_passes_events(forward.affine_map, forward_holdout)
        reverse_holdout_exact = map_passes_events(reverse.affine_map, reverse_holdout)
        if not reciprocal:
            reason = "RECIPROCAL_ROUNDTRIP_MISMATCH"
        elif not forward_holdout_exact or not reverse_holdout_exact:
            reason = "INDEPENDENT_HOLDOUT_FAILURE"
    if reason is None:
        status = "CERTIFIED"
        payload = {
            "left": left,
            "right": right,
            "forward": forward.affine_map.to_dict() if forward.affine_map else None,
            "reverse": reverse.affine_map.to_dict() if reverse.affine_map else None,
            "forward_roots": sorted(forward_roots),
            "reverse_roots": sorted(reverse_roots),
        }
        link_id = f"negotiated-link-{digest(payload)[:20]}"
    else:
        status = "REFUSED"
        link_id = None
    return ReciprocalNegotiation(
        left,
        right,
        forward,
        reverse,
        status,
        reciprocal,
        independent,
        forward_holdout_exact,
        reverse_holdout_exact,
        link_id,
        reason,
    )


class NegotiatedAtlas:
    """Atlas made only from mutually certified directional proposals."""

    def __init__(self, negotiations: Sequence[ReciprocalNegotiation]):
        self.negotiations = tuple(negotiations)
        self._maps: dict[tuple[str, str], AffineMap] = {}
        self._link_ids: dict[tuple[str, str], str] = {}
        self._neighbors: dict[str, set[str]] = {}
        for negotiation in negotiations:
            if not negotiation.certified:
                continue
            assert negotiation.forward.affine_map is not None
            assert negotiation.reverse.affine_map is not None
            assert negotiation.certified_link_id is not None
            for source, target, affine in (
                (negotiation.left, negotiation.right, negotiation.forward.affine_map),
                (negotiation.right, negotiation.left, negotiation.reverse.affine_map),
            ):
                if (source, target) in self._maps:
                    raise ValueError(f"duplicate negotiated edge {source}->{target}")
                self._maps[(source, target)] = affine
                self._link_ids[(source, target)] = negotiation.certified_link_id
                self._neighbors.setdefault(source, set()).add(target)
                self._neighbors.setdefault(target, set())

    @property
    def centers(self) -> tuple[str, ...]:
        return tuple(sorted(self._neighbors))

    def neighbors(self, center: str) -> tuple[str, ...]:
        return tuple(sorted(self._neighbors.get(center, set())))

    def direct_map(self, source: str, target: str) -> AffineMap:
        try:
            return self._maps[(source, target)]
        except KeyError as exc:
            raise KeyError(f"no certified decoder edge {source}->{target}") from exc

    def shortest_path(self, source: str, target: str, *, forbidden_edge: tuple[str, str] | None = None) -> tuple[str, ...]:
        if source == target:
            return (source,)
        queue: deque[tuple[str, tuple[str, ...]]] = deque([(source, (source,))])
        seen = {source}
        while queue:
            node, path = queue.popleft()
            for neighbor in self.neighbors(node):
                if forbidden_edge is not None and (node, neighbor) == forbidden_edge:
                    continue
                if neighbor in seen:
                    continue
                new_path = path + (neighbor,)
                if neighbor == target:
                    return new_path
                seen.add(neighbor)
                queue.append((neighbor, new_path))
        raise KeyError(f"no certified path {source}->{target}")

    def compose_path(self, path: Sequence[str]) -> AffineMap:
        if not path:
            raise ValueError("empty path")
        if len(path) == 1:
            return AffineMap.create(path[0], path[0], identity2(), [0, 0])
        result = self.direct_map(path[0], path[1])
        for source, target in zip(path[1:], path[2:]):
            result = result.then(self.direct_map(source, target))
        return result

    def cycle_holonomy(self, cycle: Sequence[str]) -> AffineMap:
        if len(cycle) < 2 or cycle[0] != cycle[-1]:
            raise ValueError("cycle must repeat its starting center")
        return self.compose_path(cycle)

    def cycle_is_flat(self, cycle: Sequence[str]) -> bool:
        return map_is_identity(self.cycle_holonomy(cycle))

    def atlas_digest(self) -> str:
        payload = [
            {
                "source": source,
                "target": target,
                "map": affine.to_dict(),
                "link_id": self._link_ids[(source, target)],
            }
            for (source, target), affine in sorted(self._maps.items())
        ]
        return digest(payload)

    def to_dict(self) -> dict[str, object]:
        return {
            "centers": list(self.centers),
            "certified_directional_edge_count": len(self._maps),
            "atlas_digest": self.atlas_digest(),
            "edges": [
                {
                    "source": source,
                    "target": target,
                    "map": affine.to_dict(),
                    "link_id": self._link_ids[(source, target)],
                }
                for (source, target), affine in sorted(self._maps.items())
            ],
        }


def gauge_covariant_decoder(decoder: AffineMap, source_gauge: AffineMap, target_gauge: AffineMap) -> AffineMap:
    """G_target ∘ decoder ∘ G_source^{-1}."""
    return source_gauge.inverse().then(decoder).then(target_gauge)
