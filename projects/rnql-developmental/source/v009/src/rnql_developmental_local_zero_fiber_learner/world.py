"""Deterministic hidden world for the moving-zero/fiber-splitting witness.

The learner is not allowed to import hidden coordinates or action names from
this module.  They are used only after the pre-unblind fingerprint.
"""
from __future__ import annotations

from collections import deque
import hashlib
from itertools import product

from .exact import Coordinate, MultiView, Vector, advance, all_coordinates, canonical_cycle_word
from .model import HiddenTruth, TraceSample, TraceStream, WorldBundle

PHASE_COUNTS = (3, 4, 5)
MISSING_COORDINATES = (
    (0, 0, 4),
    (0, 2, 4),
    (1, 1, 4),
    (1, 3, 4),
    (2, 0, 4),
    (2, 3, 4),
)
NOISE_RADIUS = 2

# Relative direction cycles.  All have one positive winding but different local
# curvature words.  The first and last direction coincide.
MOTIFS = {
    "A_CONTEXTUAL": (0, 1, 2, 3, 4, 5, 6, 7, 0),
    "B_AXIS4": (0, 2, 3, 5, 6, 0),
    "C_AXIS5": (0, 1, 3, 4, 6, 7, 0),
}

DIRS = (
    (1, 0),
    (1, 1),
    (0, 1),
    (-1, 1),
    (-1, 0),
    (-1, -1),
    (0, -1),
    (1, -1),
)


def hidden_action_target(coordinate: Coordinate, action: str) -> Coordinate:
    a, b, c = coordinate
    if action == "A_CONTEXTUAL":
        if c < 2:
            return ((a + 1) % 3, b, c)
        return ((a + 1) % 3, (b + 1) % 4, c)
    if action == "B_AXIS4":
        return (a, (b + 1) % 4, c)
    if action == "C_AXIS5":
        return (a, b, (c + 1) % 5)
    raise KeyError(action)


def hidden_variant(coordinate: Coordinate, action: str) -> str:
    if action != "A_CONTEXTUAL":
        return action
    return "A_RETURN3" if coordinate[2] < 2 else "A_RETURN12"


def _view_one(coordinate: Coordinate) -> Vector:
    a, b, _ = coordinate
    return (
        1000 * (a + 2 * b + 3 * a * b),
        1000 * (a * a + b + 2 * a * b),
        1000 * (2 * a + b * b + a * b),
    )


def _view_two(coordinate: Coordinate) -> Vector:
    _, b, c = coordinate
    return (
        1000 * (b + 2 * c + 2 * b * c),
        1000 * (b * b + c + 3 * b * c),
        1000 * (2 * b + c * c + b * c),
    )


def observe_center(coordinate: Coordinate) -> MultiView:
    return (_view_one(coordinate), _view_two(coordinate))


def _base5_pattern(index: int, width: int) -> Vector:
    value = index
    digits: list[int] = []
    for _ in range(width):
        digits.append(value % 5 - 2)
        value //= 5
    if value:
        value %= 5 ** width
        return _base5_pattern(value, width)
    return tuple(digits)


class _ObservationFactory:
    def __init__(self) -> None:
        self.counters = {coordinate: 0 for coordinate in all_coordinates(PHASE_COUNTS)}
        self.truth: dict[str, Coordinate] = {}

    def views(self, coordinate: Coordinate, observation_id: str) -> MultiView:
        if observation_id in self.truth:
            raise ValueError("duplicate observation id")
        center = observe_center(coordinate)
        width = sum(len(view) for view in center)
        count = self.counters[coordinate]
        self.counters[coordinate] += 1
        if count == 0:
            noise = tuple(-NOISE_RADIUS for _ in range(width))
        elif count == 1:
            noise = tuple(NOISE_RADIUS for _ in range(width))
        else:
            noise = _base5_pattern(count - 2, width)
        output: list[Vector] = []
        offset = 0
        for view in center:
            block = noise[offset : offset + len(view)]
            output.append(tuple(value + delta for value, delta in zip(view, block, strict=True)))
            offset += len(view)
        self.truth[observation_id] = coordinate
        return tuple(output)


def _observed() -> set[Coordinate]:
    return set(all_coordinates(PHASE_COUNTS)) - set(MISSING_COORDINATES)


def _all_edges(observed_only: bool) -> tuple[tuple[Coordinate, str, Coordinate], ...]:
    observed = _observed()
    output: list[tuple[Coordinate, str, Coordinate]] = []
    for source in all_coordinates(PHASE_COUNTS):
        if observed_only and source not in observed:
            continue
        for action in sorted(MOTIFS):
            target = hidden_action_target(source, action)
            if observed_only and target not in observed:
                continue
            output.append((source, action, target))
    return tuple(output)


def _primitive_edge(source: Coordinate, action: str) -> bool:
    return action != "A_CONTEXTUAL" or source[2] < 2


