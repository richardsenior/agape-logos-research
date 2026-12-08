from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from itertools import combinations
from typing import Iterable, Iterator, Sequence

from .exact import (
    Matrix,
    decoder_for_row_basis,
    independent_rows,
    matmul,
    rank,
    row_space_contains,
    row_space_equal,
    row_space_intersection,
    to_serializable,
)
from .network import LinearReturnNetwork
from .observability import orientation_closed


def raw_source_rows(
    network: LinearReturnNetwork,
    edge_indices: Sequence[int] | None = None,
) -> Matrix:
    indices = tuple(range(len(network.edges))) if edge_indices is None else tuple(int(value) for value in edge_indices)
    rows: list[tuple] = []
    modes = network.edge_mode_vectors()
    for index in indices:
        q_mode, p_mode = modes[index]
        rows.extend((q_mode, p_mode))
    return tuple(rows)


def source_basis(
    network: LinearReturnNetwork,
    edge_indices: Sequence[int] | None = None,
) -> Matrix:
    return independent_rows(raw_source_rows(network, edge_indices))


def basis_is_invariant(basis: Matrix, transition: Matrix) -> bool:
    if rank(basis) == 0:
        return True
    try:
        decoder_for_row_basis(matmul(basis, transition), basis)
    except ValueError:
        return False
    return True


def induced_transition(basis: Matrix, transition: Matrix) -> Matrix:
    if rank(basis) == 0:
        return tuple()
    return decoder_for_row_basis(matmul(basis, transition), basis)


def _set_partitions(items: tuple[int, ...]) -> Iterator[tuple[tuple[int, ...], ...]]:
    if not items:
        yield tuple()
        return
    first = items[0]
    for partition in _set_partitions(items[1:]):
        yield ((first,),) + partition
        for block_index in range(len(partition)):
            updated = list(partition)
            updated[block_index] = tuple(sorted((first,) + updated[block_index]))
            normalized = tuple(sorted(updated, key=lambda block: (block[0], len(block), block)))
            yield normalized


def all_provenance_partitions(edge_count: int) -> tuple[tuple[tuple[int, ...], ...], ...]:
    seen: set[tuple[tuple[int, ...], ...]] = set()
    rows: list[tuple[tuple[int, ...], ...]] = []
    for partition in _set_partitions(tuple(range(int(edge_count)))):
        normalized = tuple(sorted((tuple(sorted(block)) for block in partition), key=lambda block: (block[0], len(block), block)))
        if normalized not in seen:
            seen.add(normalized)
            rows.append(normalized)
    return tuple(sorted(rows, key=lambda value: (-len(value), value)))


@dataclass(frozen=True)
class InvariantPartitionCertificate:
    selected_partition: tuple[tuple[int, ...], ...]
    full_source_rank: int
    selected_block_ranks: tuple[int, ...]
    selected_block_count: int
    exact_direct_sum: bool
    candidates: tuple[dict[str, object], ...]

    def to_dict(self) -> dict[str, object]:
        return {
            "selected_partition": [list(block) for block in self.selected_partition],
            "full_source_rank": self.full_source_rank,
            "selected_block_ranks": list(self.selected_block_ranks),
            "selected_block_count": self.selected_block_count,
            "exact_direct_sum": self.exact_direct_sum,
            "candidates": list(self.candidates),
        }


def finest_invariant_provenance_partition(
    network: LinearReturnNetwork,
    transition: Matrix,
) -> InvariantPartitionCertificate:
    if not network.edges:
        return InvariantPartitionCertificate(tuple(), 0, tuple(), 0, True, tuple())
    full_basis = source_basis(network)
    full_rank = rank(full_basis)
    rows: list[dict[str, object]] = []
    valid: list[tuple[tuple[int, ...], ...]] = []
    for partition in all_provenance_partitions(len(network.edges)):
        block_bases = [source_basis(network, block) for block in partition]
        block_ranks = [rank(value) for value in block_bases]
        invariance = [basis_is_invariant(value, transition) for value in block_bases]
        direct_sum = sum(block_ranks) == full_rank
        spans_full = row_space_equal(tuple(row for basis in block_bases for row in basis), full_basis)
        admissible = bool(all(invariance) and direct_sum and spans_full)
        row = {
            "partition": [list(block) for block in partition],
            "block_ranks": block_ranks,
            "block_invariant": invariance,
            "direct_sum": direct_sum,
            "spans_full_source_space": spans_full,
            "admissible": admissible,
        }
        rows.append(row)
        if admissible:
            valid.append(partition)
    if not valid:
        raise ValueError(f"no invariant provenance partition for {network.name}")
    selected = sorted(valid, key=lambda value: (-len(value), value))[0]
    selected_bases = [source_basis(network, block) for block in selected]
    return InvariantPartitionCertificate(
        selected_partition=selected,
        full_source_rank=full_rank,
        selected_block_ranks=tuple(rank(value) for value in selected_bases),
        selected_block_count=len(selected),
        exact_direct_sum=sum(rank(value) for value in selected_bases) == full_rank,
        candidates=tuple(rows),
    )


