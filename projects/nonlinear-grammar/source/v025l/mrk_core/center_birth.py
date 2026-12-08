from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Sequence

from .exact import (
    Matrix,
    decoder_for_row_basis,
    independent_rows,
    inverse,
    matmul,
    rank,
    row_space_contains,
    row_space_equal,
    to_serializable,
)
from .network import LinearReturnNetwork, Port, PortTerm
from .observability import NetworkRankCertificate, orientation_closed
from .subspaces import (
    basis_digest,
    basis_is_invariant,
    exact_intersection,
    finest_invariant_partition_from_source_modules,
    finest_invariant_provenance_partition,
    induced_transition,
    minimal_orientation_pair_promotion,
    orientation_pair_complement,
    raw_source_rows,
    source_basis,
)


def _serialize(value: Matrix) -> list[list[int | str]]:
    return to_serializable(value)


def _source_modules(network: LinearReturnNetwork) -> tuple[Matrix, ...]:
    return tuple((q_mode, p_mode) for q_mode, p_mode in network.edge_mode_vectors())


def _classify(center_count: int, hidden_modules: int, edge_count: int) -> str:
    if center_count > 1:
        return "PARALLEL_SEAL_WITH_QUOTIENT" if hidden_modules else "PARALLEL_SEAL"
    if hidden_modules:
        return "QUOTIENT_SEAL_ESCROW"
    if edge_count <= 1:
        return "SINGLE_RELATION_CENTER_SEAL"
    return "FUSED_RELATION_CENTER_SEAL"


def canonical_reveal_network(network: LinearReturnNetwork, name_suffix: str = "canonical_reveal") -> LinearReturnNetwork:
    ports: list[Port] = []
    for edge in network.edges:
        ports.append(
            Port(
                name=f"q_{edge.name}",
                terms=(
                    PortTerm(
                        kind="q_difference",
                        left=edge.left,
                        right=edge.right,
                        coefficient=Fraction(1, 1),
                    ),
                ),
            )
        )
    if not ports:
        ports.append(
            Port(
                name="q_common_control",
                terms=(
                    PortTerm(
                        kind="q_difference",
                        left=0,
                        right=min(1, network.ring_count - 1),
                        coefficient=Fraction(1, 1),
                    ),
                ),
            )
        )
    return LinearReturnNetwork(
        name=f"{network.name}_{name_suffix}",
        role="canonical_reveal_perspective",
        ring_count=network.ring_count,
        edges=network.edges,
        ports=tuple(ports),
        meaning="canonical source-resolved perspective generated from declared relation provenance",
    )


@dataclass(frozen=True)
class CenterRecord:
    center_id: str
    source_indices: tuple[int, ...]
    source_names: tuple[str, ...]
    full_basis: Matrix
    own_basis: Matrix
    escrow_basis: Matrix
    escrow_pairs: tuple[Matrix, ...]
    own_transition: Matrix
    full_transition: Matrix
    raw_source_decoder: Matrix
    current_future_decoder: Matrix
    own_autonomous: bool
    full_invariant: bool
    own_orientation_closed: bool
    escrow_orientation_closed: bool
    seal_contract_hash: str

    @property
    def full_scalar_rank(self) -> int:
        return rank(self.full_basis)

    @property
    def own_scalar_rank(self) -> int:
        return rank(self.own_basis)

    @property
    def escrow_scalar_rank(self) -> int:
        return rank(self.escrow_basis)

    @property
    def full_module_rank(self) -> int:
        return self.full_scalar_rank // 2

    @property
    def own_module_rank(self) -> int:
        return self.own_scalar_rank // 2

    @property
    def escrow_module_rank(self) -> int:
        return self.escrow_scalar_rank // 2

    def to_dict(self) -> dict[str, object]:
        return {
            "center_id": self.center_id,
            "source_indices": list(self.source_indices),
            "source_names": list(self.source_names),
            "full_scalar_rank": self.full_scalar_rank,
            "own_scalar_rank": self.own_scalar_rank,
            "escrow_scalar_rank": self.escrow_scalar_rank,
            "full_module_rank": self.full_module_rank,
            "own_module_rank": self.own_module_rank,
            "escrow_module_rank": self.escrow_module_rank,
            "full_basis": _serialize(self.full_basis),
            "own_basis": _serialize(self.own_basis),
            "escrow_basis": _serialize(self.escrow_basis),
            "escrow_pairs": [_serialize(value) for value in self.escrow_pairs],
            "own_transition": _serialize(self.own_transition),
            "full_transition": _serialize(self.full_transition),
            "raw_source_decoder": _serialize(self.raw_source_decoder),
            "current_future_decoder": _serialize(self.current_future_decoder),
            "own_autonomous": self.own_autonomous,
            "full_invariant": self.full_invariant,
            "own_orientation_closed": self.own_orientation_closed,
            "escrow_orientation_closed": self.escrow_orientation_closed,
            "seal_contract_hash": self.seal_contract_hash,
            "memory_transition": {
                "before": {
                    "shared_contract": False,
                    "own_scalar_rank": 0,
                    "relational_scalar_rank": self.full_scalar_rank,
                },
                "after": {
                    "shared_contract": True,
                    "own_scalar_rank": self.own_scalar_rank,
                    "relational_escrow_scalar_rank": self.escrow_scalar_rank,
                },
                "exact_rank_conservation": self.full_scalar_rank
                == self.own_scalar_rank + self.escrow_scalar_rank,
                "relation_to_own_birth_executed": self.own_scalar_rank > 0,
            },
        }


