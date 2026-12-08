"""Finite causal quotient by partition refinement (strong bisimulation)."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

from .canonical import fingerprint


@dataclass(frozen=True, slots=True)
class Transition:
    source: str
    action: str
    observation: Any
    target: str


def causal_quotient(
    states: tuple[str, ...],
    observations: Mapping[str, Any],
    transitions: tuple[Transition, ...],
) -> Mapping[str, str]:
    """Return the greatest finite partition stable under labeled futures.

    States are first split by current observation, then iteratively by the
    multiset of ``(action, edge observation, target block)`` signatures.
    """
    if set(states) != set(observations):
        raise ValueError("observations must be defined exactly for all states")
    outgoing: dict[str, list[Transition]] = {state: [] for state in states}
    for transition in transitions:
        if transition.source not in outgoing or transition.target not in outgoing:
            raise ValueError("transition references an unknown state")
        outgoing[transition.source].append(transition)

    block = {state: fingerprint(observations[state]) for state in states}
    while True:
        updated = {}
        for state in states:
            future = sorted(
                (
                    edge.action,
                    fingerprint(edge.observation),
                    block[edge.target],
                )
                for edge in outgoing[state]
            )
            updated[state] = fingerprint((observations[state], future))
        if all(updated[state] == block[state] for state in states):
            return updated
        # Renaming hashes every pass can prevent literal equality despite an
        # unchanged partition. Canonicalize by equality classes.
        old_partition = _classes(block, states)
        new_partition = _classes(updated, states)
        if old_partition == new_partition:
            return updated
        block = updated


def _classes(labels: Mapping[str, str], states: tuple[str, ...]) -> tuple[tuple[str, ...], ...]:
    groups: dict[str, list[str]] = {}
    for state in states:
        groups.setdefault(labels[state], []).append(state)
    return tuple(sorted(tuple(sorted(group)) for group in groups.values()))