def _selected_edges() -> tuple[tuple[Coordinate, str, Coordinate], ...]:
    observed = _observed()
    full = tuple(edge for edge in _all_edges(True))
    primitive = tuple(edge for edge in full if _primitive_edge(edge[0], edge[1]))

    incident: dict[Coordinate, list[tuple[Coordinate, str, Coordinate]]] = {state: [] for state in observed}
    for edge in primitive:
        source, _, target = edge
        incident[source].append(edge)
        incident[target].append(edge)

    root = (0, 0, 0)
    seen = {root}
    queue: deque[Coordinate] = deque((root,))
    selected: set[tuple[Coordinate, str, Coordinate]] = set()
    while queue:
        state = queue.popleft()
        for edge in sorted(incident[state]):
            source, _, target = edge
            neighbour = target if state == source else source
            if neighbour not in seen:
                seen.add(neighbour)
                queue.append(neighbour)
                selected.add(edge)
    if seen != observed:
        raise AssertionError("primitive observed graph is disconnected")

    # All contextual-A edges are retained so its one coarse fiber can be split
    # by return behavior.  The global atlas remains incomplete because six
    # states and most B/C edges are withheld.
    selected.update(edge for edge in full if edge[1] == "A_CONTEXTUAL")

    # Exact return witnesses for the three primitive axes.
    for a in range(3):
        source = (a, 0, 0)
        selected.add((source, "A_CONTEXTUAL", hidden_action_target(source, "A_CONTEXTUAL")))
    for b in range(4):
        source = (0, b, 0)
        selected.add((source, "B_AXIS4", hidden_action_target(source, "B_AXIS4")))
    for c in range(5):
        source = (2, 2, c)
        if source in observed and hidden_action_target(source, "C_AXIS5") in observed:
            selected.add((source, "C_AXIS5", hidden_action_target(source, "C_AXIS5")))

    # Two complete long-return A orbits at c=2 and c=3.
    for c in (2, 3):
        source = (0, 0, c)
        for _ in range(12):
            target = hidden_action_target(source, "A_CONTEXTUAL")
            selected.add((source, "A_CONTEXTUAL", target))
            source = target

    # Stable deterministic partial support for B/C.
    for edge in full:
        if edge in selected or edge[1] == "A_CONTEXTUAL":
            continue
        digest = hashlib.sha256(repr(edge).encode("utf-8")).digest()
        if int.from_bytes(digest[:4], "big") % 100 < 24:
            selected.add(edge)
    return tuple(sorted(selected))


def _speed_profile(length: int) -> tuple[int, ...]:
    peak = length // 2
    return tuple(56 + 11 * (index + 1) if index <= peak else 56 + 11 * (length - index) for index in range(length))