def _build_centers(
    network: LinearReturnNetwork,
    certificate: NetworkRankCertificate,
    refinement: int,
    holdout_horizon: int,
) -> tuple[list[CenterRecord], dict[str, object]]:
    transition = network.emergent_monodromy(refinement)
    orientation = network.orientation()
    partition_certificate = finest_invariant_provenance_partition(network, transition)
    active_global = independent_rows(certificate.basis)
    holdout_response = network.future_response(holdout_horizon, refinement)
    centers: list[CenterRecord] = []

    for center_index, block in enumerate(partition_certificate.selected_partition):
        full_basis = source_basis(network, block)
        own_basis = exact_intersection(active_global, full_basis)
        if rank(own_basis) == 0:
            raise ValueError("an invariant provenance component is completely absent from the certified perspective")
        if not orientation_closed(own_basis, orientation):
            raise ValueError("center own memory is not orientation closed")
        if not basis_is_invariant(own_basis, transition):
            raise ValueError("center own memory is not autonomous under one full return")

        escrow_basis, escrow_pairs = orientation_pair_complement(own_basis, full_basis, orientation)
        full_memory = independent_rows(tuple(own_basis) + tuple(escrow_basis))
        if not row_space_equal(full_memory, full_basis):
            raise AssertionError("own plus escrow does not reconstruct the full relation")

        raw_rows = raw_source_rows(network, block)
        raw_decoder = decoder_for_row_basis(raw_rows, full_memory)
        target_future = exact_intersection(holdout_response, full_basis)
        current_future_decoder = decoder_for_row_basis(target_future, own_basis)
        own_transition = induced_transition(own_basis, transition)
        full_transition = induced_transition(full_memory, transition)
        seal_hash = basis_digest(own_basis, escrow_basis, raw_decoder, own_transition, full_transition)
        centers.append(
            CenterRecord(
                center_id=f"C_{network.name}_{center_index}",
                source_indices=tuple(block),
                source_names=tuple(network.edges[index].name for index in block),
                full_basis=full_basis,
                own_basis=own_basis,
                escrow_basis=escrow_basis,
                escrow_pairs=escrow_pairs,
                own_transition=own_transition,
                full_transition=full_transition,
                raw_source_decoder=raw_decoder,
                current_future_decoder=current_future_decoder,
                own_autonomous=basis_is_invariant(own_basis, transition),
                full_invariant=basis_is_invariant(full_memory, transition),
                own_orientation_closed=orientation_closed(own_basis, orientation),
                escrow_orientation_closed=orientation_closed(escrow_basis, orientation),
                seal_contract_hash=seal_hash,
            )
        )

    own_all = independent_rows(tuple(row for center in centers for row in center.own_basis))
    full_all = independent_rows(
        tuple(row for center in centers for row in tuple(center.own_basis) + tuple(center.escrow_basis))
    )
    full_source = source_basis(network)
    train_response = network.future_response(max(certificate.training_horizons), refinement)
    exact_train = row_space_contains(own_all, train_response)
    exact_holdout = row_space_contains(own_all, holdout_response)
    exact_lower_readback = row_space_equal(full_all, full_source)
    details = {
        "partition_certificate": partition_certificate.to_dict(),
        "own_all": own_all,
        "full_all": full_all,
        "full_source": full_source,
        "exact_train_future_from_own": exact_train,
        "exact_holdout_future_from_own": exact_holdout,
        "exact_lower_relational_readback": exact_lower_readback,
        "active_scalar_lower_bound": rank(holdout_response),
        "actual_own_scalar_rank": rank(own_all),
        "escrow_scalar_lower_bound": rank(full_source) - rank(holdout_response),
        "actual_escrow_scalar_rank": rank(full_all) - rank(own_all),
    }
    return centers, details


