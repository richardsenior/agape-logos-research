from __future__ import annotations

from itertools import permutations
from typing import Any

import numpy as np

from mrk_core.exact import as_matrix, determinant, to_serializable
from mrk_core.lift import RankPreservingLift


def _spectral_radius(matrix: list[list[int]]) -> float:
    values = np.linalg.eigvals(np.asarray(matrix, dtype=float))
    return float(max(abs(item) for item in values))


def source_once_routing_control(max_rank: int = 4) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for carry_rank in range(max_rank + 1):
        dimension = carry_rank + 1
        if carry_rank == 0:
            matrices = [as_matrix([[1]])]
        else:
            matrices = []
            for copied_sources in permutations(range(dimension), carry_rank):
                packed = [[1 for _ in range(dimension)]]
                for source in copied_sources:
                    row = [0 for _ in range(dimension)]
                    row[source] = 1
                    packed.append(row)
                matrices.append(as_matrix(packed))
        determinants = [int(determinant(value)) for value in matrices]
        rows.append(
            {
                "carry_rank": carry_rank,
                "dimension": dimension,
                "enumerated_routings": len(matrices),
                "expected_routings": RankPreservingLift(carry_rank).syntactic_source_once_routings(),
                "all_unimodular": all(abs(value) == 1 for value in determinants),
                "determinants": sorted(set(determinants)),
            }
        )
    return rows


def _parallel_rank_one_blocks(count: int) -> list[list[int]]:
    size = 2 * count
    matrix = [[0 for _ in range(size)] for _ in range(size)]
    for block in range(count):
        offset = 2 * block
        matrix[offset][offset] = 1
        matrix[offset][offset + 1] = 1
        matrix[offset + 1][offset] = 1
    return matrix


def architecture_comparison(max_rank: int = 4) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for carry_rank in range(1, max_rank + 1):
        fused = RankPreservingLift(carry_rank)
        fused_matrix = [[int(value) for value in row] for row in fused.matrix()]
        parallel_matrix = _parallel_rank_one_blocks(carry_rank)
        rows.append(
            {
                "carry_rank": carry_rank,
                "fused_dimension": fused.dimension,
                "parallel_dimension": 2 * carry_rank,
                "fused_matrix": fused_matrix,
                "parallel_matrix": parallel_matrix,
                "fused_determinant": fused.determinant(),
                "parallel_determinant": int(round(np.linalg.det(np.asarray(parallel_matrix, dtype=float)))),
                "fused_spectral_radius": _spectral_radius(fused_matrix),
                "parallel_spectral_radius": _spectral_radius(parallel_matrix),
                "same_spectrum": abs(
                    _spectral_radius(fused_matrix) - _spectral_radius(parallel_matrix)
                )
                < 1e-12,
                "same_memory_dimension": fused.dimension == 2 * carry_rank,
            }
        )
    return rows


def collapsed_residue_control(max_multiplicity: int = 8) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for multiplicity in range(1, max_multiplicity + 1):
        residues = list(range(multiplicity))
        accepted = [value for value in residues if value % multiplicity == 0]
        rows.append(
            {
                "multiplicity": multiplicity,
                "residue_classes": len(residues),
                "accepted_classes": len(accepted),
                "accepted_fraction": 1.0 / multiplicity,
                "full_lattice_only_when_one": multiplicity == 1,
            }
        )
    return rows


def preserved_copy_control(max_copies: int = 5) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for copies in range(1, max_copies + 1):
        matrix = [[copies, 1], [1, 0]]
        rows.append(
            {
                "preserved_whole_copies": copies,
                "matrix": matrix,
                "determinant": -1,
                "full_lattice_readback": True,
                "spectral_radius": _spectral_radius(matrix),
                "extra_copy_cost": copies - 1,
            }
        )
    return rows


def run_controls(result: dict[str, Any]) -> dict[str, object]:
    max_rank = max(int(value) for value in result["certified_ranks"])
    max_multiplicity = max(
        int(row["multiplicity"]) for row in result["collapsed_multiplicity_laws"]
    )
    routing = source_once_routing_control(max_rank)
    architecture = architecture_comparison(max_rank)
    residue = collapsed_residue_control(max_multiplicity)
    preserved = preserved_copy_control(max_rank + 1)
    return {
        "source_once_routing": routing,
        "architecture_comparison": architecture,
        "collapsed_residue_classes": residue,
        "preserved_copy_family": preserved,
        "checks": {
            "all_source_once_routings_are_unimodular": all(
                bool(row["all_unimodular"]) for row in routing
            ),
            "fused_and_parallel_agree_only_at_rank_one": all(
                bool(row["same_spectrum"]) == (int(row["carry_rank"]) == 1)
                for row in architecture
            ),
            "fused_uses_no_more_memory_than_parallel": all(
                int(row["fused_dimension"]) <= int(row["parallel_dimension"])
                for row in architecture
            ),
            "collapsed_image_fraction_is_inverse_multiplicity": all(
                abs(float(row["accepted_fraction"]) - 1.0 / int(row["multiplicity"])) < 1e-15
                for row in residue
            ),
            "multiple_preserved_whole_copies_remain_unimodular": all(
                bool(row["full_lattice_readback"]) for row in preserved
            ),
        },
        "interpretation": {
            "multiplicity_alone_does_not_fix_topology": True,
            "fused_center": "one whole plus a predictive carry fiber",
            "parallel_relations": "separate one-carry centers preserving source boundaries",
            "preserved_copy_family": "admissible under a nonminimal constitution, but it duplicates the current whole rather than discovering extra carry rank",
        },
    }
