"""Synthetic continuous motor/world stream for the v0.8 gate.

The learner sees only sampled motor positions and observer readbacks.  Hidden
names below are retained exclusively for post-unblind evaluation.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import hashlib
from math import gcd
from typing import Iterable

from .group import (
    HIDDEN_A,
    HIDDEN_A_INV,
    HIDDEN_B,
    HIDDEN_B_INV,
    Matrix,
    canonical_matrix_key,
    enumerate_hidden_group,
    identity,
    inverse,
    multiply,
    upper_coordinates,
)
from .model import HiddenTruth, MultiView, TraceSample, TraceStream, WorldBundle
from .motor import canonical_signature

REST = (0, 0)

_BASE_PATHS: dict[str, tuple[tuple[int, int], ...]] = {
    "I": ((0, 0), (1, 1), (0, 2), (-1, 1), (0, 0)),
    "A": ((0, 0), (2, 0), (2, 2), (0, 2), (0, 0)),
    "A_INV": ((0, 0), (0, 2), (2, 2), (2, 0), (0, 0)),
    "B": ((0, 0), (2, 0), (3, 1), (2, 3), (0, 3), (-1, 1), (0, 0)),
    "B_INV": ((0, 0), (-1, 1), (0, 3), (2, 3), (3, 1), (2, 0), (0, 0)),
}

_HIDDEN_ACTIONS: dict[str, Matrix] = {
    "I": identity(),
    "A": HIDDEN_A,
    "A_INV": HIDDEN_A_INV,
    "B": HIDDEN_B,
    "B_INV": HIDDEN_B_INV,
}


def _stable_digits(label: str, width: int) -> tuple[int, ...]:
    digest = hashlib.sha256(label.encode("utf-8")).digest()
    return tuple(digest[index] for index in range(width))


def _jitter(source_id: str, tick: int, width: int, view_index: int) -> tuple[int, ...]:
    digits = _stable_digits(f"{source_id}|{tick}|{view_index}", width)
    return tuple((value % 5) - 2 for value in digits)


def center_views(state: Matrix) -> MultiView:
    a12, a13, a14, a23, a24, a34 = upper_coordinates(state)
    scale = 1000
    return (
        (
            scale * a12 + 17 * a13 * a14,
            scale * a13 + 13 * a12 * a14,
            scale * a14 + 19 * a12 * a13,
        ),
        (
            scale * a23 + 11 * a24 * a34,
            scale * a24 + 13 * a23 * a34,
            scale * a34 + 17 * a23 * a24,
        ),
    )


def observe(state: Matrix, source_id: str, tick: int) -> MultiView:
    center = center_views(state)
    return tuple(
        tuple(value + noise for value, noise in zip(view, _jitter(source_id, tick, len(view), index), strict=True))
        for index, view in enumerate(center)
    )


def _interpolate_path(path: tuple[tuple[int, int], ...], scale: int, dwell_seed: int) -> tuple[tuple[int, int], ...]:
    if scale < 1:
        raise ValueError("scale must be positive")
    scaled = tuple((scale * x, scale * y) for x, y in path)
    output: list[tuple[int, int]] = [scaled[0]]
    for edge_index, (left, right) in enumerate(zip(scaled, scaled[1:])):
        dx = right[0] - left[0]
        dy = right[1] - left[1]
        steps = gcd(abs(dx), abs(dy))
        if steps == 0:
            continue
        step = (dx // steps, dy // steps)
        current = left
        for step_index in range(steps):
            current = (current[0] + step[0], current[1] + step[1])
            output.append(current)
            if current != REST and (dwell_seed + edge_index + step_index) % 4 == 0:
                output.append(current)
    return tuple(output)


def rendered_gesture(name: str, variant: int, *, holdout: bool = False) -> tuple[tuple[int, int], ...]:
    if name not in _BASE_PATHS:
        raise ValueError(f"unknown hidden gesture {name}")
    scale = 3 if holdout else 1 + (variant % 2)
    return _interpolate_path(_BASE_PATHS[name], scale=scale, dwell_seed=variant)


def hidden_signature_map() -> tuple[tuple[tuple[tuple[int, int], ...], str], ...]:
    return tuple(
        sorted(
            (
                (canonical_signature(rendered_gesture(name, 0)), name)
                for name in _BASE_PATHS
            ),
            key=lambda item: item[0],
        )
    )


def _euler_action_word(states: tuple[Matrix, ...]) -> tuple[str, ...]:
    actions = tuple(name for name in ("A", "A_INV", "B", "B_INV"))
    adjacency: dict[Matrix, list[tuple[str, Matrix]]] = {}
    for state in states:
        edges = [(name, multiply(state, _HIDDEN_ACTIONS[name])) for name in actions]
        adjacency[state] = sorted(edges, key=lambda item: (item[0], canonical_matrix_key(item[1])), reverse=True)
    start = identity()
    vertex_stack: list[Matrix] = [start]
    edge_stack: list[str] = []
    circuit: list[str] = []
    while vertex_stack:
        state = vertex_stack[-1]
        if adjacency[state]:
            name, target = adjacency[state].pop()
            vertex_stack.append(target)
            edge_stack.append(name)
        else:
            vertex_stack.pop()
            if edge_stack:
                circuit.append(edge_stack.pop())
    circuit.reverse()
    if len(circuit) != len(states) * len(actions):
        raise AssertionError("Euler circuit did not cover every directed primitive edge")
    current = start
    counts: Counter[tuple[Matrix, str]] = Counter()
    for name in circuit:
        counts[(current, name)] += 1
        current = multiply(current, _HIDDEN_ACTIONS[name])
    if current != start or any(value != 1 for value in counts.values()) or len(counts) != len(states) * len(actions):
        raise AssertionError("Euler circuit verification failed")
    return tuple(circuit)


@dataclass
class _TraceBuilder:
    source_id: str
    state: Matrix
    holdout: bool
    samples: list[TraceSample]
    hidden_states: dict[str, tuple[int, ...]]
    episode_names: list[str]
    tick: int = 0

    @classmethod
    def start(cls, source_id: str, state: Matrix, holdout: bool) -> "_TraceBuilder":
        builder = cls(source_id, state, holdout, [], {}, [])
        builder.samples.append(TraceSample(0, REST, observe(state, source_id, 0), source_id))
        builder.tick = 1
        return builder

    def append_gesture(self, name: str, variant: int) -> None:
        episode_index = len(self.episode_names)
        episode_id = f"{self.source_id}:E{episode_index:05d}"
        self.hidden_states[f"{episode_id}:before"] = upper_coordinates(self.state)
        path = rendered_gesture(name, variant, holdout=self.holdout)
        for point in path[1:-1]:
            self.samples.append(TraceSample(self.tick, point, observe(self.state, self.source_id, self.tick), self.source_id))
            self.tick += 1
        self.state = multiply(self.state, _HIDDEN_ACTIONS[name])
        self.samples.append(TraceSample(self.tick, REST, observe(self.state, self.source_id, self.tick), self.source_id))
        self.tick += 1
        self.hidden_states[f"{episode_id}:after"] = upper_coordinates(self.state)
        self.episode_names.append(name)
        # One unlabeled rest dwell makes the recurrent motor rest uniquely modal.
        self.samples.append(TraceSample(self.tick, REST, observe(self.state, self.source_id, self.tick), self.source_id))
        self.tick += 1

    def finish(self) -> TraceStream:
        return TraceStream(self.source_id, tuple(self.samples))


def build_training_stream() -> tuple[TraceStream, dict[str, tuple[int, ...]]]:
    states = enumerate_hidden_group()
    word = _euler_action_word(states)
    builder = _TraceBuilder.start("TRAIN_CONTINUOUS_MOTOR_STREAM", identity(), False)
    identity_seen: set[Matrix] = set()
    current = identity()
    for index, name in enumerate(word):
        if current not in identity_seen:
            builder.append_gesture("I", index)
            identity_seen.add(current)
        builder.append_gesture(name, index + 17)
        current = multiply(current, _HIDDEN_ACTIONS[name])
    if len(identity_seen) != len(states):
        raise AssertionError("identity gesture did not cover every state")
    if builder.state != identity():
        raise AssertionError("training Euler stream must close")
    return builder.finish(), builder.hidden_states


def inverse_hidden_word(word: tuple[str, ...]) -> tuple[str, ...]:
    inverse_name = {"A": "A_INV", "A_INV": "A", "B": "B_INV", "B_INV": "B", "I": "I"}
    return tuple(inverse_name[name] for name in reversed(word))


def commutator_word(left: tuple[str, ...], right: tuple[str, ...]) -> tuple[str, ...]:
    return inverse_hidden_word(left) + inverse_hidden_word(right) + left + right


def build_holdout_streams() -> tuple[tuple[TraceStream, ...], dict[str, tuple[int, ...]], tuple[tuple[str, tuple[str, ...]], ...]]:
    c_word = commutator_word(("A",), ("B",))
    d_word = commutator_word(("A",), c_word)
    e_word = commutator_word(("A",), d_word)
    named_words = (
        ("AB", ("A", "B")),
        ("BA", ("B", "A")),
        ("COMMUTATOR_C", c_word),
        ("NESTED_D", d_word),
        ("CLOSURE_E", e_word),
        ("MIXED_LONG", ("A", "B_INV", "A", "A", "B", "A_INV", "B", "B")),
    )
    states = enumerate_hidden_group()
    selected = tuple(states[index] for index in (0, 7, 31, 79, 143, 255, 399, 511, 624))
    streams: list[TraceStream] = []
    hidden_states: dict[str, tuple[int, ...]] = {}
    expected: list[tuple[str, tuple[str, ...]]] = []
    for state_index, start_state in enumerate(selected):
        for word_index, (word_name, word) in enumerate(named_words):
            source_id = f"HOLDOUT_S{state_index:02d}_{word_name}"
            builder = _TraceBuilder.start(source_id, start_state, True)
            for local_index, name in enumerate(word):
                builder.append_gesture(name, 1000 + state_index * 100 + word_index * 17 + local_index)
            streams.append(builder.finish())
            hidden_states.update(builder.hidden_states)
            expected.append((source_id, word))
    return tuple(streams), hidden_states, tuple(expected)


def build_world() -> WorldBundle:
    training, train_states = build_training_stream()
    holdout, holdout_states, expected = build_holdout_streams()
    truth = HiddenTruth(
        gesture_name_by_signature=hidden_signature_map(),
        state_by_observation_id=tuple(sorted({**train_states, **holdout_states}.items())),
        holdout_expected_names=expected,
        hidden_group_size=len(enumerate_hidden_group()),
    )
    return WorldBundle(train_streams=(training,), holdout_streams=holdout, truth=truth)


__all__ = [
    "REST",
    "build_holdout_streams",
    "build_training_stream",
    "build_world",
    "center_views",
    "commutator_word",
    "hidden_signature_map",
    "inverse_hidden_word",
    "observe",
    "rendered_gesture",
]