def _candidate_table(
    network: LinearReturnNetwork,
    centers: Sequence[CenterRecord],
    details: dict[str, object],
    refinement: int,
) -> list[dict[str, object]]:
    full_rank = rank(details["full_source"])  # type: ignore[arg-type]
    own_rank = rank(details["own_all"])  # type: ignore[arg-type]
    hidden_rank = full_rank - own_rank
    partition = details["partition_certificate"]  # type: ignore[assignment]
    selected_blocks = int(partition["selected_block_count"])  # type: ignore[index]

    individual_bases = [source_basis(network, (index,)) for index in range(len(network.edges))]
    transition = network.emergent_monodromy(int(refinement))
    edge_parallel_direct = sum(rank(value) for value in individual_bases) == full_rank
    edge_parallel_invariant = all(basis_is_invariant(value, transition) for value in individual_bases)

    return [
        {
            "candidate": "selected_finest_invariant_with_minimal_quotient",
            "hard_admissible": True,
            "active_scalar_rank": own_rank,
            "escrow_scalar_rank": hidden_rank,
            "center_count": len(centers),
            "predictive_minimal": own_rank == int(details["active_scalar_lower_bound"]),
            "escrow_minimal": hidden_rank == int(details["escrow_scalar_lower_bound"]),
            "preserves_finest_autonomous_provenance_split": True,
            "selected": True,
        },
        {
            "candidate": "global_fused_full",
            "hard_admissible": True,
            "active_scalar_rank": full_rank,
            "escrow_scalar_rank": 0,
            "center_count": 1,
            "predictive_minimal": full_rank == own_rank,
            "escrow_minimal": hidden_rank == 0,
            "preserves_finest_autonomous_provenance_split": selected_blocks == 1,
            "selected": False,
            "rejection_reason": None
            if selected_blocks == 1 and hidden_rank == 0
            else "unnecessary_active_memory_or_unnecessary_fusion",
        },
        {
            "candidate": "edge_parallel_full",
            "hard_admissible": bool(edge_parallel_direct and edge_parallel_invariant),
            "active_scalar_rank": sum(rank(value) for value in individual_bases),
            "escrow_scalar_rank": 0,
            "center_count": len(individual_bases),
            "predictive_minimal": sum(rank(value) for value in individual_bases) == own_rank,
            "escrow_minimal": hidden_rank == 0,
            "preserves_finest_autonomous_provenance_split": edge_parallel_direct and edge_parallel_invariant,
            "selected": False,
            "rejection_reason": None
            if edge_parallel_direct and edge_parallel_invariant and len(individual_bases) == len(centers) and hidden_rank == 0
            else "nonautonomous_edges_cycle_redundancy_or_extra_active_memory",
        },
        {
            "candidate": "quotient_without_escrow",
            "hard_admissible": hidden_rank == 0,
            "active_scalar_rank": own_rank,
            "escrow_scalar_rank": 0,
            "center_count": len(centers),
            "predictive_minimal": True,
            "escrow_minimal": hidden_rank == 0,
            "preserves_finest_autonomous_provenance_split": True,
            "selected": False,
            "rejection_reason": None if hidden_rank == 0 else "fails_lower_readback_provenance_and_reopen",
        },
    ]