def _repeat_count(stream_index: int, episode_index: int, edge_index: int, length: int) -> int:
    if edge_index in (0, length - 1, length // 2):
        return 1
    return 1 + ((stream_index + 2 * episode_index + edge_index) % 3)


def _motor_noise(sample_index: int, stream_index: int) -> tuple[int, int]:
    return (
        ((sample_index + stream_index) % 3) - 1,
        ((2 * sample_index + stream_index) % 3) - 1,
    )


def _episode_directions(action: str, rotation: int, stream_index: int, episode_index: int) -> tuple[tuple[int, int], ...]:
    motif = MOTIFS[action]
    profile = _speed_profile(len(motif))
    output: list[tuple[int, int]] = []
    for edge_index, (direction, scale) in enumerate(zip(motif, profile, strict=True)):
        repeat = _repeat_count(stream_index, episode_index, edge_index, len(motif))
        for repetition in range(repeat):
            # Keep one unique energy maximum.
            local_scale = scale - repetition
            output.append(((direction + rotation) % 8, local_scale))
    return tuple(output)


def _make_stream(
    factory: _ObservationFactory,
    source_id: str,
    start_state: Coordinate,
    actions: tuple[str, ...],
    stream_index: int,
) -> tuple[TraceStream, Coordinate]:
    if not actions:
        raise ValueError("stream requires at least one action")
    rotation = stream_index % 8
    true_position = [100000 * (stream_index + 1), -70000 * (stream_index + 1)]
    tick = 0
    state = start_state
    samples: list[TraceSample] = []

    observation_id = f"{source_id}:{tick}"
    noise = _motor_noise(0, stream_index)
    samples.append(
        TraceSample(
            tick=tick,
            motor=(true_position[0] + noise[0], true_position[1] + noise[1]),
            views=factory.views(state, observation_id),
            source_id=source_id,
        )
    )
    sample_index = 0
    for episode_index, action in enumerate(actions):
        edges = _episode_directions(action, rotation, stream_index, episode_index)
        target = hidden_action_target(state, action)
        for edge_index, (direction_index, scale) in enumerate(edges):
            dx, dy = DIRS[direction_index]
            # A moving carrier: position never returns even when the local
            # tangent/curvature loop closes.
            true_position[0] += scale * dx + 3
            true_position[1] += scale * dy + 2
            tick += 1
            sample_index += 1
            visible_state = target if edge_index == len(edges) - 1 else state
            observation_id = f"{source_id}:{tick}"
            noise = _motor_noise(sample_index, stream_index)
            samples.append(
                TraceSample(
                    tick=tick,
                    motor=(true_position[0] + noise[0], true_position[1] + noise[1]),
                    views=factory.views(visible_state, observation_id),
                    source_id=source_id,
                )
            )
        state = target
    return TraceStream(source_id=source_id, samples=tuple(samples)), state


def _edge_streams(
    factory: _ObservationFactory,
    edges: tuple[tuple[Coordinate, str, Coordinate], ...],
    prefix: str,
    start_index: int,
) -> tuple[TraceStream, ...]:
    output: list[TraceStream] = []
    for offset, (source, action, target) in enumerate(edges):
        stream, final = _make_stream(factory, f"{prefix}_{offset:04d}", source, (action,), start_index + offset)
        if final != target:
            raise AssertionError("stream endpoint mismatch")
        output.append(stream)
    return tuple(output)


def _long_stream(factory: _ObservationFactory, selected: set[tuple[Coordinate, str, Coordinate]]) -> TraceStream:
    state = (0, 0, 0)
    actions: list[str] = []
    preferred = ("A_CONTEXTUAL", "B_AXIS4", "C_AXIS5", "A_CONTEXTUAL", "C_AXIS5", "B_AXIS4")
    for step in range(72):
        for shift in range(len(preferred)):
            action = preferred[(step + shift) % len(preferred)]
            target = hidden_action_target(state, action)
            if (state, action, target) in selected:
                actions.append(action)
                state = target
                break
        else:
            break
    stream, _ = _make_stream(factory, "TRAIN_UNINTERRUPTED_0000", (0, 0, 0), tuple(actions), 9000)
    return stream


def build_world() -> WorldBundle:
    observed = _observed()
    selected = _selected_edges()
    factory = _ObservationFactory()
    train_streams = list(_edge_streams(factory, selected, "TRAIN_EDGE", 0))
    train_streams.append(_long_stream(factory, set(selected)))

    heldout = tuple(edge for edge in _all_edges(False) if edge not in set(selected))
    # Include every missing state and both contextual variants while keeping the
    # evaluation finite.
    chosen: list[tuple[Coordinate, str, Coordinate]] = []
    covered_missing: set[Coordinate] = set()
    for edge in heldout:
        source, action, target = edge
        if source in MISSING_COORDINATES or target in MISSING_COORDINATES:
            chosen.append(edge)
            covered_missing.update({state for state in (source, target) if state in MISSING_COORDINATES})
    for edge in heldout:
        if len(chosen) >= 96:
            break
        if edge not in chosen:
            chosen.append(edge)
    if covered_missing != set(MISSING_COORDINATES):
        raise AssertionError("holdout must touch every missing coordinate")
    holdout_streams = _edge_streams(factory, tuple(chosen), "HOLDOUT_EDGE", 20000)

    centers = tuple((coordinate, observe_center(coordinate)) for coordinate in all_coordinates(PHASE_COUNTS))
    signatures = tuple(
        sorted(
            (
                _canonical_hidden_signature(action),
                action,
            )
            for action in MOTIFS
        )
    )
    variants = tuple(
        (coordinate, hidden_variant(coordinate, "A_CONTEXTUAL"))
        for coordinate in all_coordinates(PHASE_COUNTS)
    )
    return WorldBundle(
        train_streams=tuple(train_streams),
        holdout_streams=holdout_streams,
        truth=HiddenTruth(
            phase_counts=PHASE_COUNTS,
            missing_coordinates=MISSING_COORDINATES,
            observation_to_coordinate=tuple(sorted(factory.truth.items())),
            signature_to_hidden_name=signatures,
            contextual_variant_by_coordinate=variants,
            full_centers=centers,
        ),
    )


def _canonical_hidden_signature(action: str) -> tuple[int, ...]:
    motif = MOTIFS[action]
    turns: list[int] = []
    for left, right in zip(motif, motif[1:]):
        raw = (right - left) % 8
        if raw > 4:
            raw -= 8
        turns.append(raw)
    return canonical_cycle_word(tuple(turns))


def public_contract() -> dict[str, object]:
    return {
        "visible": (
            "uninterrupted noisy motor position",
            "two opaque observer views",
            "tick",
            "source_id",
        ),
        "hidden_until_unblind": (
            "action names",
            "episode boundaries",
            "global state coordinates",
            "contextual split rule",
            "missing states",
            "observer formula",
            "noise radius",
        ),
        "structural_assumptions": (
            "one motor generator is a locally closed oriented tangent loop",
            "world state commits only at a detected local loop return",
            "the moving carrier prevents a shared spatial rest point",
            "bounded nuisance is inferred from within-loop repeated readbacks",
            "the latent finite atlas is generated by three return families",
            "the observer belongs to the frozen constant/additive/pairwise hierarchy",
        ),
    }


__all__ = [
    "DIRS", "MISSING_COORDINATES", "MOTIFS", "NOISE_RADIUS",
    "PHASE_COUNTS", "build_world", "hidden_action_target", "hidden_variant",
    "observe_center", "public_contract",
]