def orientation_pair_complement(
    active_basis: Matrix,
    full_basis: Matrix,
    orientation: Matrix,
) -> tuple[Matrix, tuple[Matrix, ...]]:
    active = independent_rows(active_basis)
    full = independent_rows(full_basis)
    if not row_space_contains(full, active):
        raise ValueError("active basis is not contained in full relational basis")
    if not orientation_closed(active, orientation):
        raise ValueError("active basis is not closed under orientation")
    if not orientation_closed(full, orientation):
        raise ValueError("full basis is not closed under orientation")

    current = active
    pairs: list[Matrix] = []
    for row in full:
        if row_space_contains(current, (row,)):
            continue
        oriented = matmul((row,), orientation)[0]
        before = rank(current)
        candidate = independent_rows(tuple(current) + (row, oriented))
        added = rank(candidate) - before
        if added != 2:
            raise ValueError("orientation complement did not add one complete pair")
        pairs.append((row, oriented))
        current = candidate
    if not row_space_equal(current, full):
        raise ValueError("orientation complement failed to span full relation space")
    complement = tuple(row for pair in pairs for row in pair)
    if not orientation_closed(complement, orientation):
        raise ValueError("escrow complement is not orientation closed")
    return complement, tuple(pairs)


def minimal_orientation_pair_promotion(
    active_basis: Matrix,
    escrow_pairs: Sequence[Matrix],
    target_basis: Matrix,
) -> dict[str, object]:
    active = independent_rows(active_basis)
    target = independent_rows(target_basis)
    if row_space_contains(active, target):
        return {
            "possible": True,
            "promoted_pair_indices": [],
            "promoted_scalar_rank": 0,
            "result_basis": active,
        }
    pair_count = len(escrow_pairs)
    for count in range(1, pair_count + 1):
        for selected in combinations(range(pair_count), count):
            promoted = tuple(row for index in selected for row in escrow_pairs[index])
            candidate = independent_rows(tuple(active) + promoted)
            if row_space_contains(candidate, target):
                return {
                    "possible": True,
                    "promoted_pair_indices": list(selected),
                    "promoted_scalar_rank": rank(candidate) - rank(active),
                    "result_basis": candidate,
                }
    return {
        "possible": False,
        "promoted_pair_indices": [],
        "promoted_scalar_rank": None,
        "result_basis": active,
    }


def basis_digest(*bases: Matrix) -> str:
    payload = [to_serializable(value) for value in bases]
    packed = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(packed).hexdigest()


def exact_intersection(left: Matrix, right: Matrix) -> Matrix:
    return row_space_intersection(independent_rows(left), independent_rows(right))


def partition_block_pairs(partition: Iterable[Sequence[int]]) -> int:
    blocks = [tuple(value) for value in partition]
    return sum(len(block) * (len(block) - 1) // 2 for block in blocks)


def finest_invariant_partition_from_source_modules(
    source_modules: Sequence[Matrix],
    transition: Matrix,
) -> InvariantPartitionCertificate:
    if not source_modules:
        return InvariantPartitionCertificate(tuple(), 0, tuple(), 0, True, tuple())

    def block_basis(block: Sequence[int]) -> Matrix:
        return independent_rows(tuple(row for index in block for row in source_modules[int(index)]))

    full_basis = block_basis(tuple(range(len(source_modules))))
    full_rank = rank(full_basis)
    rows: list[dict[str, object]] = []
    valid: list[tuple[tuple[int, ...], ...]] = []
    for partition in all_provenance_partitions(len(source_modules)):
        block_bases = [block_basis(block) for block in partition]
        block_ranks = [rank(value) for value in block_bases]
        invariance = [basis_is_invariant(value, transition) for value in block_bases]
        direct_sum = sum(block_ranks) == full_rank
        spans_full = row_space_equal(tuple(row for basis in block_bases for row in basis), full_basis)
        admissible = bool(all(invariance) and direct_sum and spans_full)
        rows.append(
            {
                "partition": [list(block) for block in partition],
                "block_ranks": block_ranks,
                "block_invariant": invariance,
                "direct_sum": direct_sum,
                "spans_full_source_space": spans_full,
                "admissible": admissible,
            }
        )
        if admissible:
            valid.append(partition)
    if not valid:
        raise ValueError("no invariant provenance partition")
    selected = sorted(valid, key=lambda value: (-len(value), value))[0]
    selected_bases = [block_basis(block) for block in selected]
    return InvariantPartitionCertificate(
        selected_partition=selected,
        full_source_rank=full_rank,
        selected_block_ranks=tuple(rank(value) for value in selected_bases),
        selected_block_count=len(selected),
        exact_direct_sum=sum(rank(value) for value in selected_bases) == full_rank,
        candidates=tuple(rows),
    )
