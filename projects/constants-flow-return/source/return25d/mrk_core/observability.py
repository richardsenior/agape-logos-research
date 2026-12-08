from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from .exact import (
    Matrix,
    decoder_for_row_basis,
    factor_through_row_basis,
    matmul,
    rank,
    to_serializable,
)
from .network import LinearReturnNetwork


@dataclass(frozen=True)
class NetworkRankCertificate:
    network_name: str
    role: str
    scalar_rank_curve: tuple[tuple[int, int], ...]
    orientation_closure_curve: tuple[tuple[int, bool], ...]
    training_horizons: tuple[int, ...]
    holdout_horizons: tuple[int, ...]
    selected_scalar_rank: int
    holdout_scalar_rank: int
    plateau: bool
    exact_train_factorization: bool
    exact_holdout_factorization: bool
    scalar_certified: bool
    orientation_closed_train: bool
    orientation_closed_holdout: bool
    oriented_module_rank: int | None
    oriented_certified: bool
    basis: Matrix
    train_decoder: Matrix
    holdout_decoder: Matrix
    refusal_reason: str | None

    def to_dict(self) -> dict[str, object]:
        return {
            "network_name": self.network_name,
            "role": self.role,
            "scalar_rank_curve": [
                {"horizon": horizon, "rank": value}
                for horizon, value in self.scalar_rank_curve
            ],
            "orientation_closure_curve": [
                {"horizon": horizon, "closed": value}
                for horizon, value in self.orientation_closure_curve
            ],
            "training_horizons": list(self.training_horizons),
            "holdout_horizons": list(self.holdout_horizons),
            "selected_scalar_rank": self.selected_scalar_rank,
            "holdout_scalar_rank": self.holdout_scalar_rank,
            "plateau": self.plateau,
            "exact_train_factorization": self.exact_train_factorization,
            "exact_holdout_factorization": self.exact_holdout_factorization,
            "scalar_certified": self.scalar_certified,
            "orientation_closed_train": self.orientation_closed_train,
            "orientation_closed_holdout": self.orientation_closed_holdout,
            "oriented_module_rank": self.oriented_module_rank,
            "oriented_certified": self.oriented_certified,
            "basis": to_serializable(self.basis),
            "train_decoder": to_serializable(self.train_decoder),
            "holdout_decoder": to_serializable(self.holdout_decoder),
            "refusal_reason": self.refusal_reason,
        }


def _plateau(values: list[int], window: int) -> bool:
    return window > 0 and len(values) >= window and len(set(values[-window:])) == 1


def orientation_closed(rows: Matrix, orientation: Matrix) -> bool:
    if rank(rows) == 0:
        return True
    oriented = matmul(rows, orientation)
    return rank(tuple(rows) + tuple(oriented)) == rank(rows)


def certify_network_rank(
    network: LinearReturnNetwork,
    training_horizons: Iterable[int],
    holdout_horizons: Iterable[int],
    stability_window: int,
    refinement: int,
    stride: int = 1,
) -> NetworkRankCertificate:
    training = tuple(sorted({int(value) for value in training_horizons}))
    holdout = tuple(sorted({int(value) for value in holdout_horizons}))
    if not training or not holdout or min(training + holdout) <= 0:
        raise ValueError("horizons must be nonempty and positive")
    all_horizons = tuple(sorted(set(training + holdout)))
    orientation = network.orientation()

    responses = {
        horizon: network.future_response(horizon, refinement, stride)
        for horizon in all_horizons
    }
    rank_curve = tuple((horizon, rank(responses[horizon])) for horizon in all_horizons)
    closure_curve = tuple(
        (horizon, orientation_closed(responses[horizon], orientation))
        for horizon in all_horizons
    )
    rank_by_horizon = dict(rank_curve)
    closure_by_horizon = dict(closure_curve)

    training_ranks = [rank_by_horizon[value] for value in training]
    holdout_ranks = [rank_by_horizon[value] for value in holdout]
    selected = max(training_ranks)
    holdout_rank = max(holdout_ranks)
    plateau = _plateau(training_ranks, int(stability_window))

    train_map = responses[max(training)]
    train_decoder, basis = factor_through_row_basis(train_map)
    exact_train = len(basis) == selected

    holdout_map = responses[max(holdout)]
    holdout_decoder: Matrix = tuple()
    exact_holdout = False
    try:
        holdout_decoder = decoder_for_row_basis(holdout_map, basis)
        exact_holdout = True
    except ValueError:
        exact_holdout = False

    scalar_certified = bool(
        plateau
        and exact_train
        and exact_holdout
        and holdout_rank == selected
    )
    closed_train = bool(closure_by_horizon[max(training)])
    closed_holdout = bool(closure_by_horizon[max(holdout)])
    module_rank = selected // 2 if closed_train and closed_holdout and selected % 2 == 0 else None
    oriented_certified = bool(scalar_certified and module_rank is not None)

    reasons: list[str] = []
    if not plateau:
        reasons.append("training_rank_not_stable")
    if not exact_train:
        reasons.append("training_factorization_failed")
    if holdout_rank > selected:
        reasons.append("new_future_direction_on_holdout")
    if not exact_holdout:
        reasons.append("training_statistic_cannot_reconstruct_holdout")
    if scalar_certified and not closed_train:
        reasons.append("training_row_space_not_orientation_closed")
    if scalar_certified and not closed_holdout:
        reasons.append("holdout_row_space_not_orientation_closed")
    if scalar_certified and selected % 2 != 0:
        reasons.append("orientation_complete_scalar_rank_must_be_even")

    return NetworkRankCertificate(
        network_name=network.name,
        role=network.role,
        scalar_rank_curve=rank_curve,
        orientation_closure_curve=closure_curve,
        training_horizons=training,
        holdout_horizons=holdout,
        selected_scalar_rank=selected,
        holdout_scalar_rank=holdout_rank,
        plateau=plateau,
        exact_train_factorization=exact_train,
        exact_holdout_factorization=exact_holdout,
        scalar_certified=scalar_certified,
        orientation_closed_train=closed_train,
        orientation_closed_holdout=closed_holdout,
        oriented_module_rank=module_rank,
        oriented_certified=oriented_certified,
        basis=basis,
        train_decoder=train_decoder,
        holdout_decoder=holdout_decoder,
        refusal_reason=";".join(reasons) if reasons else None,
    )


def rechart_certificate(
    response: Matrix,
    orientation: Matrix,
    chart: Matrix,
    chart_inverse: Matrix,
) -> dict[str, object]:
    transformed_response = matmul(response, chart_inverse)
    transformed_orientation = matmul(matmul(chart, orientation), chart_inverse)
    return {
        "base_rank": rank(response),
        "chart_rank": rank(transformed_response),
        "base_orientation_closed": orientation_closed(response, orientation),
        "chart_orientation_closed": orientation_closed(transformed_response, transformed_orientation),
    }
