"""Learn the smallest exact nonlinear observer chart licensed by the gate."""
from __future__ import annotations

from fractions import Fraction
from itertools import combinations, product

from relational_kernel.decision import Decision

from .exact import advance, dot_fraction, rref_solve
from .model import ObserverChart, PartialAtlas, StateQuotient, ViewChart


def basis_features(coordinate: tuple[int, ...], lengths: tuple[int, ...], order: int) -> tuple[int, ...]:
    """Reference-cell indicator basis up to a frozen interaction order."""
    if order not in (0, 1, 2):
        raise ValueError("supported interaction orders are 0, 1 and 2")
    features: list[int] = [1]
    if order >= 1:
        for axis, length in enumerate(lengths):
            for level in range(1, length):
                features.append(int(coordinate[axis] == level))
    if order >= 2:
        for left_axis, right_axis in combinations(range(len(lengths)), 2):
            for left_level in range(1, lengths[left_axis]):
                for right_level in range(1, lengths[right_axis]):
                    features.append(
                        int(
                            coordinate[left_axis] == left_level
                            and coordinate[right_axis] == right_level
                        )
                    )
    return tuple(features)


def _fit_view(
    view_index: int,
    coordinates: tuple[tuple[int, tuple[int, ...]], ...],
    centers: dict[int, tuple[tuple[int, ...], ...]],
    lengths: tuple[int, ...],
    order: int,
) -> tuple[tuple[tuple[Fraction, ...], ...], int, int] | None:
    rows = tuple(basis_features(coordinate, lengths, order) for _, coordinate in coordinates)
    output_width = len(centers[coordinates[0][0]][view_index])
    coefficients: list[tuple[Fraction, ...]] = []
    fit_count = 0
    fit_total = len(coordinates) * output_width
    for output_index in range(output_width):
        values = tuple(centers[state][view_index][output_index] for state, _ in coordinates)
        status, _, solution = rref_solve(rows, values)
        if status != "PASS":
            return None
        coefficients.append(solution)
        fit_count += sum(
            int(dot_fraction(solution, row) == expected)
            for row, expected in zip(rows, values, strict=True)
        )
    return tuple(coefficients), fit_count, fit_total


def _predict_view(
    coefficients: tuple[tuple[Fraction, ...], ...],
    coordinate: tuple[int, ...],
    lengths: tuple[int, ...],
    order: int,
) -> tuple[Fraction, ...]:
    row = basis_features(coordinate, lengths, order)
    return tuple(dot_fraction(output, row) for output in coefficients)


def _mixed_curvature(
    evaluator,
    coordinate: tuple[int, ...],
    axes: tuple[int, ...],
    lengths: tuple[int, ...],
) -> tuple[Fraction, ...]:
    output: list[Fraction] | None = None
    for bits in product((0, 1), repeat=len(axes)):
        point = coordinate
        sign = 1
        for bit, axis in zip(bits, axes, strict=True):
            if bit:
                point = advance(point, axis, lengths)
            else:
                sign *= -1
        value = evaluator(point)
        signed = tuple(sign * item for item in value)
        if output is None:
            output = list(signed)
        else:
            output = [left + right for left, right in zip(output, signed, strict=True)]
    assert output is not None
    return tuple(output)