def seal_relation_centers(
    network: LinearReturnNetwork,
    certificate: NetworkRankCertificate,
    refinement: int,
    holdout_horizon: int,
) -> dict[str, object]:
    if not network.edges:
        return {
            "network": network.name,
            "status": "REFUSED",
            "decision": "NO_RELATIONAL_SOURCE",
            "reason": "no declared relation source exists",
            "centers": [],
        }
    if not certificate.oriented_certified:
        return {
            "network": network.name,
            "status": "REFUSED",
            "decision": "UNSEALED",
            "reason": certificate.refusal_reason or "oriented future is not certified",
            "centers": [],
        }

    try:
        centers, details = _build_centers(network, certificate, refinement, holdout_horizon)
    except (ValueError, AssertionError) as error:
        return {
            "network": network.name,
            "status": "REFUSED",
            "decision": "UNSEALED",
            "reason": str(error),
            "centers": [],
        }

    hidden_modules = sum(center.escrow_module_rank for center in centers)
    decision = _classify(len(centers), hidden_modules, len(network.edges))
    own_all: Matrix = details["own_all"]  # type: ignore[assignment]
    full_all: Matrix = details["full_all"]  # type: ignore[assignment]
    full_source: Matrix = details["full_source"]  # type: ignore[assignment]
    hard_checks = {
        "exact_train_future_from_own": bool(details["exact_train_future_from_own"]),
        "exact_holdout_future_from_own": bool(details["exact_holdout_future_from_own"]),
        "exact_lower_relational_readback": bool(details["exact_lower_relational_readback"]),
        "all_own_memories_autonomous": all(center.own_autonomous for center in centers),
        "all_full_memories_invariant": all(center.full_invariant for center in centers),
        "all_own_memories_orientation_closed": all(center.own_orientation_closed for center in centers),
        "all_escrows_orientation_closed": all(center.escrow_orientation_closed for center in centers),
        "exact_global_memory_conservation": rank(full_source)
        == rank(own_all) + sum(center.escrow_scalar_rank for center in centers),
        "predictive_memory_reaches_rank_lower_bound": rank(own_all)
        == int(details["active_scalar_lower_bound"]),
        "escrow_reaches_exact_readback_lower_bound": sum(center.escrow_scalar_rank for center in centers)
        == int(details["escrow_scalar_lower_bound"]),
    }
    status = "SEALED" if all(hard_checks.values()) else "REFUSED"
    result = {
        "network": network.name,
        "status": status,
        "decision": decision if status == "SEALED" else "UNSEALED",
        "reason": None if status == "SEALED" else ";".join(key for key, value in hard_checks.items() if not value),
        "perspective_plus_one": {
            "port_names": [port.name for port in network.ports],
            "training_horizon": max(certificate.training_horizons),
            "holdout_horizon": holdout_horizon,
            "active_basis_hash": basis_digest(own_all),
        },
        "centers": [center.to_dict() for center in centers],
        "center_count": len(centers),
        "total_own_scalar_rank": rank(own_all),
        "total_own_module_rank": rank(own_all) // 2,
        "total_escrow_scalar_rank": sum(center.escrow_scalar_rank for center in centers),
        "total_escrow_module_rank": hidden_modules,
        "full_relational_scalar_rank": rank(full_source),
        "full_relational_module_rank": rank(full_source) // 2,
        "hard_checks": hard_checks,
        "partition_certificate": details["partition_certificate"],
        "minimality": {
            "active_scalar_lower_bound": details["active_scalar_lower_bound"],
            "actual_own_scalar_rank": details["actual_own_scalar_rank"],
            "escrow_scalar_lower_bound": details["escrow_scalar_lower_bound"],
            "actual_escrow_scalar_rank": details["actual_escrow_scalar_rank"],
            "no_weighted_cost_function_used": True,
            "selection_rule": "finest exact provenance-aligned invariant direct sum, then minimum exact predictive quotient, with the exact hidden complement retained in relational escrow",
        },
        "candidate_architectures": _candidate_table(network, centers, details, refinement),
        "birth_equation": "M_rel_before = M_own_center direct_sum M_rel_escrow",
        "three_plus_one_memory": {
            "shared": "immutable seal contract, provenance decoder and lower-layer readback law",
            "own": "minimum autonomous orientation-closed predictive basis of the newborn center",
            "relational": "orientation-complete hidden complement retained in escrow",
            "perspective": "the port and horizon that select the active quotient",
        },
    }
    result["_runtime_centers"] = centers
    result["_runtime_own_all"] = own_all
    result["_runtime_full_all"] = full_all
    return result


