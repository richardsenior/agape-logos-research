#!/usr/bin/env python3
"""Trajectory-only quaternary DNA for hysteretic loops.

A/C/G/T is reserved strictly for the discrete route between four local faces.
No coefficients, descriptors, model weights, history vectors, hashes, floats or
binary payloads are encoded into DNA.

Each three-position codon has the form::

    entry_face, relative_turn, exit_face

and only genuine face changes are written.  Dwell times, soft port weights and
all continuous state are explicit in JSON/CSV structures handled elsewhere.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
from typing import Sequence

import numpy as np
from scipy.signal import resample

BASES = "ACGT"
BASE_TO_INT = {base: index for index, base in enumerate(BASES)}
PORT_LABELS = tuple(f"{BASES[source]}->{BASES[target]}" for source in range(4) for target in range(4) if source != target)
SCHEMA = "rnql-trajectory-only-quaternary-dna/v0.9B"


@dataclass(frozen=True, slots=True)
class TrajectoryDNA:
    """Discrete face-change route plus explicit derived diagnostics.

    ``dna`` is the only A/C/G/T payload.  All remaining arrays are ordinary
    numerical diagnostics and must be serialized explicitly, never hidden in
    the nucleotide string.
    """

    dna: str
    face_sequence: np.ndarray
    view_indices: np.ndarray
    transition_matrix: np.ndarray
    port_vector: np.ndarray
    dwell_fractions: np.ndarray
    bound_fraction: float
    transfer_fraction: float
    transition_count: int
    dna_sha256: str

    @property
    def short_dna(self) -> str:
        """Compatibility alias used by the benchmark runtime."""
        return self.dna



def _circular_diff(values: np.ndarray) -> np.ndarray:
    return 0.5 * (np.roll(values, -1) - np.roll(values, 1))



def _circular_majority_filter(values: np.ndarray, radius: int = 2) -> np.ndarray:
    """Suppress one-sample face chatter without changing the face alphabet."""
    source = np.asarray(values, dtype=np.int64)
    if source.ndim != 1:
        raise ValueError("face series must be one-dimensional")
    if len(source) == 0 or radius <= 0:
        return source.copy()
    result = np.empty_like(source)
    offsets = np.arange(-radius, radius + 1)
    for index in range(len(source)):
        window = source[(index + offsets) % len(source)]
        counts = np.bincount(window, minlength=4)
        winners = np.flatnonzero(counts == np.max(counts))
        result[index] = source[index] if source[index] in winners else int(winners[0])
    return result




def _cyclic_runs(views: np.ndarray) -> list[list[int]]:
    values = np.asarray(views, dtype=np.int64)
    if len(values) == 0:
        return []
    runs: list[list[int]] = [[int(values[0]), 1]]
    for value in values[1:]:
        value_int = int(value)
        if value_int == runs[-1][0]:
            runs[-1][1] += 1
        else:
            runs.append([value_int, 1])
    if len(runs) > 1 and runs[0][0] == runs[-1][0]:
        runs[0][1] += runs[-1][1]
        runs.pop()
    return runs


def _filter_short_face_runs(views: np.ndarray, minimum_samples: int) -> np.ndarray:
    """Return route faces after dropping transient, explicitly recorded dwells."""
    runs = _cyclic_runs(views)
    if len(runs) <= 2 or minimum_samples <= 1:
        return np.asarray([run[0] for run in runs], dtype=np.int64)
    changed = True
    while changed and len(runs) > 2:
        changed = False
        for index, (_face, count) in enumerate(list(runs)):
            if count >= minimum_samples:
                continue
            runs.pop(index)
            changed = True
            break
    faces = np.asarray([run[0] for run in runs], dtype=np.int64)
    if len(faces) <= 1:
        return faces
    compact = [int(faces[0])]
    for face in faces[1:]:
        face_int = int(face)
        if face_int != compact[-1]:
            compact.append(face_int)
    if len(compact) > 1 and compact[0] == compact[-1]:
        compact.pop()
    return np.asarray(compact, dtype=np.int64)

def _compress_cyclic_faces(views: np.ndarray) -> np.ndarray:
    """Run-length encode a cyclic face trace.

    Equal neighbouring faces are dwell, not DNA.  If the first and final runs
    have the same face they are one cyclic run and are merged.
    """
    values = np.asarray(views, dtype=np.int64)
    if values.ndim != 1 or len(values) == 0:
        return np.zeros(0, dtype=np.int64)
    runs = [int(values[0])]
    for value in values[1:]:
        value_int = int(value)
        if value_int != runs[-1]:
            runs.append(value_int)
    if len(runs) > 1 and runs[0] == runs[-1]:
        runs.pop()
    return np.asarray(runs, dtype=np.int64)



def encode_codon(entry: int, exit_index: int) -> str:
    """Encode one genuine face change as entry/turn/exit."""
    entry = int(entry) % 4
    exit_index = int(exit_index) % 4
    if entry == exit_index:
        raise ValueError("trajectory-only DNA does not encode dwell/BOUND events")
    turn = (exit_index - entry) % 4
    return BASES[entry] + BASES[turn] + BASES[exit_index]



def decode_codon(codon: str) -> tuple[int, int, int, bool]:
    text = codon.strip().upper()
    if len(text) != 3 or any(base not in BASE_TO_INT for base in text):
        raise ValueError("invalid three-position trajectory codon")
    entry, turn, exit_index = [BASE_TO_INT[base] for base in text]
    valid = exit_index == (entry + turn) % 4 and entry != exit_index
    return entry, turn, exit_index, valid



def split_codons(dna: str) -> tuple[str, ...]:
    text = "".join(dna.split()).upper()
    if len(text) % 3:
        raise ValueError("trajectory DNA length must be divisible by three")
    return tuple(text[cursor : cursor + 3] for cursor in range(0, len(text), 3))



def validate_trajectory_dna(dna: str, *, require_closed: bool = True) -> None:
    """Validate syntax, continuity and optional cyclic closure."""
    codons = split_codons(dna)
    if not codons:
        return
    decoded = [decode_codon(codon) for codon in codons]
    if not all(item[3] for item in decoded):
        raise ValueError("trajectory DNA contains dwell or a non-closing codon")
    for current, following in zip(decoded[:-1], decoded[1:]):
        if current[2] != following[0]:
            raise ValueError("trajectory codons do not form a continuous face route")
    if require_closed and decoded[-1][2] != decoded[0][0]:
        raise ValueError("trajectory DNA does not close its face route")


# Compatibility alias.  It is intentionally only trajectory validation.
validate_short_dna = validate_trajectory_dna



def decode_face_sequence(dna: str) -> np.ndarray:
    """Return the cyclic sequence of visited faces."""
    validate_trajectory_dna(dna)
    codons = split_codons(dna)
    if not codons:
        return np.zeros(0, dtype=np.int64)
    decoded = [decode_codon(codon) for codon in codons]
    return np.asarray([item[0] for item in decoded], dtype=np.int64)



def trajectory_signature(dna: str) -> np.ndarray:
    """Twelve normalized transfer counts derived solely from DNA."""
    validate_trajectory_dna(dna)
    counts = np.zeros(12, dtype=float)
    label_to_index = {label: index for index, label in enumerate(PORT_LABELS)}
    for codon in split_codons(dna):
        entry, _turn, exit_index, _valid = decode_codon(codon)
        counts[label_to_index[f"{BASES[entry]}->{BASES[exit_index]}"]] += 1.0
    total = float(np.sum(counts))
    return counts / total if total > 0.0 else counts



def compile_trajectory_dna(
    input_values: Sequence[float],
    output_values: Sequence[float],
    *,
    domain_count: int = 96,
    softness: float = 5.0,
    majority_radius: int = 2,
    minimum_face_dwell_fraction: float = 0.04,
) -> TrajectoryDNA:
    """Compile a continuous loop to face-change DNA and explicit diagnostics."""
    if domain_count < 16:
        raise ValueError("domain_count must be at least 16")
    input_array = resample(np.asarray(input_values, dtype=float), domain_count)
    output_array = resample(np.asarray(output_values, dtype=float), domain_count)
    if not np.isfinite(input_array).all() or not np.isfinite(output_array).all():
        raise ValueError("trajectory contains non-finite values")
    input_array = (input_array - np.mean(input_array)) / (np.std(input_array) + 1.0e-12)
    output_array = (output_array - np.mean(output_array)) / (np.std(output_array) + 1.0e-12)

    h = (input_array + output_array) / np.sqrt(2.0)
    v = (output_array - input_array) / np.sqrt(2.0)
    dh = _circular_diff(h)
    dv = _circular_diff(v)
    angle = np.arctan2(dv, dh)
    centers = np.arange(4, dtype=float) * np.pi / 2.0
    scores = np.exp(float(softness) * np.cos(angle[:, None] - centers[None, :]))
    probabilities = scores / np.sum(scores, axis=1, keepdims=True)
    views = np.asarray(np.argmax(probabilities, axis=1), dtype=np.int64)
    views = _circular_majority_filter(views, majority_radius)

    minimum_samples = max(2, int(round(domain_count * float(minimum_face_dwell_fraction))))
    face_sequence = _filter_short_face_runs(views, minimum_samples)
    codons: list[str] = []
    if len(face_sequence) > 1:
        for index, entry in enumerate(face_sequence):
            exit_index = int(face_sequence[(index + 1) % len(face_sequence)])
            codons.append(encode_codon(int(entry), exit_index))
    dna = "".join(codons)
    validate_trajectory_dna(dna)

    arc = np.sqrt(dh * dh + dv * dv)
    arc = arc / (np.sum(arc) + 1.0e-12)
    matrix = np.zeros((4, 4), dtype=float)
    for index in range(domain_count):
        next_index = (index + 1) % domain_count
        matrix += arc[index] * np.outer(probabilities[index], probabilities[next_index])
    ports = np.asarray([matrix[row, column] for row in range(4) for column in range(4) if row != column], dtype=float)
    ports = ports / (np.sum(ports) + 1.0e-12)
    dwell = np.bincount(views, minlength=4).astype(float)
    dwell /= float(np.sum(dwell))
    bound_fraction = float(np.mean(views == np.roll(views, -1)))

    return TrajectoryDNA(
        dna=dna,
        face_sequence=face_sequence,
        view_indices=views,
        transition_matrix=matrix,
        port_vector=ports,
        dwell_fractions=dwell,
        bound_fraction=bound_fraction,
        transfer_fraction=float(1.0 - bound_fraction),
        transition_count=len(codons),
        dna_sha256=hashlib.sha256(dna.encode("ascii")).hexdigest(),
    )



def _levenshtein(first: Sequence[str], second: Sequence[str]) -> int:
    if len(first) < len(second):
        first, second = second, first
    previous = list(range(len(second) + 1))
    for row, left in enumerate(first, start=1):
        current = [row]
        for column, right in enumerate(second, start=1):
            current.append(
                min(
                    current[-1] + 1,
                    previous[column] + 1,
                    previous[column - 1] + (left != right),
                )
            )
        previous = current
    return previous[-1]



def trajectory_edit_fraction(first: str, second: str, *, cyclic: bool = True) -> float:
    """Normalized codon edit distance, optionally minimizing cyclic origin."""
    left = split_codons(first)
    right = split_codons(second)
    if not left and not right:
        return 0.0
    if not cyclic or not right:
        return float(_levenshtein(left, right) / max(len(left), len(right), 1))
    best = max(len(left), len(right), 1)
    for shift in range(len(right)):
        rotated = right[shift:] + right[:shift]
        best = min(best, _levenshtein(left, rotated))
    return float(best / max(len(left), len(right), 1))


# Compatibility alias retained only for older evaluator names.
def hamming_fraction(first: str, second: str) -> float:
    return trajectory_edit_fraction(first, second)



def port_cosine(first: np.ndarray, second: np.ndarray) -> float:
    a = np.asarray(first, dtype=float)
    b = np.asarray(second, dtype=float)
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1.0e-12))
