from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Iterable

from .domains import RelationalDomain, deterministic_states
from .exact import (
    Matrix,
    decoder_for_row_basis,
    factor_through_row_basis,
    matvec,
    rank,
    to_serializable,
)


@dataclass(frozen=True)
class PredictiveRankCertificate:
    domain_name: str
    raw_dimension: int
    output_dimension: int
    rank_curve: tuple[tuple[int, int], ...]
    training_horizons: tuple[int, ...]
    holdout_horizons: tuple[int, ...]
    selected_rank: int
    holdout_rank: int
    plateau: bool
    exact_train_factorization: bool
    exact_holdout_factorization: bool
    exact_state_reconstruction: bool
    certified: bool
    basis: Matrix
    train_decoder: Matrix
    holdout_decoder: Matrix
    refusal_reason: str | None

    def to_dict(self) -> dict[str, object]:
        return {
            "domain_name": self.domain_name,
            "raw_dimension": self.raw_dimension,
            "output_dimension": self.output_dimension,
            "rank_curve": [
                {"horizon": horizon, "rank": value} for horizon, value in self.rank_curve
            ],
            "training_horizons": list(self.training_horizons),
            "holdout_horizons": list(self.holdout_horizons),
            "selected_rank": self.selected_rank,
            "holdout_rank": self.holdout_rank,
            "plateau": self.plateau,
            "exact_train_factorization": self.exact_train_factorization,
            "exact_holdout_factorization": self.exact_holdout_factorization,
            "exact_state_reconstruction": self.exact_state_reconstruction,
            "certified": self.certified,
            "basis": to_serializable(self.basis),
            "train_decoder": to_serializable(self.train_decoder),
            "holdout_decoder": to_serializable(self.holdout_decoder),
            "refusal_reason": self.refusal_reason,
        }


def _plateau(values: list[int], window: int) -> bool:
    if window <= 0 or len(values) < window:
        return False
    tail = values[-window:]
    return len(set(tail)) == 1


def _state_reconstruction_pass(
    domain: RelationalDomain,
    basis: Matrix,
    decoder: Matrix,
    horizon: int,
    radius: int,
    limit: int,
) -> bool:
    states = deterministic_states(domain.raw_dimension, radius, limit)
    future_map = domain.observability(horizon)
    for state in states:
        direct = matvec(future_map, state)
        statistic = matvec(basis, state) if basis else tuple()
        reconstructed = matvec(decoder, statistic) if decoder else tuple(Fraction(0, 1) for _ in direct)
        if reconstructed != direct:
            return False
    return True


def certify_predictive_rank(
    domain: RelationalDomain,
    training_horizons: Iterable[int],
    holdout_horizons: Iterable[int],
    stability_window: int,
    state_radius: int,
    state_limit: int,
) -> PredictiveRankCertificate:
    training = tuple(sorted({int(value) for value in training_horizons}))
    holdout = tuple(sorted({int(value) for value in holdout_horizons}))
    if not training or not holdout or min(training + holdout) <= 0:
        raise ValueError("horizons must be nonempty and positive")
    all_horizons = tuple(sorted(set(training + holdout)))
    rank_curve = tuple((horizon, rank(domain.observability(horizon))) for horizon in all_horizons)
    rank_by_horizon = dict(rank_curve)

    training_ranks = [rank_by_horizon[horizon] for horizon in training]
    holdout_ranks = [rank_by_horizon[horizon] for horizon in holdout]
    selected_rank = max(training_ranks)
    holdout_rank = max(holdout_ranks)
    plateau = _plateau(training_ranks, int(stability_window))

    train_map = domain.observability(max(training))
    train_decoder, basis = factor_through_row_basis(train_map)
    exact_train = len(basis) == selected_rank

    exact_holdout = False
    holdout_decoder: Matrix = tuple()
    holdout_map = domain.observability(max(holdout))
    try:
        holdout_decoder = decoder_for_row_basis(holdout_map, basis)
        exact_holdout = True
    except ValueError:
        exact_holdout = False

    state_pass = False
    if exact_holdout:
        state_pass = _state_reconstruction_pass(
            domain,
            basis,
            holdout_decoder,
            max(holdout),
            int(state_radius),
            int(state_limit),
        )

    certified = bool(
        plateau
        and exact_train
        and exact_holdout
        and state_pass
        and holdout_rank == selected_rank
    )
    refusal_reason: str | None = None
    if not certified:
        reasons: list[str] = []
        if not plateau:
            reasons.append("training_rank_not_stable")
        if not exact_train:
            reasons.append("training_factorization_failed")
        if holdout_rank > selected_rank:
            reasons.append("new_future_direction_on_holdout")
        if not exact_holdout:
            reasons.append("training_statistic_cannot_reconstruct_holdout")
        if not state_pass:
            reasons.append("state_reconstruction_failed")
        refusal_reason = ";".join(reasons) if reasons else "unspecified"

    return PredictiveRankCertificate(
        domain_name=domain.name,
        raw_dimension=domain.raw_dimension,
        output_dimension=domain.output_dimension,
        rank_curve=rank_curve,
        training_horizons=training,
        holdout_horizons=holdout,
        selected_rank=selected_rank,
        holdout_rank=holdout_rank,
        plateau=plateau,
        exact_train_factorization=exact_train,
        exact_holdout_factorization=exact_holdout,
        exact_state_reconstruction=state_pass,
        certified=certified,
        basis=basis,
        train_decoder=train_decoder,
        holdout_decoder=holdout_decoder,
        refusal_reason=refusal_reason,
    )