def reopen_certificate(
    base_network: LinearReturnNetwork,
    seal: dict[str, object],
    reveal_network: LinearReturnNetwork,
    refinement: int,
    horizon: int,
) -> dict[str, object]:
    if seal.get("status") != "SEALED":
        return {
            "base_network": base_network.name,
            "reveal_network": reveal_network.name,
            "possible": False,
            "reason": "base relation was not sealed",
        }
    centers: Sequence[CenterRecord] = seal["_runtime_centers"]  # type: ignore[assignment]
    reveal_response = reveal_network.future_response(horizon, refinement)
    center_rows: list[dict[str, object]] = []
    promoted_all: list[tuple] = []
    for center in centers:
        target = exact_intersection(reveal_response, center.full_basis)
        promotion = minimal_orientation_pair_promotion(center.own_basis, center.escrow_pairs, target)
        result_basis: Matrix = promotion["result_basis"]  # type: ignore[assignment]
        selected_pairs = set(int(value) for value in promotion["promoted_pair_indices"])  # type: ignore[index]
        remaining_pairs = [pair for index, pair in enumerate(center.escrow_pairs) if index not in selected_pairs]
        remaining_escrow = tuple(row for pair in remaining_pairs for row in pair)
        exact_reveal = bool(promotion["possible"]) and row_space_contains(result_basis, target)
        full_after = independent_rows(tuple(result_basis) + tuple(remaining_escrow))
        exact_memory_conservation = row_space_equal(full_after, center.full_basis)
        reseal_exact = row_space_equal(
            independent_rows(tuple(center.own_basis) + tuple(center.escrow_basis)),
            center.full_basis,
        )
        promoted_all.extend(row for index in selected_pairs for row in center.escrow_pairs[index])
        center_rows.append(
            {
                "center_id": center.center_id,
                "target_scalar_rank": rank(target),
                "old_own_scalar_rank": center.own_scalar_rank,
                "old_escrow_scalar_rank": center.escrow_scalar_rank,
                "promoted_pair_indices": sorted(selected_pairs),
                "promoted_module_count": len(selected_pairs),
                "new_own_scalar_rank": rank(result_basis),
                "new_escrow_scalar_rank": rank(remaining_escrow),
                "exact_reveal_future": exact_reveal,
                "exact_memory_conservation": exact_memory_conservation,
                "reseal_exact_on_return": reseal_exact,
                "own_only_before_reopen_was_sufficient": row_space_contains(center.own_basis, target),
                "drop_escrow_would_reopen": row_space_contains(center.own_basis, target),
                "result_basis": _serialize(result_basis),
            }
        )

    promoted_basis = independent_rows(tuple(promoted_all))
    old_own: Matrix = seal["_runtime_own_all"]  # type: ignore[assignment]
    new_own = independent_rows(tuple(old_own) + tuple(promoted_basis))
    possible = all(bool(row["exact_reveal_future"]) and bool(row["exact_memory_conservation"]) for row in center_rows)
    return {
        "base_network": base_network.name,
        "reveal_network": reveal_network.name,
        "possible": possible,
        "event": "REOPEN" if rank(promoted_basis) > 0 and possible else "NO_REOPEN_NEEDED" if possible else "REOPEN_FAILED",
        "promoted_scalar_rank": rank(promoted_basis),
        "promoted_module_count": rank(promoted_basis) // 2,
        "old_own_scalar_rank": rank(old_own),
        "new_own_scalar_rank": rank(new_own),
        "center_rows": center_rows,
        "exact_reveal_future_from_reopened_own": row_space_contains(new_own, reveal_response),
        "reversible_reseal": all(bool(row["reseal_exact_on_return"]) for row in center_rows),
    }


def transformed_seal_signature(
    network: LinearReturnNetwork,
    certificate: NetworkRankCertificate,
    chart: Matrix,
    chart_inverse: Matrix,
    refinement: int,
) -> dict[str, object]:
    transition = network.emergent_monodromy(refinement)
    orientation = network.orientation()
    transformed_transition = matmul(matmul(chart, transition), chart_inverse)
    transformed_orientation = matmul(matmul(chart, orientation), chart_inverse)
    transformed_active = matmul(certificate.basis, chart_inverse)
    source_modules = tuple(matmul(module, chart_inverse) for module in _source_modules(network))
    partition = finest_invariant_partition_from_source_modules(source_modules, transformed_transition)

    own_rank = 0
    escrow_rank = 0
    center_signatures: list[dict[str, object]] = []
    for block in partition.selected_partition:
        full = independent_rows(tuple(row for index in block for row in source_modules[index]))
        own = exact_intersection(transformed_active, full)
        escrow, _ = orientation_pair_complement(own, full, transformed_orientation)
        center_signatures.append(
            {
                "sources": list(block),
                "own_scalar_rank": rank(own),
                "escrow_scalar_rank": rank(escrow),
                "own_invariant": basis_is_invariant(own, transformed_transition),
                "own_orientation_closed": orientation_closed(own, transformed_orientation),
            }
        )
        own_rank += rank(own)
        escrow_rank += rank(escrow)
    return {
        "partition": [list(block) for block in partition.selected_partition],
        "center_count": partition.selected_block_count,
        "own_scalar_rank": own_rank,
        "escrow_scalar_rank": escrow_rank,
        "center_signatures": center_signatures,
    }