def learn_observer_chart(
    quotient: StateQuotient,
    atlas: PartialAtlas,
    *,
    max_order: int = 2,
) -> ObserverChart:
    """Fit 0th, 1st, then 2nd order exactly and stop at the first closure."""
    if max_order not in (0, 1, 2):
        raise ValueError("max_order must be 0, 1 or 2")
    if quotient.status is not Decision.PASS or atlas.status is not Decision.PASS:
        return ObserverChart(
            status=Decision.ROUTE,
            interaction_order=-1,
            views=(),
            predicted_centers=(),
            reasons=("QUOTIENT_AND_ATLAS_REQUIRED_BEFORE_CHART_LEARNING",),
        )
    centers = {cluster.cluster_id: cluster.center_views for cluster in quotient.clusters}
    coordinates = atlas.coordinates
    lengths = tuple(item.order for item in atlas.action_orders)
    view_count = len(quotient.clusters[0].center_views)

    selected_order: int | None = None
    selected_coefficients: tuple[tuple[tuple[Fraction, ...], ...], ...] = ()
    selected_fit: tuple[tuple[int, int], ...] = ()
    for order in range(max_order + 1):
        view_coefficients: list[tuple[tuple[Fraction, ...], ...]] = []
        view_fit: list[tuple[int, int]] = []
        for view_index in range(view_count):
            fitted = _fit_view(view_index, coordinates, centers, lengths, order)
            if fitted is None:
                break
            coefficients, fit_count, fit_total = fitted
            view_coefficients.append(coefficients)
            view_fit.append((fit_count, fit_total))
        if len(view_coefficients) == view_count:
            selected_order = order
            selected_coefficients = tuple(view_coefficients)
            selected_fit = tuple(view_fit)
            break

    if selected_order is None:
        return ObserverChart(
            status=Decision.ROUTE,
            interaction_order=-1,
            views=(),
            predicted_centers=(),
            reasons=(
                "OBSERVER_OUTSIDE_FROZEN_CONSTANT_ADDITIVE_PAIRWISE_HIERARCHY",
                "MISSING_CELLS_MUST_NOT_BE_INTERPOLATED_BY_AN_UNLICENSED_MODEL",
            ),
        )

    all_coords = tuple(product(*(range(length) for length in lengths)))
    view_tokens: list[ViewChart] = []
    for view_index, coefficients in enumerate(selected_coefficients):
        view_tokens.append(
            ViewChart(
                view_index=view_index,
                interaction_order=selected_order,
                output_coefficients=coefficients,
                training_fit_count=selected_fit[view_index][0],
                training_fit_total=selected_fit[view_index][1],
            )
        )

    predicted: list[tuple[tuple[int, ...], tuple[tuple[int, ...], ...]]] = []
    for coordinate in all_coords:
        views: list[tuple[int, ...]] = []
        for coefficients in selected_coefficients:
            values = _predict_view(coefficients, coordinate, lengths, selected_order)
            if any(value.denominator != 1 for value in values):
                return ObserverChart(
                    status=Decision.BLOCK,
                    interaction_order=selected_order,
                    views=tuple(view_tokens),
                    predicted_centers=(),
                    reasons=("PREDICTED_CENTER_LEFT_INTEGER_SENSOR_LATTICE",),
                )
            views.append(tuple(value.numerator for value in values))
        predicted.append((coordinate, tuple(views)))

    if len({views for _, views in predicted}) != len(predicted):
        return ObserverChart(
            status=Decision.ROUTE,
            interaction_order=selected_order,
            views=tuple(view_tokens),
            predicted_centers=tuple(predicted),
            reasons=("JOINT_OBSERVER_CHART_DOES_NOT_SEPARATE_ALL_ATLAS_STATES",),
        )

    # The selected order is not merely a fit label: pairwise curvature must be
    # present and triple curvature must vanish if order two was selected.
    if selected_order == 2 and len(lengths) >= 3:
        pairwise_nonzero = 0
        triple_nonzero = 0
        for coefficients in selected_coefficients:
            evaluator = lambda point, coeffs=coefficients: _predict_view(  # noqa: E731
                coeffs, point, lengths, selected_order
            )
            for coordinate in all_coords:
                pairwise_nonzero += sum(
                    int(any(_mixed_curvature(evaluator, coordinate, axes, lengths)))
                    for axes in combinations(range(len(lengths)), 2)
                )
                triple_nonzero += sum(
                    int(any(_mixed_curvature(evaluator, coordinate, axes, lengths)))
                    for axes in combinations(range(len(lengths)), 3)
                )
        if not pairwise_nonzero or triple_nonzero:
            return ObserverChart(
                status=Decision.BLOCK,
                interaction_order=selected_order,
                views=tuple(view_tokens),
                predicted_centers=tuple(predicted),
                reasons=("FROZEN_PAIRWISE_CURVATURE_CERTIFICATE_FAILED",),
            )

    return ObserverChart(
        status=Decision.PASS,
        interaction_order=selected_order,
        views=tuple(view_tokens),
        predicted_centers=tuple(predicted),
        reasons=(
            "MINIMAL_EXACT_OBSERVER_ORDER_SELECTED_ON_TRAINING_ONLY",
            "LOCAL_MIXED_CURVATURE_RECONSTRUCTS_UNSEEN_ATLAS_CELLS",
            "NEXT_INTERACTION_ORDER_CLOSES_EXACTLY",
        ),
    )


__all__ = ["basis_features", "learn_observer_chart"]
